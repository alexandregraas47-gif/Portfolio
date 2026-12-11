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
# éclairage d'ambiance multicolore, comme celui de la W223 : dégradé violet → bleu → cyan → magenta
AMB = [(0.55, 0.1, 1.0), (0.15, 0.25, 1.0), (0.0, 0.75, 1.0), (1.0, 0.1, 0.6)]
def amb_col(t):
    t = (t % 1.0) * len(AMB); i = int(t); f = t - i; a_, b_ = AMB[i], AMB[(i + 1) % len(AMB)]
    return tuple(a_[k] * (1 - f) + b_[k] * f for k in range(3))
NS = 24
for k in range(NS):
    c = amb_col(k / NS)
    m = emission('ambiance %d' % k, c, 9.0)
    w = (RX1 - RX0) / NS
    box('liseré fond', (w, 0.02, 0.014), (RX0 + w * (k + 0.5), RY1 - 0.02, 0.9), m)
    box('gorge fond', (w, 0.02, 0.014), (RX0 + w * (k + 0.5), RY1 - 0.02, RH - 0.3), m)
    h = (RY1 - RY0) / NS
    m2 = emission('ambiance est %d' % k, amb_col(0.5 + k / NS), 9.0)
    box('liseré est', (0.02, h, 0.014), (RX1 - 0.02, RY0 + h * (k + 0.5), 0.9), m2)
    box('gorge est', (0.02, h, 0.014), (RX1 - 0.02, RY0 + h * (k + 0.5), RH - 0.3), m2)
# lavages de couleur sur les murs
for x, c in ((10.5, (0.5, 0.1, 1.0)), (14.6, (0.1, 0.3, 1.0)), (18.8, (0.0, 0.7, 1.0))):
    area('lavage fond', (x, RY1 - 0.6, 0.1), (x, RY1, 3.0), 1.5, 120, c, size_y=0.3)
for y, c in ((4.0, (0.0, 0.7, 1.0)), (0.5, (1.0, 0.1, 0.6)), (-3.0, (0.6, 0.1, 1.0))):
    area('lavage est', (RX1 - 0.6, y, 0.1), (RX1, y, 3.0), 1.5, 120, c, size_y=0.3)
for y in (-1.5, 1.5, 4.5):
    box('rampe plafond', (RX1 - RX0 - 2, 0.03, 0.008), ((RX0 + RX1) / 2, y, RH - 0.004), emission('rampe', amb_col(y / 9 + 0.3), 4.0))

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
text('S-CLASS W223 · BRABUS', J('Inter-SemiBold.otf'), 0.2, (SX, RY1 - 0.05, 3.65), white_txt, extrude=0.004, spacing=1.4, align='CENTER')
text('DRIVING SIMULATOR · UNREAL ENGINE 5', J('Inter-Medium.otf'), 0.085, (SX, RY1 - 0.05, 3.42), amber_txt, extrude=0.002, spacing=1.3, align='CENTER')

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
framed('s_distronic.jpg', 3.6, 2.35, 1.5, 'DISTRONIC · DISTANCE CONTROL')
framed('s_anglemort.jpg', 1.7, 2.35, 1.5, 'BLIND SPOT')
framed('s_portes.jpg', -0.2, 2.35, 1.5, 'DOORS · ANIMATIONS')
spot('mur est', (RX1 - 1.6, 1.7, RH - 0.05), (RX1, 1.7, 2.3), 220, (1.0, 0.9, 0.8), angle=60, soft=0.2)

# ---------------------------------------------------------------- mobilier : le studio se remplit
rubber, rb = principled('pneu', (0.012, 0.012, 0.013), 0.75)
noise_bump(rubber, rb, scale=300, strength=0.15, detail=2)
rim_m, _ = principled('jante noir brillant', (0.015, 0.015, 0.017), 0.12, 1.0)
lip_m, _ = principled('lèvre polie', (0.8, 0.8, 0.82), 0.08, 1.0)
leather, lb = principled('cuir cognac', (0.22, 0.07, 0.025), 0.45, **{'Coat Weight': 0.3})
noise_bump(leather, lb, scale=120, strength=0.12, detail=3)
glass, _ = principled('verre', (1, 1, 1), 0.0, **{'Transmission Weight': 1.0, 'IOR': 1.45})
red_led = emission('feu rouge', (1.0, 0.05, 0.03), 8.0)
led = emission('LED phare', (0.95, 0.97, 1.0), 12.0)
plinth, _ = principled('socle laqué', (0.01, 0.01, 0.012), 0.15, **{'Coat Weight': 1.0})

def wheel(x, y, z, yaw=0.0):
    piv = bpy.data.objects.new('roue', None); link(piv); piv.location = (x, y, z); piv.rotation_euler = (0, 0, yaw)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.31, minor_radius=0.1, major_segments=64, minor_segments=16, location=(0, 0, 0))
    t = bpy.context.active_object; t.scale = (1, 1, 1.25); t.rotation_euler = (math.radians(90), 0, 0); t.data.materials.append(rubber); t.parent = piv
    bpy.ops.object.shade_smooth()
    for o in (cylinder('fond jante', 0.27, 0.2, (0, 0.02, 0), rim_m), cylinder('lèvre', 0.285, 0.03, (0, -0.1, 0), lip_m, r2=0.27),
              cylinder('cache-moyeu', 0.05, 0.05, (0, -0.11, 0), lip_m)):
        o.rotation_euler = (math.radians(90), 0, 0); o.parent = piv
    for k in range(10):
        s = box('branche', (0.035, 0.03, 0.24), (0, -0.1, 0), rim_m, bevel=0.008); s.parent = piv
        an = k * math.pi / 5; s.rotation_euler = (0, an, 0); s.location = (0.13 * math.sin(an), -0.1, 0.13 * math.cos(an))
    cylinder('étrier', 0.06, 0.06, (0.17, 0.05, 0.12), red_led).parent = piv
    return piv

# socle à jantes, à gauche des écrans
box('socle jantes', (2.2, 0.8, 0.6), (11.2, RY1 - 0.9, 0.3), plinth, bevel=0.01)
box('liseré socle', (2.2, 0.01, 0.01), (11.2, RY1 - 1.3, 0.59), amber)
wheel(10.65, RY1 - 0.9, 1.03, math.radians(18))
wheel(11.75, RY1 - 0.9, 1.03, math.radians(-12))
spot('jantes', (11.2, RY1 - 2.6, RH - 0.05), (11.2, RY1 - 0.9, 0.5), 320, (1.0, 0.92, 0.85), angle=30, soft=0.05)

# plateau tournant avec un module de phare Matrix sous vitrine
TX, TY = 18.6, 2.4
cylinder('plateau', 1.1, 0.08, (TX, TY, 0.04), plinth, segs=96)
bpy.ops.mesh.primitive_torus_add(major_radius=1.1, minor_radius=0.012, major_segments=128, minor_segments=8, location=(TX, TY, 0.085))
bpy.context.active_object.data.materials.append(amber)
box('colonne', (0.5, 0.5, 0.95), (TX, TY, 0.55), plinth, bevel=0.01)
box('vitrine', (0.6, 0.6, 0.5), (TX, TY, 1.28), glass, bevel=0.01)
box('boîtier phare', (0.44, 0.16, 0.14), (TX, TY, 1.15), carbon, bevel=0.03)
for k in range(12):
    box('segment LED', (0.022, 0.01, 0.03), (TX - 0.17 + k * 0.031, TY - 0.085, 1.17), led)
box('signature', (0.38, 0.01, 0.008), (TX, TY - 0.085, 1.11), led)
text('MATRIX HEADLIGHT', J('Inter-Medium.otf'), 0.045, (TX, TY - 0.26, 0.8), amber_txt, extrude=0.001, spacing=1.3, align='CENTER')
spot('vitrine', (TX - 0.6, TY - 1.8, RH - 0.05), (TX, TY, 1.1), 120, (1.0, 0.95, 0.9), angle=22, soft=0.05)

# poste de développement, au premier plan à gauche
DX, DY = 18.2, 5.0
box('plateau bureau', (1.9, 0.8, 0.04), (DX, DY, 0.74), carbon, bevel=0.01)
for sx in (-0.85, 0.85):
    box('pied bureau', (0.05, 0.7, 0.72), (DX + sx, DY, 0.36), alu)
box('liseré bureau', (1.9, 0.01, 0.01), (DX, DY - 0.4, 0.72), amber)
for img, dx, yaw in (('s_interieur.jpg', -0.45, 12), ('s_freinage.jpg', 0.45, -12)):
    piv = bpy.data.objects.new('moniteur', None); link(piv); piv.location = (DX + dx, DY + 0.2, 1.1); piv.rotation_euler = (0, 0, math.radians(yaw))
    for o in (box('cadre', (0.82, 0.03, 0.48), (0, 0, 0), bezel, bevel=0.005),
              plane('écran', 0.78, 0.44, (0, -0.017, 0), (math.radians(90), 0, 0), image_mat(img, J(img), emissive=1.2, rough=0.1))):
        o.parent = piv
    cylinder('pied', 0.015, 0.34, (DX + dx, DY + 0.26, 0.92), alu)
box('clavier', (0.44, 0.14, 0.015), (DX, DY - 0.15, 0.77), bezel, bevel=0.004)
box('souris', (0.06, 0.1, 0.02), (DX + 0.35, DY - 0.15, 0.77), bezel, bevel=0.008)
# chaise baquet de bureau
box('assise chaise', (0.5, 0.5, 0.1), (DX, DY - 0.75, 0.48), alcantara, bevel=0.04)
c = box('dossier chaise', (0.5, 0.1, 0.7), (DX, DY - 1.02, 0.9), alcantara, bevel=0.05); c.rotation_euler = (math.radians(-10), 0, 0)
box('coque chaise', (0.52, 0.04, 0.72), (DX, DY - 1.07, 0.9), carbon, bevel=0.02).rotation_euler = (math.radians(-10), 0, 0)
cylinder('vérin', 0.03, 0.4, (DX, DY - 0.75, 0.24), alu)
for k in range(5):
    an = k * 2 * math.pi / 5
    box('branche pied', (0.04, 0.3, 0.03), (DX + 0.15 * math.sin(an), DY - 0.75 + 0.15 * math.cos(an), 0.05), alu).rotation_euler = (0, 0, -an)

# coin salon cuir, côté est
LX, LY = 11.0, 2.6
for k, (x, y, yaw) in enumerate(((LX - 0.75, LY - 0.1, 70), (LX + 0.1, LY + 0.75, -20))):
    piv = bpy.data.objects.new('fauteuil', None); link(piv); piv.location = (x, y, 0); piv.rotation_euler = (0, 0, math.radians(yaw))
    for o in (box('assise', (0.75, 0.7, 0.2), (0, 0, 0.32), leather, bevel=0.06, segments=4),
              box('dossier', (0.75, 0.16, 0.45), (0, 0.3, 0.6), leather, bevel=0.07, segments=4),
              box('accoudoir g', (0.12, 0.7, 0.3), (-0.37, 0, 0.45), leather, bevel=0.05, segments=4),
              box('accoudoir d', (0.12, 0.7, 0.3), (0.37, 0, 0.45), leather, bevel=0.05, segments=4),
              box('piètement', (0.7, 0.62, 0.2), (0, 0, 0.11), carbon, bevel=0.01)):
        o.parent = piv
cylinder('table basse', 0.42, 0.05, (LX, LY - 0.2, 0.42), carbon, segs=64)
cylinder('pied table', 0.06, 0.4, (LX, LY - 0.2, 0.2), alu)
box('clé', (0.05, 0.09, 0.015), (LX + 0.1, LY - 0.25, 0.455), bezel, bevel=0.01)
box('livre', (0.24, 0.32, 0.03), (LX - 0.12, LY - 0.15, 0.46), principled('livre', (0.6, 0.45, 0.25), 0.6)[0])
spot('salon', (LX, LY - 0.4, RH - 0.05), (LX, LY, 0.4), 140, (1.0, 0.85, 0.65), angle=45, soft=0.1)

# servante d'atelier
box('servante', (0.45, 0.7, 0.95), (17.6, 0.3, 0.5), carbon, bevel=0.01)
for k in range(5):
    box('tiroir', (0.004, 0.62, 0.01), (17.37, 0.3, 0.2 + k * 0.17), amber)
# pile de pneus et roue de présentation, au premier plan à droite
for k in range(3):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.31, minor_radius=0.1, major_segments=64, minor_segments=16, location=(16.4, -0.3, 0.12 + k * 0.245))
    t = bpy.context.active_object; t.scale = (1, 1, 1.2); t.data.materials.append(rubber); bpy.ops.object.shade_smooth()
wheel(16.4, -0.3, 1.13, math.radians(-35))

# grand cadre lumineux au plafond au-dessus du cockpit
for (sx, sy, lx, ly) in ((3.0, 0.03, 0, -1.0), (3.0, 0.03, 0, 1.0), (0.03, 2.0, -1.5, 0), (0.03, 2.0, 1.5, 0)):
    box('cadre plafond', (sx, sy, 0.02), (CX + lx, CY + ly, RH - 0.25), emission('cadre lumineux', (1.0, 0.9, 0.78), 3.0))
for sx in (-1.5, 1.5):
    cylinder('suspente', 0.004, 0.25, (CX + sx, CY, RH - 0.12), alu)

# ---------------------------------------------------------------- lumières (nuit)
spot('cockpit', (CX - 0.8, CY - 1.6, RH - 0.05), (CX, CY, 0.7), 260, (1.0, 0.92, 0.85), angle=32, soft=0.1)
area('lueur écrans', (SX, RY1 - 1.5, SZ), (SX, CY, 0.8), 4, 60, (0.7, 0.75, 1.0), size_y=1.2)
area('remplissage', (10.0, -2.0, 3.2), (14, 3, 1), 3, 50, (0.8, 0.85, 1.0))
world_hdri(J('studio.exr'), 0.02)
haze(0.008)

camera((9.3, -1.6, 1.55), (15.0, 3.8, 1.4), lens=28, fstop=2.8, focus=(CX, CY, 0.8))
render(a)
