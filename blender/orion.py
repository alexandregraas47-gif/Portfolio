"""
Étage · ORION — projet personnel : un prototype d'assistant personnel Windows, IA locale et voix.

Un bureau de nuit, noir profond, éclairé par l'assistant lui-même :
- au centre, le noyau holographique d'ORION (segments bleu électrique et grenat, anneaux or, particules) ;
- sur le bureau, deux écrans avec les vraies captures du prototype (veille, conversation réelle) ;
- au mur, le concept art, présenté comme tel, et le parcours « voix → compréhension → sécurité → outils → retour ».
Les nouveaux éléments portent l'identité ORION (un « O »), pas d'écusson de club.

Usage :  python blender/orion.py -- --in <assets> --out <image.png> [--w --h --samples --seq]
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa

a = args()
sc = reset()
J = lambda f: os.path.join(a.inp, f)
rnd = random.Random(15)

# ---------------------------------------------------------------- matières
wall, wb = principled('enduit noir', (0.012, 0.012, 0.016), 0.7)
noise_bump(wall, wb, scale=10, strength=0.05)
floor, fb = principled('sol béton noir', (0.02, 0.02, 0.024), 0.25, **{'Coat Weight': 0.5, 'Coat Roughness': 0.08})
noise_bump(floor, fb, scale=4, strength=0.02, color_mix=((0.015, 0.015, 0.018), (0.03, 0.03, 0.034)))
ceiling, _ = principled('plafond', (0.015, 0.015, 0.018), 0.9)
desk_m, _ = principled('bureau noir mat', (0.025, 0.025, 0.028), 0.35)
metal, _ = principled('métal sombre', (0.06, 0.06, 0.065), 0.3, 0.9)
gold, _ = principled('or', (0.95, 0.72, 0.38), 0.22, 1.0)
bezel, _ = principled('cadre écran', (0.006, 0.006, 0.008), 0.3, 0.5)
seat_m, _ = principled('cuir noir', (0.02, 0.02, 0.022), 0.45)
BLUE = (0.15, 0.42, 1.0); RUBY = (0.85, 0.06, 0.22); GOLD = (1.0, 0.72, 0.35)
e_blue = emission('segment bleu', (0.05, 0.25, 1.0), 1.4)
e_ruby = emission('segment grenat', (0.7, 0.02, 0.12), 1.4)
e_gold = emission('or lumineux', GOLD, 2.5)
e_spark = emission('particule', (0.6, 0.75, 1.0), 25.0)
txt_blue = emission('texte bleu', (0.5, 0.7, 1.0), 3.0)
txt_gold = emission('texte or', GOLD, 3.0)

# ---------------------------------------------------------------- salle
box('plafond', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, RH + 0.1), ceiling)
box('sol', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, -0.1), floor)
box('mur fond', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY1 + 0.1, RH / 2), wall)
box('mur nord', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY0 - 0.1, RH / 2), wall)
box('mur ascenseur', (0.2, RY1 - RY0, RH), (RX0 - 0.1, 0, RH / 2), wall)
box('mur est', (0.2, RY1 - RY0, RH), (RX1 + 0.1, 0, RH / 2), wall)
# filets lumineux bleu / grenat au ras du sol et au plafond
box('filet bleu', (RX1 - RX0, 0.02, 0.01), ((RX0 + RX1) / 2, RY1 - 0.02, 0.05), emission('filet b', BLUE, 3.0))
box('filet grenat', (0.02, RY1 - RY0, 0.01), (RX1 - 0.02, 0, 0.05), emission('filet r', RUBY, 3.0))
box('filet or', (RX1 - RX0 - 1, 0.03, 0.008), ((RX0 + RX1) / 2, 2.4, RH - 0.005), emission('filet o', GOLD, 2.0))

# ---------------------------------------------------------------- mur du fond : concept art + parcours de l'assistant
def screen(img, x, z, w, k=1.1, y=RY1):
    im = C.images.load(J(img)); h = w * im.size[1] / im.size[0]
    box('cadre', (w + 0.04, 0.05, h + 0.04), (x, y - 0.03, z), bezel, bevel=0.006)
    plane('écran ' + img, w, h, (x, y - 0.058, z), (math.radians(90), 0, 0), image_mat(img, J(img), emissive=k, rough=0.1))
    return h
CX = 11.4
h = screen('04_concept_direction_artistique.png', CX, 2.35, 3.4, 0.9)
text('CONCEPT VISUEL · DIRECTION ARTISTIQUE', J('Inter-Medium.otf'), 0.07, (CX, RY1 - 0.05, 2.35 - h / 2 - 0.16), txt_gold, extrude=0.002, spacing=1.3, align='CENTER')
text('ORION', J('Inter-SemiBold.otf'), 0.42, (16.3, RY1 - 0.05, 3.75), txt_gold, extrude=0.004, spacing=1.6, align='CENTER')
text('LOCAL INTELLIGENCE, PERSONAL BY DESIGN', J('Inter-Medium.otf'), 0.085, (16.3, RY1 - 0.05, 3.5), txt_blue, extrude=0.002, spacing=1.3, align='CENTER')
STEPS = ['VOIX', 'COMPRÉHENSION', 'SÉCURITÉ', 'OUTILS', 'RETOUR']
for k, s_ in enumerate(STEPS):
    x = 14.4 + k * 0.95
    bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.008, location=(x, RY1 - 0.04, 2.95))
    r_ = bpy.context.active_object; r_.rotation_euler = (math.radians(90), 0, 0); r_.data.materials.append(e_blue if k % 2 == 0 else e_ruby)
    text(str(k + 1), J('Inter-SemiBold.otf'), 0.12, (x, RY1 - 0.05, 2.91), txt_gold, extrude=0.002, align='CENTER')
    text(s_, J('Inter-Medium.otf'), 0.06, (x, RY1 - 0.05, 2.67), txt_blue, extrude=0.002, spacing=1.2, align='CENTER')
    if k < len(STEPS) - 1:
        box('flèche', (0.5, 0.01, 0.006), (x + 0.475, RY1 - 0.04, 2.95), e_gold)

# ---------------------------------------------------------------- le noyau holographique
NX, NY, NZ, NR = 13.6, 2.2, 1.4, 0.55
core = bpy.data.objects.new('noyau', None); link(core); core.location = (NX, NY, NZ)
yaw = math.atan2(-1.6 - NY, 9.3 - NX)
core.rotation_euler = (0, 0, yaw - math.pi / 2)
def C_(o): o.parent = core; return o
# segments : couronne extérieure (haut bleu, bas grenat)
n = 22
for k in range(n):
    a0 = k / n * math.tau + 0.03; a1 = (k + 1) / n * math.tau - 0.03
    bm = bmesh.new(); vs = []
    for (r0, aa) in ((NR * 0.78, a0), (NR, a0), (NR, a1), (NR * 0.78, a1)):
        vs.append(bm.verts.new((r0 * math.cos(aa), 0, r0 * math.sin(aa))))
    bm.faces.new(vs)
    seg = C_(mesh_obj('segment', bm)); seg.data.materials.append(e_blue if math.sin((a0 + a1) / 2) > 0 else e_ruby)
    seg.modifiers.new('ep', 'SOLIDIFY').thickness = 0.03
for r_, th in ((NR * 1.05, 0.012), (NR * 0.74, 0.016), (NR * 0.6, 0.008), (NR * 1.18, 0.004)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r_, minor_radius=th, major_segments=128, minor_segments=8)
    t = C_(bpy.context.active_object); t.rotation_euler = (math.radians(90), 0, 0); t.data.materials.append(e_gold)
# disque central sombre + « O »
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=NR * 0.58, depth=0.02)
d_ = C_(bpy.context.active_object); d_.rotation_euler = (math.radians(90), 0, 0)
d_.data.materials.append(principled('disque', (0.01, 0.015, 0.04), 0.3, 0.5)[0])
for sy in (-0.045, 0.045):
    o_ = text('O', J('archivo-black.ttf'), 0.5, (0, sy, -0.18), e_gold, extrude=0.01, align='CENTER'); o_.parent = core
# graduations or
for k in range(48):
    ang = k / 48 * math.tau; L_ = 0.05 if k % 4 else 0.09
    t = C_(box('graduation', (0.006, 0.006, L_), ((NR * 1.12) * math.cos(ang), 0, (NR * 1.12) * math.sin(ang)), e_gold))
    t.rotation_euler = (0, -ang + math.pi / 2, 0)
# particules
for k in range(160):
    ang = rnd.random() * math.tau; rr = NR * (1.2 + rnd.random() * 0.9)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.004 + rnd.random() * 0.006,
                                          location=(NX + rr * math.cos(ang) * 0.7, NY + rnd.uniform(-0.4, 0.4), NZ + rr * math.sin(ang) * 0.8))
    bpy.context.active_object.data.materials.append(e_spark)
# socle-projecteur
cylinder('socle', 0.42, 0.06, (NX, NY, 0.03), metal, segs=96)
cylinder('lentille', 0.3, 0.012, (NX, NY, 0.066), emission('lentille', BLUE, 6.0), segs=96)
cone = cylinder('faisceau', 0.3, NZ - NR - 0.1, (NX, NY, 0.07 + (NZ - NR - 0.1) / 2), None, segs=64, r2=0.55)
fm = C.materials.new('faisceau'); fm.use_nodes = True; nt = fm.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
es = nt.nodes.new('ShaderNodeEmission'); es.inputs['Color'].default_value = (*BLUE, 1); es.inputs['Strength'].default_value = 0.12
tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.25
nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(es.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
cone.data.materials.clear(); cone.data.materials.append(fm)
pt = C.lights.new('lueur noyau', 'POINT'); pt.energy = 50; pt.color = (0.45, 0.55, 1.0); pt.shadow_soft_size = 0.5
link(C.objects.new('lueur noyau', pt)).location = (NX - 0.4, NY - 1.0, NZ + 0.2)
pt2 = C.lights.new('lueur grenat', 'POINT'); pt2.energy = 35; pt2.color = RUBY; pt2.shadow_soft_size = 0.5
link(C.objects.new('lueur grenat', pt2)).location = (NX + 0.4, NY - 0.9, NZ - 0.6)

# ---------------------------------------------------------------- le poste de travail : vraies captures du prototype
DX, DY = 17.4, 3.0
box('plateau bureau', (2.4, 0.85, 0.04), (DX, DY, 0.74), desk_m, bevel=0.01)
for dx in (-1.1, 1.1): box('pied', (0.06, 0.75, 0.72), (DX + dx, DY, 0.36), metal)
box('filet led', (2.3, 0.01, 0.01), (DX, DY - 0.42, 0.715), emission('led bureau', BLUE, 4.0))
def monitor(img, x, w, tilt_yaw):
    im = C.images.load(J(img)); h = w * im.size[1] / im.size[0]
    r_ = bpy.data.objects.new('écran', None); link(r_)
    parts = [box('dalle', (w + 0.03, 0.025, h + 0.03), (0, 0, 0), bezel, bevel=0.005),
             plane('image', w, h, (0, -0.014, 0), (math.radians(90), 0, 0), image_mat(img, J(img), emissive=2.0, rough=0.1)),
             cylinder('bras', 0.015, 0.3, (0, 0.05, -h / 2 - 0.12), metal),
             box('pied écran', (0.25, 0.18, 0.012), (0, 0.05, -h / 2 - 0.27), metal, bevel=0.004)]
    for o in parts: o.parent = r_
    r_.location = (x, DY + 0.1, 0.76 + h / 2 + 0.27); r_.rotation_euler = (0, 0, math.radians(tilt_yaw))
monitor('01_prototype_veille.png', DX - 0.75, 0.62, 14)
monitor('03_conversation_reelle.png', DX + 0.35, 1.15, -6)
box('clavier', (0.42, 0.14, 0.015), (DX, DY - 0.2, 0.77), metal, bevel=0.004)
box('micro', (0.04, 0.04, 0.18), (DX + 0.9, DY - 0.05, 0.85), metal, bevel=0.01)
# fauteuil
FX, FY = DX - 0.1, DY - 1.0
box('assise', (0.55, 0.55, 0.1), (FX, FY, 0.48), seat_m, bevel=0.04, segments=4)
b_ = box('dossier', (0.52, 0.1, 0.75), (FX, FY - 0.3, 0.92), seat_m, bevel=0.05, segments=4); b_.rotation_euler = (math.radians(-10), 0, 0)
box('liseré grenat', (0.53, 0.105, 0.04), (FX, FY - 0.31, 1.25), emission('liseré', RUBY, 2.0))
cylinder('colonne', 0.03, 0.4, (FX, FY, 0.22), metal)
for k in range(5):
    t = k / 5 * math.tau; box('branche', (0.3, 0.04, 0.03), (FX + 0.15 * math.cos(t), FY + 0.15 * math.sin(t), 0.06), metal).rotation_euler = (0, 0, t)

# ---------------------------------------------------------------- lumières (nuit)
spot('bureau', (DX - 0.5, DY - 1.6, RH - 0.05), (DX, DY, 0.8), 260, (0.8, 0.85, 1.0), angle=40, soft=0.1)
spot('orion mur', (16.3, RY1 - 1.5, RH - 0.05), (16.3, RY1, 2.8), 90, (0.6, 0.7, 1.0), angle=50, soft=0.1)
area('remplissage', (10.0, -2.0, 3.2), (14, 3, 1), 3, 40, (0.5, 0.6, 1.0))
world_hdri(J('studio.exr'), 0.01)
haze(0.012)

camera((9.3, -1.6, 1.5), (14.9, 3.6, 1.55), lens=28, fstop=2.8, focus=(NX, NY, NZ))
render(a)
