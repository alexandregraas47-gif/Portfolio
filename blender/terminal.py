"""
Accueil · le hall du terminal « Alexandre Graas International » (idée de papa).

Un grand hall d'aéroport contemporain, lumineux :
- toit ondulé en lattes de bois porté par des colonnes arborescentes blanches ;
- façade vitrée sur le tarmac, un long-courrier noir et or garé à la porte ;
- sol en terrazzo clair et brillant, îlots de sièges, oliviers en bacs ;
- au fond, sur un pylône, le grand écran digital des départs (les projets), sous l'enseigne dorée.
La caméra entre dans le hall et finit face à l'écran : le site place l'écran HTML cliquable par-dessus
(coordonnées exportées dans board.json).

Usage :  python blender/terminal.py -- --in <assets> --out <image ou dossier> [--w --h --samples --seq]
"""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa
from bpy_extras.object_utils import world_to_camera_view

a = args()
sc = reset()
J = lambda f: os.path.join(a.inp, f)
rnd = random.Random(7)

# repère : X vers l'écran des départs, Y vers la façade vitrée (+Y), Z en haut
X0, X1, Y0, Y1 = -2.0, 46.0, -14.0, 14.0

# ---------------------------------------------------------------- matières
terr, tb = principled('terrazzo', (0.78, 0.76, 0.72), 0.12, **{'Coat Weight': 0.6, 'Coat Roughness': 0.04})
noise_bump(terr, tb, scale=60, strength=0.03, color_mix=((0.7, 0.68, 0.64), (0.86, 0.84, 0.8)))
wood, wb = principled('chêne clair', (0.55, 0.38, 0.22), 0.45)
noise_bump(wood, wb, scale=30, strength=0.05)
white, _ = principled('acier blanc', (0.86, 0.86, 0.85), 0.3, 0.2)
wall, _ = principled('mur clair', (0.82, 0.8, 0.77), 0.7)
dark, _ = principled('pylône', (0.03, 0.03, 0.035), 0.3, 0.6)
glass, _ = principled('vitrage', (0.9, 0.95, 1.0), 0.02, **{'Transmission Weight': 1.0, 'IOR': 1.45})
mull, _ = principled('menuiserie', (0.12, 0.12, 0.13), 0.35, 0.8)
leather, lb = principled('cuir noir', (0.03, 0.03, 0.032), 0.4, **{'Coat Weight': 0.3})
alu, _ = principled('alu', (0.7, 0.7, 0.72), 0.25, 1.0)
gold, _ = principled('or', (0.85, 0.62, 0.3), 0.22, 1.0)
tarmac, _ = principled('tarmac', (0.12, 0.12, 0.13), 0.8)
navy, _ = principled('peinture noir', (0.02, 0.025, 0.05), 0.25, **{'Coat Weight': 1.0})
pearl, _ = principled('peinture nacre', (0.88, 0.86, 0.82), 0.25, **{'Coat Weight': 1.0})
leaf, _ = principled('olivier', (0.16, 0.22, 0.12), 0.5, **{'Subsurface Weight': 0.15})
bark, _ = principled('écorce', (0.2, 0.15, 0.1), 0.9)
pot, _ = principled('bac', (0.08, 0.08, 0.09), 0.5)
sign_y = emission('signalétique jaune', (1.0, 0.82, 0.25), 6.0)
sign_bg, _ = principled('panneau', (0.02, 0.03, 0.06), 0.4)
lightm = emission('lumière linéaire', (1.0, 0.95, 0.88), 8.0)

# ---------------------------------------------------------------- sol, murs, façade
box('sol', (X1 - X0, Y1 - Y0, 0.2), ((X0 + X1) / 2, 0, -0.1), terr)
box('tarmac', (200, 200, 0.1), (20, 110, -0.6), tarmac)
for i in range(-60, 80, 6):
    box('marquage', (3.0, 0.18, 0.01), (i, 34, -0.54), emission('marquage', (0.9, 0.8, 0.3), 0.4))
box('mur fond', (0.4, Y1 - Y0, 16), (X1 + 0.2, 0, 8), wall)
box('mur entrée', (0.4, Y1 - Y0, 16), (X0 - 0.2, 0, 8), wall)
box('mur côté', (X1 - X0, 0.4, 16), ((X0 + X1) / 2, Y0 - 0.2, 8), wall)
# façade vitrée (côté +Y), montants verticaux
plane('vitrage', X1 - X0, 15, ((X0 + X1) / 2, Y1, 7.5), (math.radians(90), 0, 0), glass)
for x in range(int(X0), int(X1) + 1, 3):
    box('montant', (0.12, 0.25, 15), (x, Y1, 7.5), mull)
box('lisse', (X1 - X0, 0.25, 0.12), ((X0 + X1) / 2, Y1, 3.2), mull)

# ---------------------------------------------------------------- toit ondulé en lattes de bois
def roof_z(x): return 11.0 + 1.6 * math.sin((x - X0) / (X1 - X0) * math.pi * 1.5)
for k in range(150):
    x = X0 + 0.3 + k * 0.32
    box('latte', (0.08, Y1 - Y0, 0.28), (x, 0, roof_z(x)), wood)
box('plafond', (X1 - X0, Y1 - Y0, 0.2), ((X0 + X1) / 2, 0, 13.4), wall)
# lignes de lumière entre les lattes
for y in (-9, -3, 3, 9):
    for k in range(0, 150, 2):
        x = X0 + 0.46 + k * 0.32
        if k % 10 == 0:
            box('lumière', (0.05, 3.0, 0.03), (x, y, roof_z(x) - 0.18), lightm)

# colonnes arborescentes
def column(cx, cy):
    cylinder('fût', 0.32, 7.0, (cx, cy, 3.5), white)
    for k in range(4):
        an = k * math.pi / 2 + math.pi / 4
        b = cylinder('branche', 0.14, 5.0, (cx + math.cos(an) * 1.4, cy + math.sin(an) * 1.4, 8.8), white)
        b.rotation_euler = (math.sin(an) * -0.6, math.cos(an) * 0.6, 0)
for cx in (8, 22, 36):
    for cy in (-7, 7):
        column(cx, cy)


# ---------------------------------------------------------------- modèles fournis par Alex (crédits sur le site)
# sièges : XterioDream · panneaux : designconnected (Burri Signage Tree) · avions : kaichinshih et al.
ASSETS = os.environ.get('AG_ASSETS', os.path.join(a.inp, 'models'))
def _fix_missing(objs):
    """Retire les textures introuvables (sinon rose dans Cycles) ; la couleur de base reste."""
    for o in objs:
        for m in (o.data.materials if o.type == 'MESH' else []):
            if not m or not m.use_nodes: continue
            for n in list(m.node_tree.nodes):
                if n.type == 'TEX_IMAGE':
                    im = n.image
                    ok = im and (im.packed_file or (im.filepath and os.path.exists(bpy.path.abspath(im.filepath))))
                    if not ok: m.node_tree.nodes.remove(n)
def asset(name, path, fix_axes=None, scale=1.0):
    """Importe un modèle une fois dans une collection cachée, pour l'instancier ensuite."""
    before = set(bpy.data.objects)
    ext = os.path.splitext(path)[1].lower()
    if ext == '.glb': bpy.ops.import_scene.gltf(filepath=path)
    elif ext == '.fbx': bpy.ops.import_scene.fbx(filepath=path)
    elif ext == '.obj': bpy.ops.wm.obj_import(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    _fix_missing(new)
    col = bpy.data.collections.new(name)
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    root = [o for o in new if o.parent is None]
    for o in root:
        if fix_axes: o.rotation_euler = fix_axes
        o.scale = [v * scale for v in o.scale]
    col.hide_render = False
    return col
def place(col, loc, rot_z=0.0, s=1.0):
    e = bpy.data.objects.new(col.name + ' inst', None); e.instance_type = 'COLLECTION'; e.instance_collection = col
    e.location = loc; e.rotation_euler = (0, 0, math.radians(rot_z)); e.scale = (s, s, s); link(e); return e

# ---------------------------------------------------------------- avion au contact de la porte (dehors)
def aircraft(cx, cy, cz, s=1.0, yaw=0):
    parts = []
    prof = [(-1.0, 0.0), (-0.96, 0.05), (-0.85, 0.095), (-0.6, 0.11), (0.6, 0.11), (0.8, 0.09), (0.95, 0.05), (1.02, 0.015)]
    bm = bmesh.new(); seg = 48; rings = []
    for x, r in prof:
        rings.append([bm.verts.new((x, math.cos(i / seg * 6.2832) * r, math.sin(i / seg * 6.2832) * r)) for i in range(seg)])
    for j in range(len(rings) - 1):
        for i in range(seg):
            bm.faces.new((rings[j][i], rings[j][(i + 1) % seg], rings[j + 1][(i + 1) % seg], rings[j + 1][i]))
    f = mesh_obj('fuselage', bm); f.data.materials.append(pearl); smooth(f, 2); parts.append(f)
    parts.append(box('filet or', (1.5, 0.222, 0.01), (-0.05, 0, 0.0), gold))
    for k in range(26):
        parts.append(box('hublot', (0.012, 0.222, 0.012), (-0.6 + k * 0.045, 0, 0.035), navy))
    for sy in (-1, 1):
        bm = bmesh.new()
        v = [bm.verts.new(p) for p in [(0.15, sy * 0.1, -0.04), (-0.2, sy * 0.1, -0.04), (-0.45, sy * 0.95, 0.02), (-0.33, sy * 0.95, 0.02)]]
        bm.faces.new(v if sy > 0 else list(reversed(v)))
        w = mesh_obj('aile', bm); w.data.materials.append(pearl); w.modifiers.new('ep', 'SOLIDIFY').thickness = 0.025; parts.append(w)
        e = cylinder('réacteur', 0.05, 0.24, (0.0, sy * 0.4, -0.1), navy); e.rotation_euler = (0, math.radians(90), 0); parts.append(e)
        h = box('stab', (0.16, 0.3, 0.012), (0.86, sy * 0.17, 0.06), pearl); h.rotation_euler = (0, 0, sy * math.radians(-25)); parts.append(h)
    bm = bmesh.new(); v = [bm.verts.new(p) for p in [(0.62, 0, 0.08), (0.98, 0, 0.08), (1.08, 0, 0.45), (0.92, 0, 0.45)]]; bm.faces.new(v)
    fin = mesh_obj('dérive', bm); fin.data.materials.append(navy); fin.modifiers.new('ep', 'SOLIDIFY').thickness = 0.02; parts.append(fin)
    parts.append(box('filet dérive', (0.2, 0.024, 0.03), (0.96, 0, 0.36), gold))
    root = bpy.data.objects.new('avion', None); link(root)
    for o in parts: o.parent = root
    root.scale = (s, s, s); root.location = (cx, cy, cz); root.rotation_euler = (0, 0, math.radians(yaw))
    return root
P777 = os.path.join(ASSETS, '777.fbx')
if os.path.exists(P777):
    place(asset('777', P777), (18, 50, -0.55), 90)
    place(asset('a350', os.path.join(ASSETS, 'a350.fbx')), (-22, 78, -0.55), 90)
    place(asset('787', os.path.join(ASSETS, '787.fbx')), (62, 82, -0.55), -60)
else:
    aircraft(18, 34, 3.6, s=30, yaw=180)
# passerelle télescopique vers l'avion
box('passerelle', (2.6, 31, 2.8), (16, 29.5, 4.6), principled('passerelle', (0.75, 0.75, 0.74), 0.4, 0.3)[0], bevel=0.05)
for y in (20, 32, 42): cylinder('pied passerelle', 0.25, 3.4, (16, y, 1.1), alu)

# ---------------------------------------------------------------- sièges, oliviers, comptoir
def bench(cx, cy, n=5, yaw=0):
    root = bpy.data.objects.new('banc', None); link(root); root.location = (cx, cy, 0); root.rotation_euler = (0, 0, math.radians(yaw))
    o = [box('poutre', (n * 0.62, 0.12, 0.08), (0, 0, 0.36), alu)]
    for k in range(n):
        x = (k - (n - 1) / 2) * 0.62
        o += [box('assise', (0.55, 0.5, 0.08), (x, 0, 0.45), leather, bevel=0.03), box('dossier', (0.55, 0.08, 0.5), (x, 0.26, 0.75), leather, bevel=0.03)]
    for x in (-(n * 0.62) / 2 + 0.2, (n * 0.62) / 2 - 0.2): o.append(box('pied', (0.06, 0.4, 0.36), (x, 0, 0.18), alu))
    for p in o: p.parent = root
PSEAT = os.path.join(ASSETS, 'seats.glb')
SEAT = asset('sièges', PSEAT) if os.path.exists(PSEAT) else None
for cx in (11, 14.2, 25, 28.2):
    for cy, yaw in ((9.6, 0), (8.0, 180), (-9.6, 180), (-8.0, 0)):
        if SEAT: place(SEAT, (cx, cy, 0), yaw)
        else: bench(cx, cy, 5, yaw)
# arbres de signalisation dans l'allée
PSIGN = os.path.join(ASSETS, 'signage.obj')
if os.path.exists(PSIGN):
    SIGN = asset('panneaux', PSIGN, scale=0.01)
    place(SIGN, (16.5, -3.6, 0), 200); place(SIGN, (29.5, 3.8, 0), 20)

def olive(px, py):
    box('bac', (1.2, 1.2, 0.8), (px, py, 0.4), pot, bevel=0.03)
    t = cylinder('tronc', 0.09, 1.8, (px, py, 1.7), bark); t.rotation_euler = (0.08, -0.06, 0)
    for k in range(320):
        th = rnd.random() * 6.28; r = rnd.random() ** 0.6 * 1.05; z = 2.3 + rnd.random() * 1.3
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.07, location=(px + math.cos(th) * r, py + math.sin(th) * r, z))
        lf = bpy.context.active_object; lf.scale = (2.2, 0.7, 0.35); lf.rotation_euler = (rnd.random(), rnd.random(), rnd.random()); lf.data.materials.append(leaf)
for px, py in ((6, 4), (6, -4), (20, 3.5), (20, -3.5), (34, 4), (34, -4)):
    olive(px, py)

# signalétique suspendue (jaune sur fond sombre, comme les aéroports)
for x, txt in ((14, 'GATES  A1 – A4   →'), (28, 'GATES  B2 – C9   →')):
    box('panneau', (0.15, 6.5, 0.9), (x, 0, 6.2), sign_bg)
    t = text(txt, J('Inter-SemiBold.otf'), 0.42, (x - 0.09, 0, 6.05), sign_y, extrude=0.002, align='CENTER'); t.rotation_euler = (math.radians(90), 0, math.radians(-90))
    for y in (-2.8, 2.8): cylinder('tige', 0.02, 4.8, (x, y, 9.0), alu)

# ---------------------------------------------------------------- l'écran des départs (les projets)
BX, BZ, BW = X1 - 3.2, 5.0, 10.8
BH = BW / 2
box('pylône', (0.6, BW + 0.8, BZ + BH / 2 + 0.6), (BX + 0.35, 0, (BZ + BH / 2 + 0.6) / 2), dark, bevel=0.04)
box('cadre écran', (0.12, BW + 0.24, BH + 0.24), (BX, 0, BZ), dark, bevel=0.02)
scr = plane('écran', BW, BH, (BX - 0.07, 0, BZ), (math.radians(90), 0, math.radians(-90)), image_mat('board', J('board_blank.png'), emissive=2.2, rough=0.6))
# enseigne dorée au-dessus
t = text('ALEXANDRE GRAAS INTERNATIONAL', J('archivo-black.ttf'), 0.5, (X1 - 0.05, 0, 8.55), gold, extrude=0.04, align='CENTER'); t.rotation_euler = (math.radians(90), 0, math.radians(-90))
t = text('TERMINAL 1  ·  BERLIN', J('Inter-Medium.otf'), 0.3, (X1 - 0.05, 0, 8.12), gold, extrude=0.01, align='CENTER'); t.rotation_euler = (math.radians(90), 0, math.radians(-90))
area('lavage enseigne', (X1 - 4, 0, 12.4), (X1, 0, 8.4), 6, 900, (1.0, 0.92, 0.8), size_y=2)

# ---------------------------------------------------------------- lumière
world_hdri(J('sky.exr'), 1.1)
sun = C.lights.new('soleil', 'SUN'); sun.energy = 3.2; sun.color = (1.0, 0.93, 0.82); sun.angle = math.radians(1.5)
so = link(C.objects.new('soleil', sun)); so.rotation_euler = (math.radians(52), math.radians(-12), math.radians(200))
area('ciel façade', (20, Y1 - 1, 9), (20, 0, 0), 30, 2500, (0.85, 0.9, 1.0), size_y=6)
area('remplissage', (4, -6, 9), (20, 0, 1), 20, 1200, (1.0, 0.96, 0.9), size_y=10)

# ---------------------------------------------------------------- caméra : de l'entrée jusqu'à l'écran
END = (X1 - 21.0, 0.0, 3.4)
camera(END, (BX, 0.0, BZ - 0.4), lens=26, fstop=8, focus=(BX, 0, BZ))
START, START_T = (X0 + 1.2, -1.5, 1.7), (X0 + 12, 0.5, 2.6)

def export_board(path, n):
    """Coins de l'écran (0..1, origine en haut à gauche) pour chaque image du parcours :
    le site pose l'écran HTML vivant exactement dessus, en perspective."""
    from mathutils import Vector as V
    cam = sc.camera; p1, t1 = CAM['loc'], CAM['target']; p0, t0 = V(START), V(START_T)
    frames = []
    for i in range(1, n + 1):
        t = (i - 1) / max(1, n - 1); t = t * t * (3 - 2 * t)
        loc = p0.lerp(p1, t); tgt = t0.lerp(t1, t)
        cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()
        pts = []
        for dy, dz in ((BW / 2, BH / 2), (-BW / 2, BH / 2), (-BW / 2, -BH / 2), (BW / 2, -BH / 2)):   # haut-gauche, haut-droit, bas-droit, bas-gauche (vu de face)
            v = world_to_camera_view(sc, cam, V((BX - 0.075, dy, BZ + dz)))
            pts.append([round(v.x, 5), round(1 - v.y, 5)])
        frames.append(pts)
    cam.location = p1; cam.rotation_euler = (t1 - p1).to_track_quat('-Z', 'Y').to_euler()
    with open(path, 'w') as f: json.dump({'frames': frames, 'aspect': a.w / a.h, 'screen': [BW, BH]}, f)
    print('BOARD', frames[0], frames[-1])

if a.seq:
    os.makedirs(a.out, exist_ok=True); export_board(os.path.join(a.out, 'board.json'), a.seq)
    render(a, start=START, start_target=START_T)
else:
    export_board(os.path.splitext(a.out)[0] + '.json', 2)
    render(a)
