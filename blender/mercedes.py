"""
Étage · Simulateur Classe S W223 Brabus — projet personnel sous Unreal Engine 5.

Un studio de simulation de nuit :
- au fond, un triple écran incurvé avec les vraies captures du jeu (autoroute, intérieur de nuit, phares Matrix) ;
- devant, un cockpit de simulation (baquet, volant, pédalier) qui fait face aux écrans ;
- au sol, deux lignes de guidage projetées, clin d'œil au DIGITAL LIGHT ;
- au mur de droite, les captures des aides à la conduite (Distronic, angle mort) et des ouvrants ;
- un liseré d'ambiance ambré, comme l'éclairage intérieur de la voiture.
Captures nettoyées (texte de debug retiré). Aucune affiliation avec Mercedes-Benz ni Brabus.

Usage :  python blender/mercedes.py -- --in <assets> --out <image.png> [--w --h --samples --seq]
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa

a = args()
sc = reset()
J = lambda f: os.path.join(a.inp, f)

# ---------------------------------------------------------------- matières
wall, wb = principled('mur graphite', (0.018, 0.018, 0.02), 0.6)
noise_bump(wall, wb, scale=10, strength=0.04)
floor, fb = principled('époxy noir', (0.012, 0.012, 0.014), 0.08, **{'Coat Weight': 1.0, 'Coat Roughness': 0.02})
noise_bump(floor, fb, scale=3, strength=0.01)
ceiling, _ = principled('plafond', (0.015, 0.015, 0.017), 0.9)
alu, _ = principled('profilé alu noir', (0.04, 0.04, 0.045), 0.35, 0.9)
carbon, cb = principled('carbone', (0.02, 0.02, 0.022), 0.25, 0.3, **{'Coat Weight': 1.0})
noise_bump(carbon, cb, scale=200, strength=0.05)
alcantara, ab = principled('alcantara', (0.03, 0.03, 0.032), 0.95, **{'Sheen Weight': 0.6})
noise_bump(alcantara, ab, scale=400, strength=0.2, detail=2)
bezel, _ = principled('cadre écran', (0.005, 0.005, 0.006), 0.3, 0.5)
amber = emission('ambiance ambrée', (1.0, 0.55, 0.15), 6.0)
beam = emission('ligne projetée', (0.85, 0.9, 1.0), 3.0)
white_txt = emission('lettrage', (0.95, 0.95, 0.97), 2.0)
amber_txt = emission('lettrage ambré', (1.0, 0.65, 0.3), 2.0)

# ---------------------------------------------------------------- salle
box('plafond', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, RH + 0.1), ceiling)
box('sol', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, -0.1), floor)
box('mur fond', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY1 + 0.1, RH / 2), wall)
box('mur nord', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY0 - 0.1, RH / 2), wall)
box('mur ascenseur', (0.2, RY1 - RY0, RH), (RX0 - 0.1, 0, RH / 2), wall)
box('mur est', (0.2, RY1 - RY0, RH), (RX1 + 0.1, 0, RH / 2), wall)
# liserés d'ambiance (comme l'éclairage intérieur)
box('liseré fond', (RX1 - RX0, 0.02, 0.012), ((RX0 + RX1) / 2, RY1 - 0.02, 0.9), amber)
box('liseré est', (0.02, RY1 - RY0, 0.012), (RX1 - 0.02, 0, 0.9), amber)
for y in (-1.5, 1.5, 4.5):
    box('rampe plafond', (RX1 - RX0 - 2, 0.03, 0.008), ((RX0 + RX1) / 2, y, RH - 0.004), emission('rampe', (0.9, 0.93, 1.0), 2.0))

# ---------------------------------------------------------------- triple écran incurvé
SX, SZ, SW = 14.6, 1.9, 2.3          # centre, hauteur, largeur d'un écran
SH = SW * 0.5
Y0 = RY1 - 0.9
TH = math.radians(22)
for img, th, cx, cy in (('s_ambiance.jpg', TH, SX - SW / 2 - SW / 2 * math.cos(TH), Y0 - SW / 2 * math.sin(TH)),
                        ('s_autobahn.jpg', 0.0, SX, Y0),
                        ('s_phares.jpg', -TH, SX + SW / 2 + SW / 2 * math.cos(TH), Y0 - SW / 2 * math.sin(TH))):
    piv = bpy.data.objects.new('écran', None); link(piv)
    piv.location = (cx, cy, SZ); piv.rotation_euler = (0, 0, th)
    for o in (box('cadre', (SW + 0.03, 0.05, SH + 0.04), (0, 0.0, 0), bezel, bevel=0.006),
              plane('image', SW, SH, (0, -0.027, 0), (math.radians(90), 0, 0), image_mat(img, J(img), emissive=1.4, rough=0.1))):
        o.parent = piv
    cylinder('pied écran', 0.03, SZ - SH / 2, (cx, cy + 0.12, (SZ - SH / 2) / 2), alu)
text('CLASSE S W223 · BRABUS', J('Inter-SemiBold.otf'), 0.2, (SX, RY1 - 0.05, 3.65), white_txt, extrude=0.004, spacing=1.4, align='CENTER')
text('SIMULATEUR DE CONDUITE · UNREAL ENGINE 5', J('Inter-Medium.otf'), 0.085, (SX, RY1 - 0.05, 3.42), amber_txt, extrude=0.002, spacing=1.3, align='CENTER')

# ---------------------------------------------------------------- cockpit de simulation (face aux écrans)
CX, CY = 14.6, 2.6
def P(name, size, loc, mat, **kw): return box(name, size, (CX + loc[0], CY + loc[1], loc[2]), mat, **kw)
P('rail gauche', (0.06, 1.6, 0.06), (-0.3, 0, 0.05), alu); P('rail droit', (0.06, 1.6, 0.06), (0.3, 0, 0.05), alu)
P('traverse', (0.66, 0.06, 0.06), (0, -0.7, 0.05), alu); P('traverse avant', (0.66, 0.06, 0.06), (0, 0.7, 0.05), alu)
P('assise baquet', (0.5, 0.5, 0.12), (0, -0.35, 0.38), alcantara, bevel=0.05, segments=4)
b = P('dossier baquet', (0.52, 0.12, 0.8), (0, -0.66, 0.78), alcantara, bevel=0.06, segments=4); b.rotation_euler = (math.radians(-12), 0, 0)
for sx in (-0.27, 0.27):
    P('joue baquet', (0.06, 0.5, 0.3), (sx, -0.35, 0.48), carbon, bevel=0.02)
P('coque baquet', (0.54, 0.05, 0.84), (0, -0.73, 0.8), carbon, bevel=0.02).rotation_euler = (math.radians(-12), 0, 0)
P('liseré', (0.53, 0.01, 0.02), (0, -0.6, 1.12), amber)
P('montant volant', (0.08, 0.08, 0.72), (0, 0.45, 0.4), alu)
P('pédalier', (0.5, 0.35, 0.04), (0, 0.72, 0.1), alu)
for k, dx in enumerate((-0.15, 0.0, 0.15)):
    pd = P('pédale', (0.07, 0.02, 0.16), (dx, 0.72, 0.2), alu); pd.rotation_euler = (math.radians(-25), 0, 0)
bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.018, major_segments=64, minor_segments=12, location=(CX, CY + 0.36, 0.86))
w_ = bpy.context.active_object; w_.rotation_euler = (math.radians(70), 0, 0); w_.data.materials.append(alcantara)
cylinder('moyeu', 0.05, 0.06, (CX, CY + 0.38, 0.86), carbon).rotation_euler = (math.radians(70), 0, 0)
P('base volant', (0.16, 0.14, 0.12), (0, 0.42, 0.78), carbon, bevel=0.02)

# lignes de guidage projetées au sol, du cockpit vers les écrans
for sx in (-0.85, 0.85):
    box('ligne guidage', (0.06, 2.6, 0.002), (CX + sx, CY + 2.0, 0.002), beam)

# ---------------------------------------------------------------- mur est : aides à la conduite et ouvrants
def framed(img, y, z, w, label):
    h = w * 0.5
    box('cadre', (0.04, w + 0.06, h + 0.06), (RX1 - 0.02, y, z), alu, bevel=0.004)
    plane('tirage', w, h, (RX1 - 0.045, y, z), (math.radians(90), 0, math.radians(-90)), image_mat(img, J(img), emissive=0.5, rough=0.3))
    t = text(label, J('Inter-Medium.otf'), 0.07, (RX1 - 0.05, y, z - h / 2 - 0.12), amber_txt, extrude=0.002, spacing=1.3, align='CENTER')
    t.rotation_euler = (math.radians(90), 0, math.radians(-90))
framed('s_distronic.jpg', 3.6, 2.35, 1.5, 'DISTRONIC · DISTANCE')
framed('s_anglemort.jpg', 1.7, 2.35, 1.5, 'ANGLE MORT')
framed('s_portes.jpg', -0.2, 2.35, 1.5, 'OUVRANTS · ANIMATIONS')
spot('mur est', (RX1 - 1.6, 1.7, RH - 0.05), (RX1, 1.7, 2.3), 220, (1.0, 0.9, 0.8), angle=60, soft=0.2)

# ---------------------------------------------------------------- lumières (nuit)
spot('cockpit', (CX - 0.8, CY - 1.6, RH - 0.05), (CX, CY, 0.7), 260, (1.0, 0.92, 0.85), angle=32, soft=0.1)
area('lueur écrans', (SX, RY1 - 1.5, SZ), (SX, CY, 0.8), 4, 60, (0.7, 0.75, 1.0), size_y=1.2)
area('remplissage', (10.0, -2.0, 3.2), (14, 3, 1), 3, 50, (0.8, 0.85, 1.0))
world_hdri(J('studio.exr'), 0.02)
haze(0.008)

camera((9.3, -1.6, 1.55), (15.0, 3.8, 1.4), lens=28, fstop=2.8, focus=(CX, CY, 0.8))
render(a)
