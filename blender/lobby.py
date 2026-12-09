"""
Rez-de-chaussée · le hall d'accueil (page « Parlons-en. »).

Un hall de bureau ultra-moderne et épuré, en pleine lumière :
- sol en grands carreaux de pierre claire polie, murs blancs, plafond à fentes lumineuses ;
- mur de lames de chêne derrière l'accueil, avec le nom « ALEXANDRE GRAAS » et le néon rose « Alex » du bureau ;
- banque d'accueil monolithe en pierre aux angles arrondis, suspension annulaire au-dessus ;
- grande façade vitrée sur une esplanade arborée, olivier en pot, banquette basse.
Le coin bas-gauche reste calme : le texte de contact s'y pose.

Usage :  python blender/lobby.py -- --in <assets> --out <image.png> [--w --h --samples --seq]
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa

a = args()
sc = reset()
J = lambda f: os.path.join(a.inp, f)
rnd = random.Random(3)

# ---------------------------------------------------------------- matières
white, wb = principled('enduit blanc', (0.84, 0.84, 0.83), 0.8)
noise_bump(white, wb, scale=12, strength=0.03)
ceiling, _ = principled('plafond', (0.88, 0.88, 0.88), 0.9)
stone = C.materials.new('pierre claire'); stone.use_nodes = True
_n = stone.node_tree.nodes; _l = stone.node_tree.links; sb = _n['Principled BSDF']
sb.inputs['Roughness'].default_value = 0.12; sb.inputs['Coat Weight'].default_value = 0.5; sb.inputs['Coat Roughness'].default_value = 0.05
_tc = _n.new('ShaderNodeTexCoord'); _br = _n.new('ShaderNodeTexBrick'); _br.offset = 0.0
_br.inputs['Scale'].default_value = 1.0; _br.inputs['Brick Width'].default_value = 1.2; _br.inputs['Row Height'].default_value = 1.2
_br.inputs['Mortar Size'].default_value = 0.003
_br.inputs['Color1'].default_value = (0.74, 0.71, 0.66, 1); _br.inputs['Color2'].default_value = (0.70, 0.67, 0.62, 1); _br.inputs['Mortar'].default_value = (0.5, 0.48, 0.45, 1)
_l.new(_tc.outputs['Object'], _br.inputs['Vector'])
_nz = _n.new('ShaderNodeTexNoise'); _nz.inputs['Scale'].default_value = 3; _nz.inputs['Detail'].default_value = 8
_l.new(_tc.outputs['Object'], _nz.inputs['Vector'])
_mx = _n.new('ShaderNodeMix'); _mx.data_type = 'RGBA'; _mx.blend_type = 'MULTIPLY'; _mx.inputs['Factor'].default_value = 0.12
_l.new(_br.outputs['Color'], _mx.inputs['A']); _l.new(_nz.outputs['Color'], _mx.inputs['B']); _l.new(_mx.outputs['Result'], sb.inputs['Base Color'])
travertine, tb = principled('travertin', (0.78, 0.72, 0.63), 0.35)
noise_bump(travertine, tb, scale=6, strength=0.04, color_mix=((0.72, 0.66, 0.57), (0.84, 0.79, 0.7)))
oak, ob = principled('chêne', (0.52, 0.36, 0.22), 0.45, **{'Coat Weight': 0.2})
noise_bump(oak, ob, scale=40, strength=0.03, color_mix=((0.46, 0.31, 0.19), (0.58, 0.41, 0.26)))
cobalt, _ = principled('cobalt', (0.03, 0.05, 0.3), 0.35)
brass, _ = principled('laiton', (0.85, 0.65, 0.38), 0.25, 1.0)
black_metal, _ = principled('métal noir', (0.02, 0.02, 0.022), 0.35, 0.8)
neon = emission('néon rose', (1.0, 0.3, 0.62), 24.0)
slot = emission('fente lumineuse', (1.0, 0.96, 0.9), 6.0)
leaf, _ = principled('olivier', (0.16, 0.22, 0.12), 0.5, **{'Subsurface Weight': 0.15})
bark, _ = principled('écorce', (0.25, 0.2, 0.15), 0.9)
cushion, cb = principled('bouclé', (0.82, 0.79, 0.74), 1.0, **{'Sheen Weight': 0.8})
noise_bump(cushion, cb, scale=300, strength=0.3, detail=2)
concrete, _ = principled('béton', (0.45, 0.44, 0.42), 0.8)

# ---------------------------------------------------------------- volume : façade vitrée à l'est
box('plafond', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, RH + 0.1), ceiling)
box('sol', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, -0.1), stone)
box('mur fond', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY1 + 0.1, RH / 2), white)
box('mur nord', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY0 - 0.1, RH / 2), white)
box('mur ascenseur', (0.2, RY1 - RY0, RH), (RX0 - 0.1, 0, RH / 2), white)
for y in (-6.0, -4.0, -2.0, 0.0, 2.0, 4.0, 6.0):
    box('meneau', (0.05, 0.05, RH), (RX1, y, RH / 2), black_metal)
box('traverse basse', (0.06, RY1 - RY0, 0.06), (RX1, 0, 0.03), black_metal)
box('traverse haute', (0.06, RY1 - RY0, 0.08), (RX1, 0, RH - 0.04), black_metal)
for y in (-3.5, -0.5, 2.5):
    box('fente plafond', (RX1 - RX0 - 2.0, 0.04, 0.01), ((RX0 + RX1) / 2, y, RH - 0.005), slot)
# esplanade dehors
pav, _ = principled('dalles esplanade', (0.55, 0.53, 0.5), 0.6)
box('esplanade', (60, 60, 0.1), (RX1 + 30, 0, -0.06), pav)
for k in range(9):
    x, y = RX1 + 11 + rnd.random() * 16, -14 + rnd.random() * 28; r = 1.1 + rnd.random() * 0.7
    cylinder('tronc', 0.13, 2.4, (x, y, 1.2), bark)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=(x, y, 2.4 + r * 0.8))
    t = bpy.context.active_object; t.data.materials.append(principled('arbre', (0.1, 0.25, 0.07), 0.6)[0])
    t.modifiers.new('lisse', 'SUBSURF').levels = 1
    for p_ in t.data.polygons: p_.use_smooth = True
for k in range(5):   # immeubles de verre au loin
    box('immeuble', (6, 6, 18 + k * 4), (RX1 + 30 + k * 3, -18 + k * 9, 9 + k * 2), principled('verre immeuble', (0.35, 0.45, 0.55), 0.08, 0.6)[0])

# ---------------------------------------------------------------- mur de lames de chêne + nom
WX0, WX1 = 13.0, 18.6
box('fond lames', (WX1 - WX0, 0.04, RH), ((WX0 + WX1) / 2, RY1 - 0.02, RH / 2), principled('fond sombre', (0.08, 0.06, 0.05), 0.8)[0])
x = WX0 + 0.04
while x < WX1:
    box('lame', (0.05, 0.06, RH), (x, RY1 - 0.07, RH / 2), oak, bevel=0.004)
    x += 0.075
NX = (WX0 + WX1) / 2
text('ALEXANDRE GRAAS', J('archivo-black.ttf'), 0.3, (NX, RY1 - 0.11, 2.75), brass, extrude=0.012, spacing=1.15, align='CENTER')
text('BRAND & MARKETING', J('Inter-SemiBold.otf'), 0.11, (NX, RY1 - 0.11, 2.5), brass, extrude=0.004, spacing=1.4, align='CENTER')
text('Alex', J('allura.ttf'), 0.75, (NX, RY1 - 0.11, 3.2), neon, extrude=0.01, align='CENTER')
area('lavage lames', (NX, RY1 - 0.5, RH - 0.05), (NX, RY1, 1.5), WX1 - WX0 - 0.5, 260, (1.0, 0.9, 0.78), size_y=0.12)

# ---------------------------------------------------------------- banque d'accueil monolithe
DX, DY = NX, RY1 - 1.75
box('banque', (3.4, 0.85, 1.05), (DX, DY, 0.525), travertine, bevel=0.12, segments=8)
box('plateau', (3.5, 0.95, 0.04), (DX, DY, 1.07), travertine, bevel=0.015)
box('filet laiton', (3.36, 0.012, 0.015), (DX, DY - 0.43, 0.2), brass)
box('socle retrait', (3.1, 0.6, 0.06), (DX, DY, 0.03), black_metal)
# sur le comptoir : vase et branche, carnet
cylinder('vase', 0.07, 0.3, (DX + 1.1, DY, 1.24), principled('céramique', (0.92, 0.9, 0.86), 0.3)[0], r2=0.05)
for k in range(5):
    b = cylinder('branche', 0.004, 0.6, (DX + 1.1, DY, 1.65), bark); b.rotation_euler = (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 0)
box('carnet', (0.22, 0.3, 0.02), (DX - 0.9, DY - 0.1, 1.1), cobalt, bevel=0.003)
# suspension annulaire
bpy.ops.mesh.primitive_torus_add(major_radius=0.9, minor_radius=0.025, location=(DX, DY, RH - 0.9))
ring = bpy.context.active_object; ring.data.materials.append(emission('anneau', (1.0, 0.93, 0.82), 8.0))
for dx in (-0.9, 0.9):
    cylinder('câble', 0.003, 0.88, (DX + dx, DY, RH - 0.45), black_metal)

# ---------------------------------------------------------------- olivier, banquette, tapis
OX, OY = 19.6, 3.9
cylinder('jardinière', 0.55, 0.7, (OX, OY, 0.35), concrete, segs=64)
cylinder('terre', 0.53, 0.02, (OX, OY, 0.7), principled('terre', (0.08, 0.05, 0.03), 1.0)[0])
tr = cylinder('tronc olivier', 0.08, 1.6, (OX, OY, 1.5), bark, r2=0.05); tr.rotation_euler = (0.08, -0.1, 0)
for k in range(520):
    ang = rnd.random() * math.tau; rr = rnd.random() ** 0.6 * 0.95; z = 2.05 + rnd.random() * 1.1 - rr * 0.3
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=4, radius=0.032, location=(OX + rr * math.cos(ang), OY + rr * math.sin(ang) * 0.8, z))
    lf = bpy.context.active_object; lf.scale = (2.2, 0.7, 0.35); lf.rotation_euler = (rnd.random(), rnd.random(), rnd.random()); lf.data.materials.append(leaf)
box('banquette', (2.6, 0.6, 0.38), (RX1 - 0.6, -1.5, 0.19), travertine, bevel=0.05, segments=4)
box('coussin', (2.4, 0.55, 0.1), (RX1 - 0.6, -1.5, 0.43), cushion, bevel=0.04, segments=4)
box('tapis', (3.6, 2.4, 0.012), (DX, DY - 1.9, 0.006), principled('tapis laine', (0.80, 0.58, 0.64), 1.0, **{'Sheen Weight': 1.0})[0], bevel=0.004)

# ---------------------------------------------------------------- mur « Selected work » : les étages de la tour en tirages
frame_m, _ = principled('cadre noir', (0.02, 0.02, 0.02), 0.4, 0.3)
text('SELECTED WORK', J('Inter-SemiBold.otf'), 0.09, (11.85, RY1 - 0.02, 3.55), black_metal, extrude=0.003, spacing=1.5, align='CENTER')
for k in range(6):
    cx = 11.3 + (k % 2) * 1.1; cz = 3.0 - (k // 2) * 0.78; w, h = 0.98, 0.98 * 9 / 16
    box('cadre', (w + 0.05, 0.03, h + 0.05), (cx, RY1 - 0.015, cz), frame_m, bevel=0.003)
    plane('tirage', w, h, (cx, RY1 - 0.032, cz), (math.radians(90), 0, 0), image_mat('w%d' % k, J('w%d.jpg' % (k + 1)), rough=0.3))
area('lampe galerie', (11.85, RY1 - 0.8, RH - 0.05), (11.85, RY1, 2.3), 2.4, 160, (1.0, 0.92, 0.82), size_y=0.2)

# ---------------------------------------------------------------- salon d'attente près de la façade
LX_, LY_ = 18.3, 0.6
box('canapé assise', (0.9, 2.4, 0.42), (LX_ + 0.6, LY_, 0.21), cushion, bevel=0.08, segments=5)
box('canapé dossier', (0.25, 2.4, 0.42), (LX_ + 1.0, LY_, 0.6), cushion, bevel=0.1, segments=5)
for dy in (-1.15, 1.15):
    box('canapé accoudoir', (0.9, 0.22, 0.55), (LX_ + 0.6, LY_ + dy, 0.3), cushion, bevel=0.09, segments=5)
cylinder('table basse', 0.5, 0.36, (LX_ - 0.55, LY_, 0.18), travertine, segs=64)
box('livre', (0.24, 0.32, 0.03), (LX_ - 0.6, LY_ + 0.1, 0.375), cobalt, bevel=0.003)
box('livre 2', (0.22, 0.3, 0.025), (LX_ - 0.58, LY_ + 0.12, 0.402), principled('livre rose', (0.85, 0.5, 0.6), 0.6)[0], bevel=0.003)
def armchair(x, y, rot):
    parts = [box('assise', (0.7, 0.7, 0.36), (0, 0, 0.26), cushion, bevel=0.12, segments=5),
             box('dossier', (0.22, 0.75, 0.55), (0.3, 0, 0.55), cushion, bevel=0.1, segments=5)]
    for c_ in (-0.25, 0.25):
        for d_ in (-0.25, 0.25):
            parts.append(cylinder('pied', 0.015, 0.1, (c_, d_, 0.05), brass))
    r_ = bpy.data.objects.new('fauteuil', None); link(r_)
    for o in parts: o.parent = r_
    r_.location = (x, y, 0); r_.rotation_euler = (0, 0, rot)
armchair(LX_ - 1.55, LY_ - 0.9, math.radians(200))
armchair(LX_ - 1.55, LY_ + 0.9, math.radians(160))
for k, dy in enumerate((-0.7, 0.0, 0.7)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.17, location=(LX_ - 0.55, LY_ + dy, 2.5 + 0.15 * (k % 2)))
    g_ = bpy.context.active_object; g_.data.materials.append(emission('globe opalin', (1.0, 0.93, 0.82), 5.0))
    cylinder('câble', 0.003, RH - 2.67 - 0.15 * (k % 2), (LX_ - 0.55, LY_ + dy, (RH + 2.67 + 0.15 * (k % 2)) / 2), black_metal)

# ---------------------------------------------------------------- plantes et lampe dans l'angle gauche
def plant(px, py, h=1.4):
    cylinder('pot', 0.25, 0.5, (px, py, 0.25), concrete, r2=0.2)
    for k in range(18):
        ang = k * 2.4 + rnd.random() * 0.3; L_ = 0.7 + rnd.random() * 0.5
        bm = bmesh.new(); nu = 16; rows = []
        for j in range(3):
            row = []
            for i in range(nu + 1):
                u = i / nu; w_ = math.sin(u * math.pi) * 0.12 * (j - 1)
                row.append(bm.verts.new((u * L_ * 0.55, w_, u * L_ * 1.1 - 0.75 * u * u * L_ + abs(w_) * 0.3)))
            rows.append(row)
        for j in range(2):
            for i in range(nu):
                bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
        lf = mesh_obj('feuille', bm); lf.data.materials.append(principled('feuillage', (0.03, 0.14, 0.05), 0.5)[0])
        for p_ in lf.data.polygons: p_.use_smooth = True
        lf.location = (px, py, 0.5); lf.rotation_euler = (rnd.uniform(-0.2, 0.2), -0.2 - rnd.random() * 0.3, ang)
plant(10.3, RY1 - 0.5)
cylinder('lampadaire', 0.012, 1.7, (13.6, RY1 - 0.5, 0.85), brass)
cylinder('pied lampadaire', 0.15, 0.02, (13.6, RY1 - 0.5, 0.01), brass)
cylinder('abat-jour', 0.2, 0.25, (13.6, RY1 - 0.5, 1.75), emission('abat-jour', (1.0, 0.9, 0.75), 3.0), r2=0.14)

# ---------------------------------------------------------------- lumière : grand jour
world_hdri(J('sky.exr'), 1.0)
sun = C.lights.new('soleil', 'SUN'); sun.energy = 4.5; sun.color = (1.0, 0.94, 0.85); sun.angle = math.radians(2)
so = link(C.objects.new('soleil', sun)); so.rotation_euler = Vector((-1.0, 0.3, -0.55)).to_track_quat('-Z', 'Y').to_euler()
area('plafonnier', (14.5, 1.5, RH - 0.05), (14.5, 1.5, 0), 4, 200, (1.0, 0.97, 0.92), size_y=3)
area('remplissage', (10.0, -2.0, 3.0), (15, 3, 1), 3, 160, (1.0, 0.97, 0.92))

camera((10.0, -1.8, 1.5), (15.6, 4.6, 1.45), lens=28, fstop=4.0, focus=(DX, DY, 1.0))
render(a)
