"""
Salle 00 · Mon bureau — penthouse de créatif, fin d'après-midi ensoleillée (Blender / Cycles).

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
ink, ib = principled('enduit papier', (0.70, 0.62, 0.62), 0.85)
noise_bump(ink, ib, scale=12, strength=0.08, color_mix=((0.64, 0.56, 0.57), (0.76, 0.68, 0.68)))
ceiling, _ = principled('plafond', (0.85, 0.84, 0.86), 0.9)
floor = C.materials.new('chêne clair'); floor.use_nodes = True
_n = floor.node_tree.nodes; _l = floor.node_tree.links; fb = _n['Principled BSDF']
fb.inputs['Roughness'].default_value = 0.3; fb.inputs['Coat Weight'].default_value = 0.3; fb.inputs['Coat Roughness'].default_value = 0.15
_tc = _n.new('ShaderNodeTexCoord'); _br = _n.new('ShaderNodeTexBrick')
_br.inputs['Brick Width'].default_value = 1.8; _br.inputs['Row Height'].default_value = 0.2; _br.inputs['Mortar Size'].default_value = 0.003; _br.inputs['Bias'].default_value = 0.15
_br.inputs['Color1'].default_value = (0.55, 0.40, 0.26, 1); _br.inputs['Color2'].default_value = (0.47, 0.33, 0.21, 1); _br.inputs['Mortar'].default_value = (0.2, 0.13, 0.08, 1)
_l.new(_tc.outputs['Object'], _br.inputs['Vector'])
_mg = _n.new('ShaderNodeMapping'); _mg.inputs['Scale'].default_value = (1.5, 70, 1); _l.new(_tc.outputs['Object'], _mg.inputs['Vector'])
_gr = _n.new('ShaderNodeTexNoise'); _gr.inputs['Detail'].default_value = 6; _l.new(_mg.outputs['Vector'], _gr.inputs['Vector'])
_mx = _n.new('ShaderNodeMix'); _mx.data_type = 'RGBA'; _mx.blend_type = 'MULTIPLY'; _mx.inputs['Factor'].default_value = 0.35
_l.new(_br.outputs['Color'], _mx.inputs['A']); _l.new(_gr.outputs['Color'], _mx.inputs['B']); _l.new(_mx.outputs['Result'], fb.inputs['Base Color'])
_bp = _n.new('ShaderNodeBump'); _bp.inputs['Strength'].default_value = 0.1; _bp.invert = True
_l.new(_br.outputs['Fac'], _bp.inputs['Height']); _l.new(_bp.outputs['Normal'], fb.inputs['Normal'])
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
paper_board, pbb = principled('tableau liège', (0.50, 0.36, 0.24), 0.9)
noise_bump(paper_board, pbb, scale=90, strength=0.12, detail=4)
rug, rb = principled('tapis laine', (0.80, 0.58, 0.64), 1.0, **{'Sheen Weight': 1.0})
noise_bump(rug, rb, scale=600, strength=0.3, detail=2)
glass, _ = principled('vitrage', (0.9, 0.93, 1.0), 0.02, **{'Transmission Weight': 1.0, 'IOR': 1.45})
dark_plastic, _ = principled('plastique', (0.012, 0.012, 0.014), 0.4)

# ---------------------------------------------------------------- salle
box('sol', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, -0.1), floor)
box('plafond', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, RH + 0.1), ceiling)
accent, acb = principled('enduit cobalt', (0.045, 0.065, 0.3), 0.85)
noise_bump(accent, acb, scale=12, strength=0.08, color_mix=((0.035, 0.05, 0.25), (0.06, 0.085, 0.36)))
box('mur fond', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY1 + 0.1, RH / 2), accent)
box('mur nord', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY0 - 0.1, RH / 2), ink)
box('mur ascenseur', (0.2, RY1 - RY0, RH), (RX0 - 0.1, 0, RH / 2), ink)
# baie vitrée pleine hauteur + menuiseries
for yy in [RY0 + k * 2.4 for k in range(6)]:
    box('meneau', (0.1, 0.08, RH), (RX1, yy, RH / 2), steel)
box('traverse basse', (0.12, RY1 - RY0, 0.08), (RX1, 0, 0.04), steel)

# ---------------------------------------------------------------- la ville la nuit (vue plongeante : on est au dernier étage)
win = C.materials.new('fenêtres'); win.use_nodes = True
wn = win.node_tree.nodes; wl = win.node_tree.links; wbsdf = wn['Principled BSDF']
wbsdf.inputs['Roughness'].default_value = 0.15; wbsdf.inputs['Metallic'].default_value = 0.4
wtc = wn.new('ShaderNodeTexCoord'); wmp = wn.new('ShaderNodeMapping'); wmp.inputs['Scale'].default_value = (0.035, 0.035, 0.035)
wl.new(wtc.outputs['Object'], wmp.inputs['Vector'])
wim = wn.new('ShaderNodeTexImage'); wim.image = C.images.load(J('windows_day.png')); wim.projection = 'BOX'; wim.projection_blend = 0.1
wl.new(wmp.outputs['Vector'], wim.inputs['Vector'])
wl.new(wim.outputs['Color'], wbsdf.inputs['Base Color'])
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
streets, _ = principled('rues', (0.25, 0.25, 0.27), 0.8)
for k in range(14):
    box('rue', (700, 1.2, 0.1), (RX1 + 350, -300 + k * 45 + rnd.random() * 10, -70), streets)
    box('avenue', (1.2, 700, 0.1), (RX1 + 40 + k * 26, 0, -70), streets)
# vrai ciel nuageux (photo HDRI) + soleil de fin d'après-midi qui entre par la baie
world_hdri(J('sky.exr'), 0.9)
sun = C.lights.new('soleil', 'SUN'); sun.energy = 7.0; sun.color = (1.0, 0.80, 0.58); sun.angle = math.radians(1.5)
so = link(C.objects.new('soleil', sun))
so.rotation_euler = Vector((-1.0, 0.55, -0.42)).to_track_quat('-Z', 'Y').to_euler()

# ---------------------------------------------------------------- tapis, bureau, chaise
PX, PY = 13.6, 2.5
box('tapis', (4.2, 3.0, 0.015), (PX, PY + 0.2, 0.008), rug, bevel=0.005)
cobalt, _ = principled('cobalt', (0.13, 0.19, 0.95), 0.9)
box('liseré tapis', (4.0, 0.04, 0.017), (PX, PY + 0.2 - 1.35, 0.009), cobalt)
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
# chaise de bureau (derrière le bureau, face au visiteur) : coque arrondie, accoudoirs, piètement étoile
CX, CY = PX + 0.1, PY + 0.8
box('assise', (0.56, 0.52, 0.08), (CX, CY, 0.5), leather, bevel=0.035, segments=5)
back = box('dossier', (0.54, 0.07, 0.6), (CX, CY + 0.28, 0.88), leather, bevel=0.04, segments=5)
back.rotation_euler = (math.radians(-10), 0, 0)
for sx in (-1, 1):
    box('accoudoir', (0.05, 0.36, 0.04), (CX + sx * 0.3, CY + 0.05, 0.7), chrome, bevel=0.015)
    box('montant accoudoir', (0.03, 0.03, 0.2), (CX + sx * 0.3, CY + 0.12, 0.6), chrome, bevel=0.01)
cylinder('vérin', 0.025, 0.4, (CX, CY, 0.26), chrome)
for k in range(5):
    t = k / 5 * math.pi * 2
    br_ = box('branche', (0.32, 0.04, 0.03), (CX + math.cos(t) * 0.16, CY + math.sin(t) * 0.16, 0.06), chrome, bevel=0.01)
    br_.rotation_euler = (0, 0, t)
    cylinder('roulette', 0.025, 0.03, (CX + math.cos(t) * 0.31, CY + math.sin(t) * 0.31, 0.025), dark_plastic).rotation_euler = (math.radians(90), 0, t)

# ---------------------------------------------------------------- bibliothèque (mur du fond, à droite)
oakm, ok_ = principled('chêne', (0.55, 0.40, 0.26), 0.45)
KX0, KX1, KY, KH = 17.3, 19.9, RY1 - 0.2, 2.4
for xx in (KX0, (KX0 + KX1) / 2, KX1):
    box('montant étagère', (0.04, 0.36, KH), (xx, KY, KH / 2), oakm)
for zz in (0.02, 0.6, 1.2, 1.8, KH):
    box('tablette', (KX1 - KX0 + 0.04, 0.36, 0.035), ((KX0 + KX1) / 2, KY, zz), oakm)
book_cols = [(0.13, 0.19, 0.95), (1.0, 0.62, 0.82), (0.92, 0.9, 0.86), (0.02, 0.03, 0.12), (0.75, 0.38, 0.22),
             (0.55, 0.6, 1.0), (0.9, 0.82, 0.6), (0.2, 0.35, 0.3)]
for zz in (0.6, 1.2, 1.8):
    for half in (0, 1):
        x = (KX0 if half == 0 else (KX0 + KX1) / 2) + 0.06
        x_end = x + (KX1 - KX0) / 2 - 0.14
        nbooks = rnd.randint(18, 26)
        for j in range(nbooks):
            if x > x_end: break
            if rnd.random() < 0.18 and j > 2:   # un objet déco à la place d'un livre
                if rnd.random() < 0.5:
                    cylinder('vase', 0.07, 0.24, (x + 0.08, KY, zz + 0.14), principled('céramique', rnd.choice([(0.93, 0.91, 0.88), (1.0, 0.62, 0.82), (0.13, 0.19, 0.95)]), 0.25)[0], r2=0.05)
                else:
                    o = box('cadre photo', (0.18, 0.02, 0.24), (x + 0.1, KY + 0.05, zz + 0.14), oakm); o.rotation_euler = (math.radians(-10), 0, 0)
                x += 0.22; continue
            th = 0.025 + rnd.random() * 0.03; hb = 0.2 + rnd.random() * 0.13
            o = box('livre', (th, 0.24, hb), (x + th / 2, KY + 0.02, zz + 0.018 + hb / 2),
                    principled('livre', rnd.choice(book_cols), 0.6)[0], bevel=0.003)
            if j == nbooks - 1 and rnd.random() < 0.5: o.rotation_euler = (0, math.radians(12), 0)
            x += th + 0.004

# ---------------------------------------------------------------- grande plante près de la baie
def plant(px, py):
    cylinder('pot', 0.26, 0.5, (px, py, 0.25), principled('pot céramique', (0.92, 0.9, 0.87), 0.3)[0], r2=0.21)
    cylinder('terre', 0.24, 0.02, (px, py, 0.49), principled('terre', (0.08, 0.05, 0.03), 1.0)[0])
    leafm, lm = principled('feuille', (0.06, 0.22, 0.08), 0.45, **{'Subsurface Weight': 0.2, 'Coat Weight': 0.3})
    stemm, _ = principled('tige', (0.15, 0.3, 0.1), 0.6)
    for k in range(16):
        ang = k * 2.4; tilt = 0.25 + 0.5 * rnd.random(); L_ = 0.9 + rnd.random() * 1.1
        tip = Vector((px + math.cos(ang) * L_ * tilt, py + math.sin(ang) * L_ * tilt, 0.5 + L_))
        base = Vector((px, py, 0.5))
        st = bar(base, tip, 0.008, stemm) if False else None
        mid = (base + tip) / 2
        cyl = cylinder('tige', 0.008, (tip - base).length, mid, stemm)
        cyl.rotation_euler = (tip - base).to_track_quat('Z', 'Y').to_euler()
        # feuille : ellipse bombée orientée vers l'extérieur
        bm = bmesh.new(); nu, nv = 12, 6; rows = []
        for j in range(nv + 1):
            row = []
            for i in range(nu + 1):
                u = i / nu; v = (j / nv - 0.5) * 2
                w = math.sin(u * math.pi) * 0.18
                row.append(bm.verts.new((u * 0.5, v * w, -0.06 * (v * v) * math.sin(u * math.pi) - 0.08 * u * u)))
            rows.append(row)
        for j in range(nv):
            for i in range(nu):
                bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
        lf = mesh_obj('feuille', bm); lf.data.materials.append(leafm)
        for p in lf.data.polygons: p.use_smooth = True
        lf.location = tip; lf.rotation_euler = (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.4, 0.2), ang)
        sol = lf.modifiers.new('ep', 'SOLIDIFY'); sol.thickness = 0.004
plant(20.1, 4.6)

# ---------------------------------------------------------------- fauteuil bouclette + table d'appoint (coin lecture près de la baie)
boucle, bb_ = principled('bouclette crème', (0.86, 0.82, 0.74), 1.0, **{'Sheen Weight': 1.0, 'Sheen Roughness': 0.7})
noise_bump(boucle, bb_, scale=260, strength=0.6, detail=3)
FX, FY = 18.6, -0.6
box('fauteuil assise', (0.85, 0.8, 0.42), (FX, FY, 0.21), boucle, bevel=0.15, segments=6)
box('fauteuil dossier', (0.85, 0.25, 0.75), (FX + 0.33, FY, 0.52), boucle, bevel=0.12, segments=6).rotation_euler = (0, 0, math.radians(90))
for sy in (-1, 1):
    box('fauteuil bras', (0.8, 0.22, 0.55), (FX, FY + sy * 0.36, 0.3), boucle, bevel=0.1, segments=6)
cylinder('table appoint', 0.24, 0.03, (FX - 0.2, FY - 0.85, 0.5), oakm)
cylinder('pied table', 0.02, 0.5, (FX - 0.2, FY - 0.85, 0.25), brass)
cylinder('tasse', 0.04, 0.08, (FX - 0.15, FY - 0.8, 0.555), principled('tasse', (0.93, 0.92, 0.9), 0.2)[0])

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
neon = emission('néon rose', (1.0, 0.45, 0.75), 9)
nt_ = text('Alex', J('allura.ttf'), 0.75, (15.6, RY1 - 0.06, 2.55), neon, extrude=0.0)
nt_.data.bevel_depth = 0.008
try: nt_.data.fill_mode = 'NONE'
except Exception: pass
text('BRAND & MARKETING', J('archivo-black.ttf'), 0.11, (15.62, RY1 - 0.03, 2.28), brass, 0.004, spacing=1.2)
text('00', J('archivo-black.ttf'), 0.2, (BX - BW / 2, RY1 - 0.03, BZ + BH / 2 + 0.12), brass, 0.006)

# ---------------------------------------------------------------- lumières (appoint chaud, le soleil fait l'essentiel)
spot('spot bureau', (PX - 0.8, PY - 1.6, RH - 0.05), (PX, PY, DH), 250, (1.0, 0.85, 0.7), angle=34, soft=0.1)
spot('spot tableau', (BX, RY1 - 1.6, RH - 0.05), (BX, RY1, BZ), 300, (1.0, 0.9, 0.8), angle=42, soft=0.1)
area('lumière ciel', (RX1 - 0.4, 0, RH / 2), (RX0, 0, 1.0), 11, 600, (0.85, 0.9, 1.0), size_y=4.2)
area('rebond plafond', (12, 0, RH - 0.05), (12, 0, 0), 8, 250, (1.0, 0.92, 0.82), size_y=6)

# ---------------------------------------------------------------- caméra (point d'arrêt au sortir de l'ascenseur)
camera((10.2, -0.9, 1.45), (PX + 0.2, PY + 1.7, 1.25), lens=30, fstop=2.8, focus=(PX, PY + 0.1, DH + 0.4))
render(a)
