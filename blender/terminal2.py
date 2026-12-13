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
# sièges : tissu bleu nuit (le matériau d'origine pointe vers une texture absente)
seat = bpy.data.materials.get('Airport building02-0031')
if seat and seat.use_nodes:
    p = seat.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (0.05, 0.08, 0.2, 1); p.inputs['Roughness'].default_value = 0.6

# ---------------------------------------------------------------- matières ajoutées
dark, _ = principled('cadre écran', (0.02, 0.02, 0.025), 0.3, 0.6)
gold, _ = principled('or', (0.85, 0.62, 0.3), 0.22, 1.0)
tarmac, _ = principled('tarmac', (0.16, 0.16, 0.17), 0.85)
box('tarmac', (400, 400, 0.1), (0, 0, -0.08), tarmac)
for i in range(-100, 120, 8):
    box('ligne axe', (4.0, 0.2, 0.01), (-60, i, -0.02), emission('marquage', (0.95, 0.8, 0.25), 0.3))

# ---------------------------------------------------------------- l'écran des départs (cloison du fond, y ≈ 9)
BXc, BY, BZ, BW = -3.0, 8.85, 2.95, 8.6
BH = BW / 2
box('cadre écran', (BW + 0.3, 0.14, BH + 0.3), (BXc, BY + 0.05, BZ), dark, bevel=0.02)
scr = plane('écran', BW, BH, (BXc, BY - 0.03, BZ), (math.radians(90), 0, 0), image_mat('board', J('board_blank.png'), emissive=2.2, rough=0.6))
t = text('ALEXANDRE GRAAS INTERNATIONAL', J('archivo-black.ttf'), 0.3, (BXc, BY - 0.04, BZ + BH / 2 + 0.3), gold, extrude=0.03, align='CENTER')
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
PLANES = os.environ.get('AG_PLANES', '')   # "x,y,rot;x,y,rot;x,y,rot" (réglage depuis la ligne de commande)
if os.path.exists(os.path.join(ASSETS, '777.fbx')):
    spots = [tuple(float(v) for v in p.split(',')) for p in PLANES.split(';')] if PLANES else [(-61, -10, 90), (-61, 64, 90), (-61, -84, 90)]
    for name, (x, y, r) in zip(('777', 'a350', '787'), spots):
        place(asset(name, os.path.join(ASSETS, name + '.fbx')), (x, y, -0.03), r)

# passerelle télescopique vers la porte avant du 777 (nez contre la baie, x ≈ -24)
bridge, _ = principled('passerelle', (0.78, 0.78, 0.77), 0.4, 0.3)
glassb, _ = principled('vitrage passerelle', (0.3, 0.35, 0.4), 0.05, 0.6)
box('passerelle', (13.5, 2.8, 2.9), (-25.0, -6.2, 4.4), bridge, bevel=0.05)
box('bande vitrée', (13.5, 2.82, 0.6), (-25.0, -6.2, 4.6), glassb)
box('cabine', (2.6, 3.6, 3.1), (-32.4, -6.2, 4.4), bridge, bevel=0.05)
for x in (-22.0, -29.5):
    cylinder('pied passerelle', 0.28, 3.0, (x, -6.2, 1.5), principled('acier', (0.5, 0.5, 0.52), 0.4, 0.8)[0])
box('roues passerelle', (1.6, 2.2, 0.6), (-29.5, -6.2, 0.3), dark)

# ---------------------------------------------------------------- lumière
world_hdri(J('sky.exr'), 1.2)
sun = C.lights.new('soleil', 'SUN'); sun.energy = 3.0; sun.color = (1.0, 0.94, 0.84); sun.angle = math.radians(1.5)
so = link(C.objects.new('soleil', sun)); so.rotation_euler = (math.radians(55), 0, math.radians(-70))
for x in (-12, -3, 6):
    for y in (-20, -11, -2, 6):
        area('plafonnier', (x, y, 5.2), (x, y, 0), 3.0, 180, (1.0, 0.96, 0.9), size_y=3.0)

# ---------------------------------------------------------------- caméra : allée de gauche → face à l'écran
START, START_T = (-8.5, -24.0, 1.7), (-6.0, 0.0, 2.2)
END = (-6.2, -8.0, 1.75)
camera(END, (BXc, BY, BZ - 0.2), lens=28, fstop=8, focus=(BXc, BY, BZ))

def export_board(path, n):
    from mathutils import Vector as V
    cam = sc.camera; p1, t1 = CAM['loc'], CAM['target']; p0, t0 = V(START), V(START_T)
    frames = []
    for i in range(1, n + 1):
        t = (i - 1) / max(1, n - 1); t = t * t * (3 - 2 * t)
        loc = p0.lerp(p1, t); tgt = t0.lerp(t1, t)
        cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()
        pts = []
        for dx, dz in ((-BW / 2, BH / 2), (BW / 2, BH / 2), (BW / 2, -BH / 2), (-BW / 2, -BH / 2)):   # HG, HD, BD, BG
            v = world_to_camera_view(sc, cam, V((BXc + dx, BY - 0.035, BZ + dz)))
            pts.append([round(v.x, 5), round(1 - v.y, 5)])
        frames.append(pts)
    cam.location = p1; cam.rotation_euler = (t1 - p1).to_track_quat('-Z', 'Y').to_euler()
    with open(path, 'w') as f: json.dump({'frames': frames, 'aspect': a.w / a.h}, f)
    print('BOARD', frames[0], frames[-1])

VIEWS = os.environ.get('AG_VIEWS')   # vues de contrôle : "x,y,z,tx,ty,tz;..."
if VIEWS:
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x = a.w; r.resolution_y = a.h
    sc.cycles.samples = a.samples; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'
    for k, v in enumerate(VIEWS.split(';')):
        x, y, z, tx, ty, tz = (float(u) for u in v.split(','))
        camera((x, y, z), (tx, ty, tz), lens=22, fstop=None)
        r.filepath = f'{a.out}_v{k}.jpg'; r.image_settings.file_format = 'JPEG'; bpy.ops.render.render(write_still=True)
elif a.seq:
    os.makedirs(a.out, exist_ok=True); export_board(os.path.join(a.out, 'board.json'), a.seq)
    render(a, start=START, start_target=START_T)
else:
    export_board(os.path.splitext(a.out)[0] + '.json', 2)
    render(a)
