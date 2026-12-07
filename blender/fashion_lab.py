"""
Salle 03 · Fashion Lab — atelier-boutique de luxe, le soir (Blender / Cycles).

Univers repris du Canva du projet : brun chocolat, bordeaux, typographie crème avec « Lab » manuscrit,
mannequins sur socles crème, lumière chaude de boutique. Le miroir connecté affiche l'appli (page 8 du Canva).

Usage :  python blender/fashion_lab.py -- --in <assets> --out <image.png> [--w --h --samples]
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa

a = args()
sc = reset()
J = lambda f: os.path.join(a.inp, f)

# ---------------------------------------------------------------- matières
choco, cb = principled('enduit chocolat', (0.075, 0.045, 0.032), 0.85)
noise_bump(choco, cb, scale=12, strength=0.12, color_mix=((0.055, 0.033, 0.024), (0.10, 0.062, 0.045)))
ceiling, _ = principled('plafond', (0.04, 0.03, 0.025), 0.9)

# parquet de chêne : lames (texture « brique » étirée) + veinage
oak = C.materials.new('parquet chêne'); oak.use_nodes = True
nt = oak.node_tree; n = nt.nodes; L = nt.links; ob = n['Principled BSDF']
ob.inputs['Roughness'].default_value = 0.35; ob.inputs['Coat Weight'].default_value = 0.25; ob.inputs['Coat Roughness'].default_value = 0.2
tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 1)
L.new(tc.outputs['Object'], mp.inputs['Vector'])
br = n.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.0; br.inputs['Mortar Size'].default_value = 0.004
br.inputs['Brick Width'].default_value = 1.8; br.inputs['Row Height'].default_value = 0.18; br.offset = 0.37; br.inputs['Bias'].default_value = 0.2
br.inputs['Color1'].default_value = (0.36, 0.22, 0.13, 1); br.inputs['Color2'].default_value = (0.28, 0.16, 0.09, 1)
br.inputs['Mortar'].default_value = (0.08, 0.05, 0.03, 1)
L.new(mp.outputs['Vector'], br.inputs['Vector'])
mg = n.new('ShaderNodeMapping'); mg.inputs['Scale'].default_value = (1.5, 70, 1); L.new(tc.outputs['Object'], mg.inputs['Vector'])
wv = n.new('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = 1.0; wv.inputs['Detail'].default_value = 6
L.new(mg.outputs['Vector'], wv.inputs['Vector'])  # fil du bois étiré dans le sens des lames
mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.45
L.new(br.outputs['Color'], mx.inputs['A']); L.new(wv.outputs['Color'], mx.inputs['B'])
L.new(mx.outputs['Result'], ob.inputs['Base Color'])
bmp = n.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.15; bmp.invert = True
L.new(br.outputs['Fac'], bmp.inputs['Height']); L.new(bmp.outputs['Normal'], ob.inputs['Normal'])

travertine, tb = principled('travertin crème', (0.80, 0.73, 0.62), 0.6)
noise_bump(travertine, tb, scale=30, strength=0.35, detail=10, color_mix=((0.66, 0.58, 0.47), (0.88, 0.82, 0.72)))
linen, lb = principled('lin naturel', (0.78, 0.70, 0.58), 0.9, **{'Sheen Weight': 0.4})
noise_bump(linen, lb, scale=380, strength=0.08, detail=2)
brass, _ = principled('laiton', (0.86, 0.66, 0.38), 0.28, 1.0)
silk_red, sr = principled('soie bordeaux', (0.17, 0.008, 0.02), 0.28, **{'Sheen Weight': 1.0, 'Sheen Roughness': 0.25, 'Coat Weight': 0.2})
velvet, vb = principled('velours bordeaux', (0.25, 0.012, 0.025), 0.85, **{'Sheen Weight': 1.0, 'Sheen Roughness': 0.5})
bezel, _ = principled('cadre écran', (0.01, 0.01, 0.01), 0.3, 0.5)
cream_text, _ = principled('crème', (0.9, 0.85, 0.76), 0.5)

# ---------------------------------------------------------------- salle
box('sol', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, -0.1), oak)
box('plafond', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, RH + 0.1), ceiling)
box('mur fond', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY1 + 0.1, RH / 2), choco)
box('mur nord', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY0 - 0.1, RH / 2), choco)
box('mur ascenseur', (0.2, RY1 - RY0, RH), (RX0 - 0.1, 0, RH / 2), choco)
box('ciel', (0.05, RY1 - RY0, RH), (RX1 + 0.6, 0, RH / 2), emission('nuit', (0.12, 0.16, 0.32), 0.8))
# plinthe laiton au pied du mur du fond
box('plinthe', (RX1 - RX0, 0.02, 0.06), ((RX0 + RX1) / 2, RY1 - 0.01, 0.03), brass)

def curtain(name, x, y0, y1, height, folds, amp, mat):
    bm = bmesh.new(); nu, nv = 140, 30; rows = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            u, v = i / nu, j / nv
            y = y0 + (y1 - y0) * u
            dx = math.sin(u * folds * math.pi * 2) * amp + noise.noise(Vector((u * 5, v * 2, x))) * amp * 0.6
            row.append(bm.verts.new((x + dx, y, height * v)))
        rows.append(row)
    for j in range(nv):
        for i in range(nu):
            bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    o = mesh_obj(name, bm); o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    s = o.modifiers.new('ep', 'SOLIDIFY'); s.thickness = 0.01
    return o
curtain('velours gauche', RX1 - 0.3, RY0 + 0.1, -1.0, RH - 0.05, 9, 0.11, velvet)
curtain('velours droite', RX1 - 0.3, 1.0, RY1 - 0.1, RH - 0.05, 9, 0.11, velvet)

# ---------------------------------------------------------------- socle + mannequin de couture
PX, PY = 14.0, 2.2
box('socle bas', (1.15, 1.15, 0.32), (PX, PY, 0.16), travertine, bevel=0.01)
box('socle haut', (0.8, 0.8, 0.3), (PX, PY, 0.47), travertine, bevel=0.01)
TOP = 0.62

def dress_form():
    prof = [(0.00, .17, .13), (0.08, .176, .136), (0.18, .16, .122), (0.27, .137, .105), (0.36, .152, .116),
            (0.45, .165, .124), (0.53, .162, .116), (0.60, .14, .095), (0.645, .09, .07), (0.67, .05, .048),
            (0.74, .046, .046), (0.76, .03, .03)]
    bm = bmesh.new(); seg = 48; rings = []
    for z, rx, ry in prof:
        ring = []
        for i in range(seg):
            t = i / seg * math.pi * 2
            ring.append(bm.verts.new((math.cos(t) * rx, math.sin(t) * ry, z)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(seg):
            bm.faces.new((rings[k][i], rings[k][(i + 1) % seg], rings[k + 1][(i + 1) % seg], rings[k + 1][i]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    o = mesh_obj('mannequin', bm); o.data.materials.append(linen)
    for p in o.data.polygons: p.use_smooth = True
    o.scale = (1.25, 1.25, 1.25); o.location = (PX, PY, TOP + 0.62); o.rotation_euler = (0, 0, math.radians(-35))
    m = o.modifiers.new('sub', 'SUBSURF'); m.levels = 2; m.render_levels = 2
    return o
# (mannequin de couture abandonné : peu crédible habillé par code)

# veste de laine camel portée sur le mannequin : coque légèrement plus large que le buste + manches tombantes
def jacket():
    prof = [(0.10, .185, .148), (0.18, .168, .132), (0.27, .146, .115), (0.36, .16, .126),
            (0.45, .174, .134), (0.53, .172, .126), (0.60, .152, .106), (0.64, .105, .082), (0.665, .066, .062)]
    wool, wb = principled('laine bordeaux', (0.16, 0.012, 0.022), 0.8, **{'Sheen Weight': 0.8, 'Sheen Roughness': 0.5})
    noise_bump(wool, wb, scale=420, strength=0.07, detail=2)
    bm = bmesh.new(); seg = 48; rings = []
    for z, rx, ry in prof:
        ring = []
        for i in range(seg):
            t = i / seg * math.pi * 2
            if abs(math.sin(t)) < 0.12 and math.cos(t) > 0 and z < 0.55:   # ouverture devant (veste ouverte)
                k = 0.97
            else:
                k = 1.0
            ring.append(bm.verts.new((math.cos(t) * rx * 1.04 * k, math.sin(t) * ry * 1.06, z)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(seg):
            bm.faces.new((rings[k][i], rings[k][(i + 1) % seg], rings[k + 1][(i + 1) % seg], rings[k + 1][i]))
    for side in (-1, 1):   # manches
        sl = []
        for j in range(14):
            v = j / 13; ring = []
            cy = side * (0.175 + 0.02 * v); cz = 0.60 - v * 0.52; r = 0.05 - 0.008 * v
            for i in range(18):
                t = i / 18 * math.pi * 2
                ring.append(bm.verts.new((math.cos(t) * r + 0.01 * v, cy + math.sin(t) * r * 0.85, cz)))
            sl.append(ring)
        for j in range(len(sl) - 1):
            for i in range(18):
                bm.faces.new((sl[j][i], sl[j][(i + 1) % 18], sl[j + 1][(i + 1) % 18], sl[j + 1][i]))
    o = mesh_obj('veste', bm); o.data.materials.append(wool)
    for p in o.data.polygons: p.use_smooth = True
    o.scale = form.scale; o.location = form.location; o.rotation_euler = form.rotation_euler
    sol = o.modifiers.new('ep', 'SOLIDIFY'); sol.thickness = 0.008
    m = o.modifiers.new('sub', 'SUBSURF'); m.levels = 2; m.render_levels = 2
    return o

# écharpe de soie bordeaux posée sur l'épaule : ruban modélisé (devant -> épaule -> dos)
def scarf():
    K = 1.25
    pts = [(.10, -.20, .05), (.11, -.165, .30), (.13, -.13, .52), (.14, -.05, .655), (.14, .04, .665),
           (.13, .12, .55), (.11, .16, .32), (.09, .17, .12)]
    def cr(p0, p1, p2, p3, t):
        return tuple(0.5 * ((2 * p1[i]) + (-p0[i] + p2[i]) * t + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * t * t
                            + (-p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]) * t ** 3) for i in range(3))
    P = [pts[0]] + pts + [pts[-1]]; path = []
    for k in range(1, len(P) - 2):
        for t in range(8): path.append(cr(P[k - 1], P[k], P[k + 1], P[k + 2], t / 8))
    path.append(pts[-1])
    bm = bmesh.new(); left, right = [], []
    for i, (x, y, z) in enumerate(path):
        w = 0.032 + 0.008 * math.sin(i * 0.4); tw = 0.35 * math.sin(i * 0.2)
        out = 0.012  # léger décollement du buste
        left.append(bm.verts.new((x + out - w * math.sin(tw) * 0.2, y - w * math.sin(tw), z + w * 0.0)))
        right.append(bm.verts.new((x + out - 2 * w, y + w * math.sin(tw), z)))
    for i in range(len(path) - 1):
        bm.faces.new((left[i], left[i + 1], right[i + 1], right[i]))
    o = mesh_obj('écharpe', bm); o.data.materials.append(silk_red)
    o.scale = (K, K, K); o.location = form.location; o.rotation_euler = form.rotation_euler
    sol = o.modifiers.new('ep', 'SOLIDIFY'); sol.thickness = 0.004
    smooth(o, 2)
    return o
# (écharpe retirée : rendu peu crédible)

# ---------------------------------------------------------------- objet de la salle : pulls pliés + smartphone géant
# (Fashion Lab = la garde-robe dans le téléphone)
knit_cols = [(0.09, 0.004, 0.012), (0.30, 0.15, 0.06), (0.72, 0.64, 0.52), (0.06, 0.03, 0.018), (0.40, 0.24, 0.12)]
def knit(color, i):
    m, b = principled('maille %d' % i, color, 0.9, **{'Sheen Weight': 1.0, 'Sheen Roughness': 0.6})
    nt = m.node_tree; tc_ = nt.nodes.new('ShaderNodeTexCoord'); wv_ = nt.nodes.new('ShaderNodeTexWave')
    wv_.inputs['Scale'].default_value = 140; wv_.inputs['Distortion'].default_value = 0.6; wv_.bands_direction = 'X'
    nt.links.new(tc_.outputs['Object'], wv_.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35
    nt.links.new(wv_.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
SX, SY = PX - 0.17, PY + 0.12
z = TOP
for i, col in enumerate(knit_cols):
    hgt = 0.085 + 0.012 * (i % 2)
    o = box('pull plié', (0.5, 0.4, hgt), (SX + 0.012 * math.sin(i * 2.1), SY + 0.01 * math.cos(i * 1.7), z + hgt / 2), knit(col, i), bevel=0.03, segments=4)
    o.rotation_euler = (0, 0, math.radians(4 * math.sin(i * 1.9)))
    smooth(o, 1)
    z += hgt - 0.004
# smartphone géant posé debout, écran vers le visiteur
cam_xy = Vector((9.3, -1.6)); ph = Vector((PX + 0.2, PY - 0.2))
dvec = (cam_xy - ph).normalized(); ang = math.atan2(dvec.x, -dvec.y)
titanium, _ = principled('titane', (0.08, 0.075, 0.07), 0.3, 1.0)
PHW, PHH = 0.34, 0.34 * 896 / 420
phone = box('téléphone', (PHW + 0.025, 0.022, PHH + 0.03), (ph.x, ph.y, TOP + (PHH + 0.03) / 2 + 0.02), titanium, bevel=0.022, segments=6)
phone.rotation_euler = (math.radians(-8), 0, ang)
scr = plane('écran téléphone', PHW, PHH, (0, -0.0115, 0), (math.radians(90), 0, 0), image_mat('appli mobile', J('phone.jpg'), emissive=1.6, rough=0.08))
scr.parent = phone
box('support', (0.12, 0.08, 0.02), (ph.x, ph.y - 0.04, TOP + 0.01), brass, bevel=0.004).rotation_euler = (0, 0, ang)

# ---------------------------------------------------------------- portant de vêtements (mur du fond)
RAIL_Y, RAIL_Z, R0, R1 = RY1 - 0.55, 1.75, 10.6, 13.3
cylinder('montant g', 0.016, RAIL_Z, (R0, RAIL_Y, RAIL_Z / 2), brass)
cylinder('montant d', 0.016, RAIL_Z, (R1, RAIL_Y, RAIL_Z / 2), brass)
barre = cylinder('barre', 0.016, R1 - R0 + 0.04, ((R0 + R1) / 2, RAIL_Y, RAIL_Z), brass); barre.rotation_euler = (0, math.radians(90), 0)
for x in (R0, R1):
    b = cylinder('pied portant', 0.016, 0.6, (x, RAIL_Y, 0.02), brass); b.rotation_euler = (math.radians(90), 0, 0)

palette = [(0.86, 0.80, 0.70), (0.55, 0.38, 0.24), (0.18, 0.10, 0.07), (0.33, 0.02, 0.04), (0.04, 0.035, 0.035),
           (0.74, 0.64, 0.50), (0.62, 0.50, 0.38), (0.30, 0.20, 0.14), (0.88, 0.85, 0.80), (0.45, 0.05, 0.07)]
def garment(i, x, color):
    """Vêtement sur cintre : corps en volume (section elliptique, plis) + deux manches qui tombent."""
    L_ = 0.78 + 0.18 * noise.noise(Vector((i * 1.7, 0, 0))) + (0.28 if i % 4 == 1 else 0)
    top = RAIL_Z - 0.07; seg = 28; rings = []
    bm = bmesh.new()
    for j in range(25):
        v = j / 24
        w = 0.07 + 0.16 * min(1, v / 0.07) if v < 0.07 else 0.225 - 0.02 * math.sin(v * math.pi) + 0.03 * v
        d = 0.03 + 0.05 * min(1, v / 0.12) + 0.01 * math.sin(v * 3)
        ring = []
        for k in range(seg):
            t = k / seg * math.pi * 2
            fold = 1 + (0.05 * math.sin(t * 7 + i * 1.9) + 0.04 * noise.noise(Vector((t, v * 4, i)))) * v
            ring.append(bm.verts.new((math.cos(t) * d * fold, math.sin(t) * w * fold, top - v * L_)))
        rings.append(ring)
    for j in range(len(rings) - 1):
        for k in range(seg):
            bm.faces.new((rings[j][k], rings[j][(k + 1) % seg], rings[j + 1][(k + 1) % seg], rings[j + 1][k]))
    bm.faces.new(list(reversed(rings[0])))
    # manches
    for side in (-1, 1):
        sl = []; SL = 0.62 * L_ / 0.9 if i % 3 else 0.35
        for j in range(12):
            v = j / 11; ring = []
            cy = side * (0.215 + 0.03 * v); cz = top - 0.06 - v * SL; r = 0.045 + 0.012 * v
            for k in range(16):
                t = k / 16 * math.pi * 2
                ring.append(bm.verts.new((math.cos(t) * r * 0.8 + 0.01, cy + math.sin(t) * r * 0.6, cz)))
            sl.append(ring)
        for j in range(len(sl) - 1):
            for k in range(16):
                bm.faces.new((sl[j][k], sl[j][(k + 1) % 16], sl[j + 1][(k + 1) % 16], sl[j + 1][k]))
    o = mesh_obj('vêtement', bm)
    m, b = principled('tissu %d' % i, color, 0.88, **{'Sheen Weight': 0.7, 'Sheen Roughness': 0.4})
    noise_bump(m, b, scale=300, strength=0.05, detail=2)
    o.data.materials.append(m)
    smooth(o, 1)
    o.location = (x, RAIL_Y, 0); o.rotation_euler = (0, 0, math.radians(12 * math.sin(i * 1.3)))
    # cintre (crochet + barre)
    h = cylinder('cintre', 0.006, 0.42, (x, RAIL_Y, top + 0.01), brass); h.rotation_euler = (math.radians(90), 0, 0)
    cylinder('crochet', 0.004, 0.07, (x, RAIL_Y, RAIL_Z - 0.03), brass)
    return o
# vêtements suspendus perpendiculairement à la barre, comme sur un vrai portant
for i in range(11):
    x = R0 + 0.2 + i * 0.25
    garment(i, x, palette[i % len(palette)])

# ---------------------------------------------------------------- mur du fond : lettrage + miroir connecté
y_wall = RY1 - 0.02
text('FASHION', J('archivo-black.ttf'), 0.30, (10.75, y_wall, 2.45), brass, 0.012, spacing=1.05)
text('Lab', J('allura.ttf'), 0.6, (11.9, y_wall - 0.012, 2.12), brass, 0.008)
text('03', J('archivo-black.ttf'), 0.16, (10.75, y_wall, 2.2), brass, 0.008)
SW, SH = 2.3, 2.3 * 452 / 1052
box('cadre écran', (SW + 0.08, 0.05, SH + 0.08), (16.6, RY1 - 0.03, 1.75), bezel, bevel=0.01)
plane('écran', SW, SH, (16.6, RY1 - 0.06, 1.75), (math.radians(90), 0, 0), image_mat('appli', J('app.jpg'), emissive=1.4, rough=0.15))

# ---------------------------------------------------------------- lumières (chaudes, boutique)
WARM = (1.0, 0.76, 0.52)
spot('spot objet', (PX - 1.2, PY - 1.4, RH - 0.05), (PX, PY, TOP + 0.3), 480, WARM, angle=24, soft=0.08)
spot('spot portant', ((R0 + R1) / 2, RAIL_Y - 2.0, RH - 0.05), ((R0 + R1) / 2, RAIL_Y, 1.2), 650, WARM, angle=42, soft=0.1)
spot('spot lettrage', (11.7, RY1 - 1.3, RH - 0.05), (11.7, RY1, 2.45), 700, WARM, angle=30, soft=0.1)
area('gorge', ((RX0 + RX1) / 2, RY1 - 0.4, RH - 0.2), ((RX0 + RX1) / 2, RY1, 2.0), 17, 400, WARM, size_y=0.12)
area('fenêtre', (RX1 - 0.6, 0, RH / 2), (RX0, 0, RH / 2), 4, 180, (0.55, 0.65, 1.0), size_y=3.5)
area('remplissage', (8.0, -3.0, RH - 0.1), (12, 1, 0), 3, 120, (1.0, 0.85, 0.7))
world_hdri(J('studio.exr'), 0.08)
haze(0.006)

# ---------------------------------------------------------------- caméra (point d'arrêt de la visite)
camera((9.3, -1.6, 1.5), (PX - 0.7, PY + 1.6, 1.4), lens=32, fstop=2.4, focus=(PX, PY, TOP + 1.0))
render(a)
