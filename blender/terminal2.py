"""
Accueil · salle d'embarquement « Alexandre Graas International », dans le modèle de bâtiment fourni par Alex
(Airport building, TurboSquid). Sièges, colonnes, plafond et baie d'origine ; on y ajoute :
- le grand écran des départs sur la cloison du fond, sous l'enseigne dorée (l'écran HTML vivant s'y pose) ;
- les avions garés nez contre la baie, passerelles comprises ;
- la lumière (ciel, soleil, plafonniers).

Usage :  python blender/terminal2.py -- --in <assets> --out <image ou dossier> [--w --h --samples --seq]
Variables : AG_BUILDING (FBX du bâtiment), AG_MAPS (dossier des textures), AG_ASSETS (avions, panneaux).
"""
import glob, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa
from bpy_extras.object_utils import world_to_camera_view

a = args()
sc = reset()
J = lambda f: os.path.join(a.inp, f)
BLD = os.environ.get('AG_BUILDING', J('building/Airport_building.FBX'))
MAPS = os.environ.get('AG_MAPS', J('building/maps'))
ASSETS = os.environ.get('AG_ASSETS', J('models'))

# ---------------------------------------------------------------- le bâtiment
before = set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=BLD)
bobjs = [o for o in bpy.data.objects if o not in before]
M = {os.path.basename(p).lower(): p for p in glob.glob(MAPS + '/**/*', recursive=True)}
for im in bpy.data.images:
    b = os.path.basename(bpy.path.abspath(im.filepath)).lower()
    if b in M: im.filepath = M[b]

def fix_materials(objs):
    seen = set()
    for o in objs:
        if o.type != 'MESH': continue
        for m in o.data.materials:
            if not m or m.name in seen or not m.use_nodes: continue
            seen.add(m.name); nt = m.node_tree
            for n in list(nt.nodes):   # textures introuvables → couleur de base (sinon rose)
                if n.type == 'TEX_IMAGE':
                    im = n.image
                    if not (im and (im.packed_file or (im.filepath and os.path.exists(bpy.path.abspath(im.filepath))))):
                        nt.nodes.remove(n)
            p = nt.nodes.get('Principled BSDF')
            if not p: continue
            if p.inputs['Alpha'].default_value < 0.6:      # vitrages de 3ds Max → vrai verre
                p.inputs['Alpha'].default_value = 1.0
                p.inputs['Transmission Weight'].default_value = 1.0
                p.inputs['Roughness'].default_value = 0.02
                p.inputs['Base Color'].default_value = (0.92, 0.96, 1.0, 1)
fix_materials(bobjs)
from mathutils import Vector as _V
for o in list(bobjs):
    if o.type != 'MESH': continue
    bb = [o.matrix_world @ _V(c) for c in o.bound_box]
    x0, x1 = min(v.x for v in bb), max(v.x for v in bb); y0, y1 = min(v.y for v in bb), max(v.y for v in bb); z1 = max(v.z for v in bb)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if -8.5 < cx < 2.5 and 5.0 < cy < 8.8 and z1 < 3.3 and (x1 - x0) < 3 and (y1 - y0) < 3:
        bpy.data.objects.remove(o, do_unlink=True)
# sièges : tissu bleu nuit (le matériau d'origine pointe vers une texture absente)
seat = bpy.data.materials.get('Airport building02-0031')
if seat and seat.use_nodes:
    p = seat.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (0.05, 0.08, 0.2, 1); p.inputs['Roughness'].default_value = 0.6

# ---------------------------------------------------------------- matières ajoutées
dark, _ = principled('cadre écran', (0.02, 0.02, 0.025), 0.3, 0.6)
gold, _ = principled('or', (0.85, 0.62, 0.3), 0.22, 1.0)
tarmac, _ = principled('tarmac', (0.16, 0.16, 0.17), 0.85)
# la salle est à l'étage : le tarmac est 5 m plus bas, sous un rez-de-chaussée en béton
LOW = -5.0
box('tarmac', (400, 400, 0.1), (0, 0, LOW - 0.05), tarmac)
concrete, _ = principled('béton', (0.55, 0.55, 0.54), 0.8)
box('rez-de-chaussée', (30.8, 49.2, -LOW), (-2.95, -5.9, LOW / 2), concrete)
for i in (range(-100, 120, 8) if os.environ.get('AG_NOTEX') else ()):
    box('ligne axe', (4.0, 0.2, 0.01), (-60, i, LOW + 0.01), emission('marquage', (0.95, 0.8, 0.25), 0.3))

# ---------------------------------------------------------------- l'écran des départs (cloison du fond, y ≈ 9)
BXc, BY, BZ, BW = -3.0, 8.85, 2.85, 9.6
BH = BW / 2
box('cadre écran', (BW + 0.3, 0.14, BH + 0.3), (BXc, BY + 0.05, BZ), dark, bevel=0.02)
scr = plane('écran', BW, BH, (BXc, BY - 0.03, BZ), (math.radians(90), 0, 0), image_mat('board', J('board_blank.png'), emissive=2.2, rough=0.6))
t = text('ALEXANDRE GRAAS INTERNATIONAL', J('archivo-black.ttf'), 0.26, (BXc, BY - 0.04, BZ + BH / 2 + 0.26), gold, extrude=0.03, align='CENTER')
area('lavage écran', (BXc, BY - 3, 5.6), (BXc, BY, 4.0), 4, 260, (1.0, 0.92, 0.8), size_y=1)

# ---------------------------------------------------------------- avions dehors (le long de la baie)
def asset(name, path, scale=1.0):
    before = set(bpy.data.objects)
    ext = os.path.splitext(path)[1].lower()
    if ext == '.glb': bpy.ops.import_scene.gltf(filepath=path)
    elif ext == '.fbx': bpy.ops.import_scene.fbx(filepath=path)
    elif ext == '.obj': bpy.ops.wm.obj_import(filepath=path, up_axis='Z', forward_axis='Y')
    new = [o for o in bpy.data.objects if o not in before]
    fix_materials(new)
    col = bpy.data.collections.new(name)
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    for o in new:
        if o.parent is None: o.scale = [v * scale for v in o.scale]
    return col
def place(col, loc, rot_z=0.0):
    e = bpy.data.objects.new(col.name + ' inst', None); e.instance_type = 'COLLECTION'; e.instance_collection = col
    e.location = loc; e.rotation_euler = (0, 0, math.radians(rot_z)); link(e); return e
# postes : un gros-porteur raccordé de chaque côté (passerelle inclinée de 25° jusqu'à la porte avant gauche),
# les autres passerelles rangées droit contre la façade ; le 787 attend plus loin sans passerelle
SPOTS = [(-69.2, -32.8, 90), (60.45, 6.56, -90), (-66, -110, 90)]
HALF = {'777': 36.95, 'a350': 33.3, '787': 30.24}
DOCK = {4: 25.0, 2: 25.0}   # n° de porte → inclinaison de la passerelle (degrés)
PLANES = os.environ.get('AG_PLANES', '')   # "x,y,rot;x,y,rot;x,y,rot" (réglage depuis la ligne de commande)
if os.path.exists(os.path.join(ASSETS, '777.fbx')):
    spots = [tuple(float(v) for v in p.split(',')) for p in PLANES.split(';')] if PLANES else SPOTS
    for name, (x, y, r) in zip(('777', 'a350', '787'), spots):
        place(asset(name, os.path.join(ASSETS, name + '.fbx')), (x, y, LOW - 0.03), r)

# passerelle télescopique vers la porte avant du 777 (nez contre la baie, x ≈ -24)
# les 6 portes : 4 d'origine (panneaux bleus à y = -7.5 et -11 sur les deux baies) + 2 ajoutées (y = -19)
signbg, _ = principled('panneau porte', (0.12, 0.42, 0.78), 0.4)
GATES = [  # (côté x de la baie, y du panneau, numéro ajouté ou None)
    (-17.2, -7.5, None), (-17.2, -11.0, None), (11.6, -7.5, None), (11.6, -11.0, None), (-17.2, -19.0, 'A11'), (11.6, -19.0, 'A06')]
GW, GZ = 1.6, 2.15
GH = GW * 9 / 16
GQ = []
for gx, gy, label in GATES:
    side = 1 if gx < 0 else -1                 # +1 : baie ouest, l'écran regarde vers +x
    mx = gx + side * 0.35; my = gy + 1.95
    if label:                                  # panneau de porte ajouté, comme ceux d'origine
        frame_m, _ = principled('encadrement porte', (0.82, 0.83, 0.84), 0.4, 0.2)
        for dy in (-1.0, 1.0): box('montant porte', (0.3, 0.18, 2.6), (gx + side * 0.15, gy + dy, 1.3), frame_m)
        box('linteau porte', (0.42, 2.6, 0.75), (gx + side * 0.15, gy, 2.65), frame_m)   # assez large pour masquer les supports du modèle
        box('porte vitrée', (0.04, 1.8, 2.3), (gx + side * 0.05, gy, 1.15), bpy.data.materials.get('Airport building02-0025') or frame_m)
        box('panneau ' + label, (0.36, 1.46, 0.3), (gx + side * 0.2, gy, 2.2), signbg)
        t = text(label, J('Inter-SemiBold.otf'), 0.2, (gx + side * 0.39, gy, 2.13), emission('n° porte', (1, 1, 1), 2.0), extrude=0.002, align='CENTER')
        t.rotation_euler = (math.radians(90), 0, math.radians(90 if side > 0 else -90))
    cylinder('pied écran porte', 0.05, GZ, (mx - side * 0.08, my, GZ / 2), dark)
    box('cadre écran porte', (0.08, GW + 0.08, GH + 0.08), (mx - side * 0.05, my, GZ), dark)
    plane('écran porte', GW, GH, (mx, my, GZ), (math.radians(90), 0, math.radians(90 if side > 0 else -90)), image_mat('gate', J('board_blank.png'), emissive=2.0, rough=0.6))
    x = mx + side * 0.01
    q = [(x, my - side * GW / 2, GZ + GH / 2), (x, my + side * GW / 2, GZ + GH / 2), (x, my + side * GW / 2, GZ - GH / 2), (x, my - side * GW / 2, GZ - GH / 2)]
    GQ.append(q)
# façade pleine autour de chaque porte (comme un vrai module de porte) : la rotonde de la passerelle se raccorde
# derrière un mur, on ne la voit plus à travers la baie au-dessus/à côté de la porte
if not os.environ.get('AG_NOTEX'):
    panel_m, panel_p = principled('façade porte', (0.72, 0.73, 0.75), 0.35, 0.5)
    for side_x, sx in ((-17.2, -17.38), (11.6, 11.78)):
        ys = sorted(gy for gx, gy, _ in GATES if gx == side_x)
        runs = []
        for gy in ys:
            if runs and gy - 2.1 <= runs[-1][1]: runs[-1][1] = gy + 2.1
            else: runs.append([gy - 2.1, gy + 2.1])
        for y0, y1 in runs:
            box('façade porte', (0.06, y1 - y0, 6.4), (sx, (y0 + y1) / 2, 3.2), panel_m)
PJW = os.path.join(ASSETS, 'jetway.glb')
if os.path.exists(PJW):
    JW = asset('passerelle', PJW)
    for gi, (gx, gy, _) in enumerate(GATES):
        side = 1 if gx < 0 else -1
        rz = (-90 if side > 0 else 90) + DOCK.get(gi, 0.0)
        place(JW, (gx - side * 2.7, gy, LOW), rz)
        # éclairage intérieur de la passerelle (rotonde + tunnel) : on voit le couloir allumé derrière la porte
        d = (math.cos(math.radians(rz - 90)), math.sin(math.radians(rz - 90)))
        for k, w in ((1.0, 90), (9.0, 70), (17.0, 70)):
            L = C.lights.new('passerelle', 'POINT'); L.energy = w; L.color = (1.0, 0.92, 0.8); L.shadow_soft_size = 0.3
            o = link(C.objects.new('passerelle', L)); o.location = (gx - side * 2.7 + d[0] * k, gy + d[1] * k, LOW + 7.6)

# ---------------------------------------------------------------- lumière
CEIL_W = float(os.environ.get('AG_CEILW', 180))
if os.environ.get('AG_NOTEX'):
    world_hdri(J('sky.exr'), 1.2)
    sun = C.lights.new('soleil', 'SUN'); sun.energy = 3.0; sun.color = (1.0, 0.94, 0.84); sun.angle = math.radians(1.5)
    so = link(C.objects.new('soleil', sun)); so.rotation_euler = (math.radians(55), 0, math.radians(-70))
else:   # rendu réaliste : vrai ciel + soleil, matières PBR, tarmac marqué (voir hall_look.py)
    import hall_look as HL
    HL.interior(J('tex'))
    HL.sky(J('tex'), rot_deg=float(os.environ.get('AG_SKYROT', 24)), strength=float(os.environ.get('AG_SKYS', 1.0)), sun_w=float(os.environ.get('AG_SUNW', 5.5)))
    sp = [tuple(float(v) for v in p.split(',')) for p in PLANES.split(';')] if PLANES else [(-71, -10.7, 90), (77, -4.3, -90), (-66, -95, 90)]
    HL.tarmac(tarmac, concrete, [(-17.2 if x < 0 else 11.6, y, x + (HALF[n] if x < 0 else -HALF[n])) for n, (x, y, _) in zip(('777', 'a350', '787'), sp)])
for x in (-12, -3, 6):
    for y in (-20, -11, -2, 6):
        area('plafonnier', (x, y, 5.2), (x, y, 0), 3.0, CEIL_W, (1.0, 0.89, 0.76), size_y=3.0)

# ---------------------------------------------------------------- caméra : allée de gauche → face à l'écran
START, START_T = (-8.5, -24.0, 1.7), (-6.0, 0.0, 2.2)
END = (-3.6, -0.6, 2.35)
camera(END, (BXc, BY, BZ - 0.1), lens=28, fstop=8, focus=(BXc, BY, BZ))

from mathutils import Vector as V
def corners(cam, quad):
    out = []
    for q in quad:
        v = world_to_camera_view(sc, cam, V(q)); out.append([round(v.x, 5), round(1 - v.y, 5)])
    return out
BOARD_Q = [(BXc - BW / 2, BY - 0.035, BZ + BH / 2), (BXc + BW / 2, BY - 0.035, BZ + BH / 2), (BXc + BW / 2, BY - 0.035, BZ - BH / 2), (BXc - BW / 2, BY - 0.035, BZ - BH / 2)]
VIA = tuple(float(u) for u in os.environ['AG_VIA'].split(',')) if os.environ.get('AG_VIA') else None
def path(p0, t0, p1, t1, n, ease=lambda t: t * t * (3 - 2 * t)):
    for i in range(1, n + 1):
        t = ease((i - 1) / max(1, n - 1))
        if VIA:   # trajet courbe (contourne un pilier) : courbe de Bézier passant près de VIA
            c = V(VIA); yield i, V(p0) * (1 - t) ** 2 + c * (2 * t * (1 - t)) + V(p1) * t * t, V(t0).lerp(V(t1), t)
        else: yield i, V(p0).lerp(V(p1), t), V(t0).lerp(V(t1), t)
def run(p0, t0, p1, t1, n, out, quads):
    cam = sc.camera; os.makedirs(out, exist_ok=True)
    data = {k: [] for k in quads}
    for i, loc, tgt in path(p0, t0, p1, t1, n):
        cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()
        for k, q in quads.items(): data[k].append(corners(cam, q))
    with open(os.path.join(out, 'board.json'), 'w') as f: json.dump({'frames': data.get('board', []), 'gate': data.get('gate', []), 'aspect': a.w / a.h}, f)
    setup = render.__wrapped__ if hasattr(render, '__wrapped__') else None
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x = a.w; r.resolution_y = a.h; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
    cy = sc.cycles; cy.device = 'CPU'; cy.samples = a.samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02; cy.use_denoising = True
    cy.max_bounces = 8; cy.transmission_bounces = 8
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    sc.render.use_persistent_data = True
    lo, hi = (int(v) for v in a.frames.split('-')) if a.frames else (1, n)
    for i, loc, tgt in path(p0, t0, p1, t1, n):
        if i < lo or i > hi: continue
        if os.environ.get('AG_SKIP') and (i - 1) % int(os.environ['AG_SKIP']) == 0: continue   # déjà rendue (séquence densifiée)
        cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
        cam.data.dof.focus_distance = max(1.0, (tgt - loc).length)
        r.filepath = os.path.join(out, '%03d.jpg' % i); bpy.ops.render.render(write_still=True); print('IMAGE', i, '/', n, flush=True)
    print('RENDU OK ->', out)
def gate_view(k):
    gx, gy, _ = GATES[k]; side = 1 if gx < 0 else -1
    return (gx + side * 6.6, gy + 1.1, 1.7), (gx, gy + 1.0, 1.55)
MODE = os.environ.get('AG_MODE', 'hall')

PICK = os.environ.get('AG_PICK')   # "x,y,z,tx,ty,tz|u,v u,v ..." : matériau touché par le rayon de chaque point de vue
if PICK:
    from mathutils import Vector as V3
    sc.render.resolution_x, sc.render.resolution_y = a.w, a.h
    for vi, vw in enumerate(PICK.split(';')):
        cv, uvs = vw.split('|'); x, y, z, tx, ty, tz = (float(u) for u in cv.split(','))
        cam = camera((x, y, z), (tx, ty, tz), lens=float(os.environ.get('AG_LENS', 28)), fstop=None); bpy.context.view_layer.update()
        fr = [cam.matrix_world @ v for v in cam.data.view_frame(scene=sc)]   # tr, br, bl, tl
        dg = bpy.context.evaluated_depsgraph_get()
        for uv in uvs.split():
            u, v = (float(q) for q in uv.split(','))
            top = fr[3].lerp(fr[0], u); bot = fr[2].lerp(fr[1], u); p3 = top.lerp(bot, v)
            o = cam.matrix_world.translation; d = (p3 - o).normalized()
            hit, loc, nor, fi, ob, _ = sc.ray_cast(dg, o, d)
            mn = ob.material_slots[ob.data.polygons[fi].material_index].material.name if hit and ob.material_slots and ob.type == 'MESH' and fi < len(ob.data.polygons) else '-'
            print('PICK', vi, uv, ob.name if hit else None, mn, [round(c, 2) for c in loc] if hit else None, [round(c, 2) for c in nor] if hit else None, flush=True)
    raise SystemExit
VIEWS = os.environ.get('AG_VIEWS')   # vues de contrôle : "x,y,z,tx,ty,tz;..."
if VIEWS:
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x = a.w; r.resolution_y = a.h
    sc.cycles.samples = a.samples; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'
    for k, v in enumerate(VIEWS.split(';')):
        x, y, z, tx, ty, tz = (float(u) for u in v.split(','))
        camera((x, y, z), (tx, ty, tz), lens=float(os.environ.get('AG_LENS', 28)), fstop=None)
        r.filepath = f'{a.out}_v{k}.jpg'; r.image_settings.file_format = 'JPEG'; bpy.ops.render.render(write_still=True)
elif a.seq and MODE == 'gate':
    k = int(os.environ.get('AG_GATE', 0)); ge, gt = gate_view(k)
    if os.environ.get('AG_PROBE'):   # quels objets la caméra traverse-t-elle ?
        for i, loc, tgt in path(END, (BXc, BY, BZ - 0.1), ge, gt, a.seq):
            hit = [o.name for o in sc.objects if o.type == 'MESH' and all(min(v[j] for v in [o.matrix_world @ V(c) for c in o.bound_box]) - 0.2 <= loc[j] <= max(v[j] for v in [o.matrix_world @ V(c) for c in o.bound_box]) + 0.2 for j in range(3)) and max(o.dimensions) < 8]
            print('PROBE', i, [round(x, 2) for x in loc], hit[:6], flush=True)
        raise SystemExit
    run(END, (BXc, BY, BZ - 0.1), ge, gt, a.seq, a.out, {'gate': GQ[k]})
elif a.seq:
    run(START, START_T, END, (BXc, BY, BZ - 0.1), a.seq, a.out, {'board': BOARD_Q})
else:
    render(a)
