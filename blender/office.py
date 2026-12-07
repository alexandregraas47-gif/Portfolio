"""
Salle 00 · Mon bureau — penthouse de créatif, la nuit (Blender / Cycles).

Charte du portfolio : encre, cobalt, papier, rose. Baie vitrée sur la ville illuminée, bureau en noyer
avec l'écran « ALEX / Brand & marketing / Portfolio 2026 », mur d'inspiration avec les projets,
enseigne néon rose « Alex », lampe laiton.

Usage :  python blender/office.py -- --in <assets> --out <image.png> [--w --h --samples]
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa

a = args()
sc = reset()
J = lambda f: os.path.join(a.inp, f)
rnd = random.Random(7)

# ---------------------------------------------------------------- matières
ink, ib = principled('enduit encre', (0.018, 0.02, 0.05), 0.8)
noise_bump(ink, ib, scale=12, strength=0.1, color_mix=((0.013, 0.015, 0.04), (0.03, 0.033, 0.075)))
ceiling, _ = principled('plafond', (0.02, 0.02, 0.035), 0.9)
floor, fb = principled('béton ciré', (0.06, 0.06, 0.075), 0.22, **{'Coat Weight': 0.5, 'Coat Roughness': 0.1})
noise_bump(floor, fb, scale=2.5, strength=0.02, color_mix=((0.04, 0.04, 0.055), (0.09, 0.09, 0.11)), rough_range=(0.15, 0.4))
walnut, wb = principled('noyer', (0.16, 0.085, 0.045), 0.35, **{'Coat Weight': 0.4, 'Coat Roughness': 0.15})
# veinage du noyer
nt = walnut.node_tree; tcn = nt.nodes.new('ShaderNodeTexCoord'); mpn = nt.nodes.new('ShaderNodeMapping')
mpn.inputs['Scale'].default_value = (2, 40, 1); nt.links.new(tcn.outputs['Object'], mpn.inputs['Vector'])
grain = nt.nodes.new('ShaderNodeTexNoise'); grain.inputs['Detail'].default_value = 8; nt.links.new(mpn.outputs['Vector'], grain.inputs['Vector'])
ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (0.09, 0.045, 0.025, 1); ramp.color_ramp.elements[1].color = (0.22, 0.12, 0.065, 1)
nt.links.new(grain.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], wb.inputs['Base Color'])
steel, _ = principled('acier noir', (0.02, 0.02, 0.022), 0.35, 0.9)
chrome, _ = principled('chrome', (0.9, 0.9, 0.92), 0.08, 1.0)
brass, _ = principled('laiton', (0.86, 0.66, 0.38), 0.25, 1.0)
leather, lb = principled('cuir noir', (0.015, 0.014, 0.016), 0.45, **{'Coat Weight': 0.2})
noise_bump(leather, lb, scale=180, strength=0.08, detail=3)
pink_gloss, _ = principled('rose laqué', (1.0, 0.62, 0.82), 0.12, **{'Coat Weight': 1.0})
paper_board, pbb = principled('tableau liège papier', (0.80, 0.77, 0.86), 0.9)
noise_bump(paper_board, pbb, scale=90, strength=0.12, detail=4)
rug, rb = principled('tapis laine', (0.13, 0.13, 0.26), 1.0, **{'Sheen Weight': 1.0})
noise_bump(rug, rb, scale=600, strength=0.3, detail=2)
glass, _ = principled('vitrage', (0.9, 0.93, 1.0), 0.02, **{'Transmission Weight': 1.0, 'IOR': 1.45})
dark_plastic, _ = principled('plastique', (0.012, 0.012, 0.014), 0.4)

# ---------------------------------------------------------------- salle
box('sol', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, -0.1), floor)
box('plafond', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, RH + 0.1), ceiling)
box('mur fond', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY1 + 0.1, RH / 2), ink)
box('mur nord', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY0 - 0.1, RH / 2), ink)
box('mur ascenseur', (0.2, RY1 - RY0, RH), (RX0 - 0.1, 0, RH / 2), ink)
# baie vitrée pleine hauteur + menuiseries
for yy in [RY0 + k * 2.4 for k in range(6)]:
    box('meneau', (0.1, 0.08, RH), (RX1, yy, RH / 2), steel)
box('traverse basse', (0.12, RY1 - RY0, 0.08), (RX1, 0, 0.04), steel)

# ---------------------------------------------------------------- la ville la nuit (vue plongeante : on est au dernier étage)
win = C.materials.new('fenêtres'); win.use_nodes = True
wn = win.node_tree.nodes; wl = win.node_tree.links; wbsdf = wn['Principled BSDF']
wbsdf.inputs['Base Color'].default_value = (0.02, 0.025, 0.04, 1); wbsdf.inputs['Roughness'].default_value = 0.3
wtc = wn.new('ShaderNodeTexCoord'); wmp = wn.new('ShaderNodeMapping'); wmp.inputs['Scale'].default_value = (0.035, 0.035, 0.035)
wl.new(wtc.outputs['Object'], wmp.inputs['Vector'])
wim = wn.new('ShaderNodeTexImage'); wim.image = C.images.load(J('windows.png')); wim.projection = 'BOX'; wim.projection_blend = 0.1
wl.new(wmp.outputs['Vector'], wim.inputs['Vector'])
wl.new(wim.outputs['Color'], wbsdf.inputs['Emission Color']); wbsdf.inputs['Emission Strength'].default_value = 3.0
city_parts = []
for n in range(260):
    dx = 45 + rnd.random() ** 1.2 * 320; dy = (rnd.random() - 0.5) * (160 + dx * 2.4)
    w, d = 10 + rnd.random() * 22, 10 + rnd.random() * 22
    h = 25 + rnd.random() ** 2 * 45
    top = -24 + h - 70 * (dx / 280) * 0  # les toits restent sous nos pieds, quelques tours dépassent
    if rnd.random() < 0.05 and dx > 150: h += 80   # quelques tours au loin dépassent l'horizon
    o = box('immeuble', (w, d, h), (RX1 + dx, dy, -70 + h / 2), win)
    city_parts.append(o)
# rues lumineuses au sol de la ville
streets = emission('rues', (1.0, 0.62, 0.3), 1.6)
for k in range(14):
    box('rue', (700, 1.2, 0.1), (RX1 + 350, -300 + k * 45 + rnd.random() * 10, -70), streets)
    box('avenue', (1.2, 700, 0.1), (RX1 + 40 + k * 26, 0, -70), streets)
# ciel nocturne en dégradé (encre -> cobalt -> rose à l'horizon)
sky = C.worlds.new('ciel'); sc.world = sky; sky.use_nodes = True
sn = sky.node_tree.nodes; sl = sky.node_tree.links; bg = sn['Background']
tc2 = sn.new('ShaderNodeTexCoord'); sep = sn.new('ShaderNodeSeparateXYZ'); sl.new(tc2.outputs['Generated'], sep.inputs['Vector'])  # direction de vue (Z = hauteur dans le ciel)
cr = sn.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
e[0].position = 0.0; e[0].color = (0.22, 0.1, 0.2, 1); e[1].position = 0.75; e[1].color = (0.002, 0.003, 0.015, 1)
mid = e.new(0.18); mid.color = (0.02, 0.035, 0.18, 1)
mr = sn.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.02; mr.inputs['From Max'].default_value = 0.45
sl.new(sep.outputs['Z'], mr.inputs['Value']); sl.new(mr.outputs['Result'], cr.inputs['Fac']); sl.new(cr.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0

# ---------------------------------------------------------------- tapis, bureau, chaise
PX, PY = 13.6, 2.5
box('tapis', (4.2, 3.0, 0.015), (PX, PY + 0.2, 0.008), rug, bevel=0.005)
DW, DD, DH = 2.1, 0.9, 0.75
box('plateau', (DW, DD, 0.045), (PX, PY, DH), walnut, bevel=0.004)
for sx in (-1, 1):   # piètement en acier en U
    box('pied', (0.04, DD - 0.08, 0.04), (PX + sx * (DW / 2 - 0.12), PY, 0.02), steel)
    box('pied v', (0.04, 0.04, DH - 0.02), (PX + sx * (DW / 2 - 0.12), PY - DD / 2 + 0.08, DH / 2), steel)
    box('pied v2', (0.04, 0.04, DH - 0.02), (PX + sx * (DW / 2 - 0.12), PY + DD / 2 - 0.08, DH / 2), steel)
# écran (face au visiteur)
MW, MH = 1.0, 1.0 * 900 / 1600
box('moniteur', (MW + 0.03, 0.025, MH + 0.03), (PX, PY + 0.12, DH + 0.42), dark_plastic, bevel=0.004)
plane('dalle', MW, MH, (PX, PY + 0.105, DH + 0.42), (math.radians(90), 0, 0), image_mat('écran', J('screen.png'), emissive=2.2, rough=0.2))
box('pied écran', (0.05, 0.05, 0.3), (PX, PY + 0.17, DH + 0.15), steel)
box('socle écran', (0.28, 0.2, 0.012), (PX, PY + 0.17, DH + 0.028), steel, bevel=0.003)
# clavier, carnet, sculpture, lampe
box('clavier', (0.44, 0.13, 0.015), (PX - 0.05, PY - 0.22, DH + 0.03), dark_plastic, bevel=0.003)
box('carnet', (0.21, 0.29, 0.018), (PX + 0.62, PY - 0.12, DH + 0.032), principled('carnet', (0.95, 0.7, 0.82), 0.6)[0], bevel=0.004)
bpy.ops.mesh.primitive_torus_add(major_radius=0.09, minor_radius=0.03, location=(PX - 0.78, PY + 0.15, DH + 0.15), rotation=(0.6, 0.3, 0))
tor = bpy.context.active_object; tor.data.materials.append(pink_gloss); smooth(tor, 1)
cylinder('socle sculpture', 0.06, 0.08, (PX - 0.78, PY + 0.15, DH + 0.06), brass)
# lampe de bureau laiton : pied, bras, abat-jour
cylinder('pied lampe', 0.08, 0.02, (PX + 0.85, PY + 0.25, DH + 0.032), brass)
arm = cylinder('bras', 0.008, 0.55, (PX + 0.85, PY + 0.25, DH + 0.3), brass); arm.rotation_euler = (0, math.radians(-12), 0)
shade = cylinder('abat-jour', 0.11, 0.14, (PX + 0.75, PY + 0.2, DH + 0.56), brass, r2=0.035)
shade.rotation_euler = (0, math.radians(-25), 0)
spot('ampoule', (PX + 0.74, PY + 0.2, DH + 0.5), (PX + 0.45, PY, DH), 45, (1.0, 0.8, 0.55), angle=80, blend=0.5, soft=0.03)
# chaise (derrière le bureau, face au visiteur)
CX, CY = PX, PY + 0.85
box('assise', (0.55, 0.52, 0.09), (CX, CY, 0.5), leather, bevel=0.03)
box('dossier', (0.52, 0.08, 0.62), (CX, CY + 0.27, 0.86), leather, bevel=0.035)
cylinder('vérin', 0.025, 0.4, (CX, CY, 0.26), chrome)
for k in range(5):
    t = k / 5 * math.pi * 2
    b = box('branche', (0.32, 0.04, 0.03), (CX + math.cos(t) * 0.16, CY + math.sin(t) * 0.16, 0.06), chrome, bevel=0.01)
    b.rotation_euler = (0, 0, t)

# ---------------------------------------------------------------- mur d'inspiration (projets) + néon
BX, BZ, BW, BH = 11.15, 2.15, 3.2, 1.9
box('tableau', (BW, 0.03, BH), (BX, RY1 - 0.02, BZ), paper_board, bevel=0.005)
cards = ['card_duo.png', 'card_fl.png', 'card_duo_ad.jpg', 'card_fl_survey.png', 'card_duo_paint.png', 'card_fl_team.png', 'card_duo_brand.png']
slots = [(-1.05, 0.45, 0.85), (0.0, 0.5, 0.85), (1.05, 0.35, 0.5), (-1.0, -0.42, 0.8), (-0.02, -0.4, 0.8), (1.0, -0.55, 0.7), (0.92, 0.33, 0.0)]
for (dx, dz, wcard), fn in zip(slots, cards):
    if wcard == 0: continue
    path = J(fn)
    img = C.images.load(path); ar = img.size[1] / img.size[0]
    hc = wcard * ar
    pl = plane('carte', wcard, hc, (BX + dx, RY1 - 0.04, BZ + dz), (math.radians(90), math.radians(rnd.uniform(-3, 3)), 0), None)
    m = image_mat('carte ' + fn, path, rough=0.6); pl.data.materials.append(m)
    cylinder('punaise', 0.012, 0.01, (BX + dx, RY1 - 0.05, BZ + dz + hc / 2 - 0.04), pink_gloss).rotation_euler = (math.radians(90), 0, 0)
# néon « Alex » (écriture manuscrite rose) + lettrage
neon = emission('néon rose', (1.0, 0.45, 0.75), 18)
nt_ = text('Alex', J('allura.ttf'), 0.75, (15.6, RY1 - 0.06, 2.55), neon, extrude=0.0)
nt_.data.bevel_depth = 0.008
try: nt_.data.fill_mode = 'NONE'
except Exception: pass
text('BRAND & MARKETING', J('archivo-black.ttf'), 0.11, (15.62, RY1 - 0.03, 2.28), brass, 0.004, spacing=1.2)
text('00', J('archivo-black.ttf'), 0.2, (BX - BW / 2, RY1 - 0.03, BZ + BH / 2 + 0.12), brass, 0.006)

# ---------------------------------------------------------------- lumières
spot('spot bureau', (PX - 0.8, PY - 1.6, RH - 0.05), (PX, PY, DH), 700, (1.0, 0.85, 0.7), angle=34, soft=0.1)
spot('spot tableau', (BX, RY1 - 1.6, RH - 0.05), (BX, RY1, BZ), 420, (1.0, 0.9, 0.8), angle=42, soft=0.1)
area('gorge', ((RX0 + RX1) / 2, RY1 - 0.35, RH - 0.15), ((RX0 + RX1) / 2, RY1, 1.5), 17, 260, (0.75, 0.8, 1.0), size_y=0.1)
area('reflet néon', (15.9, RY1 - 0.4, 2.6), (15.9, RY1, 2.6), 1.2, 60, (1.0, 0.45, 0.75), size_y=0.4)
area('lueur ville', (RX1 - 0.5, 0, 1.5), (RX0, 0, 1.0), 10, 140, (0.5, 0.6, 1.0), size_y=4)

# ---------------------------------------------------------------- caméra (point d'arrêt au sortir de l'ascenseur)
camera((10.2, -0.9, 1.45), (PX + 0.2, PY + 1.7, 1.25), lens=30, fstop=2.8, focus=(PX, PY + 0.1, DH + 0.4))
render(a)
