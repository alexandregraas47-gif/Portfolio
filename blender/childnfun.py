"""
Étage · Child'N'Fun — engagement associatif (ICN Business School, 2024) : l'association qui aide des enfants
en situation de handicap et met le handicap en lumière.

Une salle d'activités lumineuse, couleurs de l'association (turquoise doux et blanc, bois clair) :
- au mur, le panda de Child'N'Fun et les quatre valeurs (Inclusion, Empathie, Égalité des chances, Autonomie) ;
- les trois ateliers de la matinée à l'IME : peinture (chevalet), jardinage (bacs de semis), jeux de société ;
- les affiches de la conférence de sensibilisation et de l'escape game, photo de l'équipe à l'IME ;
- une grande baie sur un jardin, un panda en peluche.
Aucune photo d'enfant n'est utilisée.

Usage :  python blender/childnfun.py -- --in <assets> --out <image.png> [--w --h --samples --seq]
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa

a = args()
sc = reset()
J = lambda f: os.path.join(a.inp, f)
rnd = random.Random(7)

# ---------------------------------------------------------------- matières
white, wb = principled('enduit blanc', (0.82, 0.82, 0.8), 0.85)
noise_bump(white, wb, scale=12, strength=0.05)
teal, tb = principled('turquoise doux', (0.25, 0.48, 0.5), 0.7)
noise_bump(teal, tb, scale=12, strength=0.05, color_mix=((0.23, 0.45, 0.47), (0.28, 0.52, 0.54)))
ceiling, _ = principled('plafond', (0.86, 0.86, 0.86), 0.9)
floor = C.materials.new('chêne clair'); floor.use_nodes = True
_n = floor.node_tree.nodes; _l = floor.node_tree.links; fb = _n['Principled BSDF']
fb.inputs['Roughness'].default_value = 0.35; fb.inputs['Coat Weight'].default_value = 0.25
_tc = _n.new('ShaderNodeTexCoord'); _br = _n.new('ShaderNodeTexBrick')
_br.inputs['Brick Width'].default_value = 1.8; _br.inputs['Row Height'].default_value = 0.2; _br.inputs['Mortar Size'].default_value = 0.003; _br.inputs['Bias'].default_value = 0.15
_br.inputs['Color1'].default_value = (0.72, 0.56, 0.38, 1); _br.inputs['Color2'].default_value = (0.64, 0.49, 0.33, 1); _br.inputs['Mortar'].default_value = (0.3, 0.22, 0.14, 1)
_l.new(_tc.outputs['Object'], _br.inputs['Vector'])
_mg = _n.new('ShaderNodeMapping'); _mg.inputs['Scale'].default_value = (1.5, 70, 1); _l.new(_tc.outputs['Object'], _mg.inputs['Vector'])
_gr = _n.new('ShaderNodeTexNoise'); _gr.inputs['Detail'].default_value = 6; _l.new(_mg.outputs['Vector'], _gr.inputs['Vector'])
_mx = _n.new('ShaderNodeMix'); _mx.data_type = 'RGBA'; _mx.blend_type = 'MULTIPLY'; _mx.inputs['Factor'].default_value = 0.3
_l.new(_br.outputs['Color'], _mx.inputs['A']); _l.new(_gr.outputs['Color'], _mx.inputs['B']); _l.new(_mx.outputs['Result'], fb.inputs['Base Color'])
oak, _ = principled('bois clair', (0.66, 0.5, 0.33), 0.4, **{'Coat Weight': 0.3})
frame_w, _ = principled('cadre blanc', (0.9, 0.9, 0.88), 0.4)
black_plush, _ = principled('peluche noire', (0.02, 0.02, 0.02), 0.9, **{'Sheen Weight': 1.0, 'Sheen Roughness': 0.4})
white_plush, _ = principled('peluche blanche', (0.85, 0.85, 0.83), 0.9, **{'Sheen Weight': 1.0, 'Sheen Roughness': 0.4})
soil, _ = principled('terreau', (0.08, 0.05, 0.03), 1.0)
leaf, _ = principled('feuille', (0.08, 0.3, 0.06), 0.5, **{'Subsurface Weight': 0.2})
cols = [principled('couleur %d' % i, c, 0.35, **{'Coat Weight': 0.4})[0] for i, c in enumerate(
    [(0.85, 0.2, 0.25), (0.95, 0.65, 0.1), (0.15, 0.45, 0.8), (0.25, 0.6, 0.3), (0.25, 0.5, 0.52)])]
mullion, _ = principled('menuiserie', (0.9, 0.9, 0.9), 0.4)
glass, _ = principled('verre', (1, 1, 1), 0.0, **{'Transmission Weight': 1.0, 'IOR': 1.45})

# ---------------------------------------------------------------- salle (baie vitrée sur le jardin à l'est)
box('plafond', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, RH + 0.1), ceiling)
box('sol', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, -0.1), floor)
box('mur fond', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY1 + 0.1, RH / 2), white)
box('soubassement', (RX1 - RX0, 0.03, 1.1), ((RX0 + RX1) / 2, RY1 - 0.01, 0.55), teal)
box('mur nord', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY0 - 0.1, RH / 2), white)
box('mur ascenseur', (0.2, RY1 - RY0, RH), (RX0 - 0.1, 0, RH / 2), white)
# baie : montants blancs, pas de verre (pour laisser entrer la lumière franchement)
for y in (-6.0, -3.0, 0.0, 3.0, 6.0):
    box('montant', (0.08, 0.08, RH), (RX1, y, RH / 2), mullion)
box('allège', (0.1, RY1 - RY0, 0.4), (RX1, 0, 0.2), mullion)
box('linteau', (0.1, RY1 - RY0, 0.3), (RX1, 0, RH - 0.15), mullion)
# jardin dehors : pelouse et arbres ronds
grass, _ = principled('pelouse', (0.12, 0.3, 0.08), 0.9)
box('pelouse', (60, 60, 0.1), (RX1 + 30, 0, -0.06), grass)
for k in range(10):
    x, y = RX1 + 4 + rnd.random() * 14, -10 + rnd.random() * 22; r = 1.2 + rnd.random() * 1.0
    cylinder('tronc', 0.12, 2.0, (x, y, 1.0), principled('écorce', (0.2, 0.13, 0.08), 0.9)[0])
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=(x, y, 2.0 + r * 0.8))
    t = bpy.context.active_object; t.data.materials.append(leaf); t.modifiers.new('lisse', 'SUBSURF').levels = 1
    for p_ in t.data.polygons: p_.use_smooth = True

# ---------------------------------------------------------------- mur du fond : panda, nom, valeurs
LX = 12.6
plane('logo', 2.2, 2.2 * 720 / 1000, (LX, RY1 - 0.02, 2.5), (math.radians(90), 0, 0), image_mat('logo', J('logo.png'), rough=0.6))
VAL = 'INCLUSION  ·  EMPATHIE  ·  ÉGALITÉ DES CHANCES  ·  AUTONOMIE'
text(VAL, J('Inter-SemiBold.otf'), 0.19, (16.4, RY1 - 0.02, 3.7), teal, extrude=0.005, spacing=1.15, align='CENTER')

def frame(img, x, z, w):
    im = C.images.load(J(img)); h = w * im.size[1] / im.size[0]
    box('cadre', (w + 0.08, 0.03, h + 0.08), (x, RY1 - 0.015, z), frame_w, bevel=0.005)
    plane('tirage', w, h, (x, RY1 - 0.035, z), (math.radians(90), 0, 0), image_mat(img, J(img), rough=0.5))
frame('poster_conf.jpg', 14.55, 2.25, 0.78)
frame('photo_ime.jpg', 15.65, 2.5, 0.8)
frame('photo_vente.jpg', 15.65, 1.62, 0.55)
frame('poster_escape.jpg', 16.75, 2.35, 0.8)

# ---------------------------------------------------------------- atelier jeux de société : table ronde basse + chaises colorées
TX, TY = 13.3, 2.4
cylinder('plateau', 0.6, 0.04, (TX, TY, 0.52), oak, segs=64)
for k in range(4):
    t = k * math.pi / 2 + 0.4
    cylinder('pied', 0.025, 0.5, (TX + 0.4 * math.cos(t), TY + 0.4 * math.sin(t), 0.25), oak)
# damier + pions
for i in range(6):
    for j in range(6):
        box('case', (0.06, 0.06, 0.006), (TX - 0.15 + i * 0.06, TY - 0.15 + j * 0.06, 0.543), frame_w if (i + j) % 2 else cols[4])
for k in range(8):
    cylinder('pion', 0.022, 0.03, (TX - 0.15 + rnd.randrange(6) * 0.06, TY - 0.15 + rnd.randrange(6) * 0.06, 0.561), cols[k % 4])
for k in range(3):
    box('dé', (0.04, 0.04, 0.04), (TX + 0.3 - k * 0.07, TY - 0.32, 0.56), frame_w, bevel=0.008)
for k, ang in enumerate((200, 290, 20)):
    t = math.radians(ang); cx, cy = TX + 0.85 * math.cos(t), TY + 0.85 * math.sin(t)
    seat = box('assise', (0.34, 0.34, 0.04), (cx, cy, 0.3), cols[k], bevel=0.015)
    back = box('dossier', (0.06, 0.34, 0.3), (cx + 0.17 * math.cos(t), cy + 0.17 * math.sin(t), 0.47), cols[k], bevel=0.015)
    back.rotation_euler = (0, 0, t); seat.rotation_euler = (0, 0, t)
    for dx in (-0.14, 0.14):
        for dy in (-0.14, 0.14):
            cylinder('pied chaise', 0.015, 0.3, (cx + dx, cy + dy, 0.15), oak)

# ---------------------------------------------------------------- atelier peinture : chevalet + toile + pots
EX, EY = 15.9, 3.7
yaw = math.atan2(-1.8 - EY, 10.0 - EX)
ease = bpy.data.objects.new('chevalet', None); link(ease); ease.location = (EX, EY, 0); ease.rotation_euler = (0, 0, yaw + math.pi / 2)
def E(o): o.parent = ease; return o
for dx in (-0.35, 0.35):
    m = E(box('montant', (0.04, 0.04, 1.8), (dx, 0.0, 0.88), oak)); m.rotation_euler = (math.radians(-8), 0, 0)
m = E(box('pied arrière', (0.04, 0.04, 1.7), (0, 0.35, 0.82), oak)); m.rotation_euler = (math.radians(14), 0, 0)
E(box('tablette', (0.8, 0.08, 0.03), (0, -0.07, 0.72), oak))
E(box('toile', (0.84, 0.03, 0.66), (0, -0.09, 1.08), frame_w, bevel=0.005))
t_ = E(plane('peinture', 0.8, 0.62, (0, -0.106, 1.08), (math.radians(90), 0, 0), image_mat('peinture', J('painting.png'), rough=0.6)))
for o in ease.children:
    if o.name.startswith('toile') or o.name.startswith('peinture'): o.rotation_euler.x += math.radians(-8)
for k in range(4):
    cylinder('pot peinture', 0.045, 0.08, (EX - 0.5 + k * 0.12, EY - 0.55, 0.04), cols[k])

# ---------------------------------------------------------------- atelier jardinage : bacs de semis contre le mur
for k, gx in enumerate((18.2, 19.5)):
    box('bac', (1.1, 0.5, 0.45), (gx, RY1 - 0.6, 0.225), oak, bevel=0.01)
    box('terre', (1.02, 0.42, 0.02), (gx, RY1 - 0.6, 0.44), soil)
    for i in range(14):
        sx, sy = gx - 0.45 + rnd.random() * 0.9, RY1 - 0.78 + rnd.random() * 0.36; h = 0.1 + rnd.random() * 0.18
        cylinder('tige', 0.004, h, (sx, sy, 0.45 + h / 2), leaf)
        for s_ in (-1, 1):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.03, location=(sx + s_ * 0.025, sy, 0.45 + h))
            l_ = bpy.context.active_object; l_.scale = (1.0, 0.5, 0.18); l_.data.materials.append(leaf)
cylinder('arrosoir', 0.1, 0.22, (18.9, RY1 - 1.2, 0.11), cols[1])
c_ = cylinder('bec', 0.018, 0.25, (18.75, RY1 - 1.2, 0.2), cols[1]); c_.rotation_euler = (0, math.radians(-55), 0)
text("Child'N'Fun", J('archivo-black.ttf'), 0.3, (LX, RY1 - 0.03, 1.25), teal, extrude=0.01, align='CENTER')

# ---------------------------------------------------------------- panda en peluche, assis sur un pouf
PX, PY = 11.0, 3.9
cylinder('pouf', 0.42, 0.32, (PX, PY, 0.16), teal, segs=48)
def sph(name, r, loc, mat, sc_=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=r, location=loc)
    o = bpy.context.active_object; o.scale = sc_; o.data.materials.append(mat)
    for p_ in o.data.polygons: p_.use_smooth = True
    return o
pz = 0.32
sph('corps', 0.3, (PX, PY, pz + 0.3), white_plush, (1, 0.9, 1.05))
sph('tête', 0.24, (PX, PY - 0.03, pz + 0.75), white_plush)
for s_ in (-1, 1):
    sph('oreille', 0.08, (PX + s_ * 0.17, PY, pz + 0.95), black_plush, (1, 0.6, 1))
    sph('œil', 0.06, (PX + s_ * 0.085, PY - 0.22, pz + 0.79), black_plush, (0.8, 0.5, 1.15))
    sph('bras', 0.1, (PX + s_ * 0.28, PY - 0.1, pz + 0.38), black_plush, (0.8, 0.8, 1.5))
    sph('jambe', 0.11, (PX + s_ * 0.17, PY - 0.25, pz + 0.08), black_plush, (0.9, 1.3, 0.8))
sph('museau', 0.07, (PX, PY - 0.25, pz + 0.7), white_plush, (1.2, 0.8, 0.8))
sph('nez', 0.025, (PX, PY - 0.31, pz + 0.72), black_plush)

# ---------------------------------------------------------------- lumière de jour
world_hdri(J('sky.exr'), 1.0)
sun = C.lights.new('soleil', 'SUN'); sun.energy = 5.0; sun.color = (1.0, 0.92, 0.8); sun.angle = math.radians(2)
so = link(C.objects.new('soleil', sun)); so.rotation_euler = Vector((-1.0, 0.35, -0.6)).to_track_quat('-Z', 'Y').to_euler()
area('plafonnier', (14.5, 2.0, RH - 0.05), (14.5, 2.0, 0), 4, 250, (1.0, 0.97, 0.92), size_y=2.5)
area('remplissage', (10.0, -2.0, 3.0), (14, 3, 1), 3, 200, (1.0, 0.97, 0.92))

camera((10.0, -1.8, 1.45), (15.0, 4.6, 1.2), lens=28, fstop=4.0, focus=(TX, TY, 0.6))
render(a)
