"""
Salle 01 · DUO by UNSEEN — rendu photo-réaliste (Blender / Cycles), d'après le Canva du projet.

- Univers des slides : fond charbon, mur rouge sang-de-bœuf, voilage de soie blanche qui tombe dans le noir,
  typographie or.
- L'image clé (Les Amants, Magritte 1928 / affiche finale) : deux bustes aux visages voilés de soie blanche,
  front contre front ; lui en costume sombre, elle en rose poudré.
- Les flacons : deux galets de verre dépoli qui s'emboîtent, rose poudré (arrondi) et bleu ardoise
  (à facettes), bague dorée et nœud de soie blanche, sur un socle de pierre brute.

Usage :  python blender/duo.py -- --in <assets> --out <image.png> [--w --h --samples]
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa

a = args()
sc = reset()
J = lambda f: os.path.join(a.inp, f)

# ---------------------------------------------------------------- matières
charcoal, cb = principled('enduit charbon', (0.022, 0.021, 0.023), 0.85)
noise_bump(charcoal, cb, scale=10, strength=0.12, color_mix=((0.016, 0.015, 0.017), (0.035, 0.033, 0.035)))
oxblood, ob = principled('enduit rouge', (0.12, 0.016, 0.014), 0.9)
noise_bump(oxblood, ob, scale=5, strength=0.45, detail=12, color_mix=((0.07, 0.009, 0.008), (0.19, 0.03, 0.025)))
floor, fb = principled('béton ciré', (0.03, 0.029, 0.03), 0.2, **{'Coat Weight': 0.5, 'Coat Roughness': 0.12})
noise_bump(floor, fb, scale=3, strength=0.03, color_mix=((0.02, 0.019, 0.021), (0.05, 0.048, 0.05)), rough_range=(0.15, 0.4))
ceiling, _ = principled('plafond', (0.015, 0.015, 0.016), 0.9)
stone, sb = principled('pierre brute', (0.16, 0.15, 0.135), 0.85)
noise_bump(stone, sb, scale=9, strength=0.8, detail=15, color_mix=((0.08, 0.075, 0.068), (0.24, 0.225, 0.2)))
gold, _ = principled('or', (0.95, 0.72, 0.42), 0.22, 1.0)
black_frame, _ = principled('cadre noir', (0.01, 0.01, 0.012), 0.35, 0.6)

def frosted(name, color, rough):
    m, b = principled(name, color, rough, **{'Transmission Weight': 1.0, 'IOR': 1.5})
    b.inputs['Coat Weight'].default_value = 0.5; b.inputs['Coat Roughness'].default_value = 0.1
    return m
rose_glass = frosted('verre rose poudré', (0.96, 0.66, 0.66), 0.38)
blue_glass = frosted('verre bleu ardoise', (0.42, 0.58, 0.78), 0.32)
silk, sk = principled('soie blanche', (0.88, 0.86, 0.82), 0.35, **{'Sheen Weight': 1.0, 'Sheen Roughness': 0.3})
sk.inputs['Subsurface Weight'].default_value = 0.25
noise_bump(silk, sk, scale=60, strength=0.08, detail=3)
suit, su = principled('drap sombre', (0.018, 0.018, 0.022), 0.8, **{'Sheen Weight': 0.6})
noise_bump(suit, su, scale=500, strength=0.05, detail=2)
dusty, du = principled('rose poudré', (0.55, 0.34, 0.33), 0.75, **{'Sheen Weight': 0.8})
noise_bump(dusty, du, scale=400, strength=0.05, detail=2)

# voilage : soie fine, transparente et translucide (s'illumine à contre-jour)
veil = C.materials.new('voilage'); veil.use_nodes = True
vn = veil.node_tree.nodes; vl = veil.node_tree.links
vn.remove(vn['Principled BSDF']); out = vn['Material Output']
tr = vn.new('ShaderNodeBsdfTransparent'); tl = vn.new('ShaderNodeBsdfTranslucent'); tl.inputs['Color'].default_value = (0.95, 0.94, 0.92, 1)
dif = vn.new('ShaderNodeBsdfDiffuse'); dif.inputs['Color'].default_value = (0.9, 0.89, 0.87, 1)
m1 = vn.new('ShaderNodeMixShader'); m1.inputs['Fac'].default_value = 0.4; vl.new(tl.outputs[0], m1.inputs[1]); vl.new(dif.outputs[0], m1.inputs[2])
m2 = vn.new('ShaderNodeMixShader'); m2.inputs['Fac'].default_value = 0.45; vl.new(tr.outputs[0], m2.inputs[1]); vl.new(m1.outputs[0], m2.inputs[2])
vl.new(m2.outputs[0], out.inputs['Surface'])

# ---------------------------------------------------------------- salle
box('sol', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, -0.1), floor)
box('plafond', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, RH + 0.1), ceiling)
box('mur rouge', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY1 + 0.1, RH / 2), oxblood)
box('mur nord', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY0 - 0.1, RH / 2), charcoal)
box('mur ascenseur', (0.2, RY1 - RY0, RH), (RX0 - 0.1, 0, RH / 2), charcoal)
box('mur baie', (0.2, RY1 - RY0, RH), (RX1 + 0.1, 0, RH / 2), charcoal)   # pas de vue : salle d'exposition fermée

def curtain(name, x, y0, y1, height, folds, amp, sway=0.0, mat=veil):
    bm = bmesh.new(); nu, nv = 160, 40; rows = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            u, v = i / nu, j / nv
            y = y0 + (y1 - y0) * u
            pleat = math.sin(u * folds * math.pi * 2) * amp * (0.6 + 0.4 * math.sin(u * 7.1 + 1.3))
            nz = noise.noise(Vector((u * 6, v * 2.5, x))) * amp * 0.8
            row.append(bm.verts.new((x + pleat + nz + sway * (1 - v) ** 2 * math.sin(u * 3), y, height * v)))
        rows.append(row)
    for j in range(nv):
        for i in range(nu):
            bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    o = mesh_obj(name, bm); o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
# deux pans de voilage qui tombent devant le mur rouge, comme sur les slides
curtain('voilage 1', 17.6, 3.6, 5.9, RH - 0.02, 6, 0.13, sway=0.3)
curtain('voilage 2', 18.4, 2.8, 5.0, RH - 0.02, 5, 0.12, sway=0.2)

# ---------------------------------------------------------------- Les Amants : deux bustes voilés, front contre front
def bust(cx, cy, facing, body_mat, lean, k=1.45):
    """Buste stylisé : épaules + cou + tête recouverte d'un voile de soie qui retombe sur les épaules."""
    g = []
    # épaules / torse : sections elliptiques, épaules larges et tombantes
    prof = [(0.00, .085, .17), (0.10, .10, .20), (0.20, .11, .23), (0.27, .105, .24), (0.31, .09, .21),
            (0.335, .07, .14), (0.35, .05, .06)]
    bm = bmesh.new(); seg = 40; rings = []
    for z, rx, ry in prof:
        rings.append([bm.verts.new((math.cos(i / seg * 6.2832) * rx, math.sin(i / seg * 6.2832) * ry, z)) for i in range(seg)])
    for j in range(len(rings) - 1):
        for i in range(seg):
            bm.faces.new((rings[j][i], rings[j][(i + 1) % seg], rings[j + 1][(i + 1) % seg], rings[j + 1][i]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    t = mesh_obj('torse', bm); t.data.materials.append(body_mat); smooth(t, 2)
    t.scale = (k, k, k); t.location = (cx, cy, 0.72)
    g.append(t)
    nk = cylinder('cou', 0.05 * k, 0.16 * k, (cx, cy, 0.72 + 0.4 * k), body_mat)
    # tête voilée : ellipsoïde + voile qui s'évase vers les épaules, plis verticaux, relief du nez et du front
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=40, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        th = math.atan2(y, x)
        if z < -0.35:   # le voile tombe et s'évase
            d = -0.35 - z
            r = math.hypot(x, y) + d * 1.6
            fold = 1 + 0.08 * math.sin(th * 9 + 1.3) * min(1, d * 3) + 0.04 * noise.noise(Vector((th * 2, z * 4, cx)))
            r *= fold
            x, y, z = math.cos(th) * r, math.sin(th) * r, -0.35 - d * 2.2
        # visage sous le tissu, tourné vers +X local : nez et front marqués
        front = max(0.0, x) * math.exp(-(y * y) / 0.06)
        nose = 0.24 * math.exp(-((z + 0.02) ** 2) / 0.015) * front
        chin = 0.1 * math.exp(-((z + 0.42) ** 2) / 0.02) * front
        brow = 0.05 * math.exp(-((z - 0.3) ** 2) / 0.05) * front
        x += nose + brow + chin
        v.co = Vector((x * 0.115, y * 0.1, z * 0.145))
    h = mesh_obj('tête voilée', bm); h.data.materials.append(silk); smooth(h, 1)
    h.scale = (k, k, k); h.location = (cx, cy, 0.72 + 0.6 * k)
    sol = h.modifiers.new('ep', 'SOLIDIFY'); sol.thickness = 0.004
    # orientation : face à l'autre buste, légère inclinaison vers lui
    for o in [t, h]:
        o.rotation_euler = (0, math.radians(lean), facing)
    return h

BX, BY = 14.75, 5.0   # estrade des bustes, devant le mur rouge
box('estrade', (1.7, 0.85, 0.72), (BX, BY, 0.36), stone, bevel=0.015)
GAP = 0.19
bust(BX - GAP, BY, 0.0, suit, -12)            # lui (costume sombre), regarde vers +X
bust(BX + GAP, BY, math.pi, dusty, -12)       # elle (rose poudré), regarde vers -X

# ---------------------------------------------------------------- socle + flacons
PX, PY = 14.55, 1.85
box('socle', (0.8, 0.8, 0.98), (PX, PY, 0.49), stone, bevel=0.015)
TOP = 0.98

def pebble(name, mat, faceted):
    """Galet de verre : base large et aplatie, épaules douces ; version à facettes pour le bleu."""
    bm = bmesh.new()
    if faceted:
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    else:
        bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        k = 1.0 + 0.18 * (-z)          # plus large en bas
        z = max(z, -0.82)              # assise plate
        v.co = Vector((x * 0.17 * k, y * 0.11 * k, (z + 0.82) * 0.15))
    o = mesh_obj(name, bm); o.data.materials.append(mat)
    if faceted:
        bv = o.modifiers.new('bevel', 'BEVEL'); bv.width = 0.003; bv.segments = 2
    else:
        smooth(o, 1)
    return o

def silk_knot(name, x, y, z, s):
    """Bague dorée + nœud de soie froissée (trois boucles bombées)."""
    cylinder(name + ' bague', 0.034 * s, 0.022 * s, (x, y, z + 0.011 * s), gold)
    for k in range(3):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1.0)
        for v in bm.verts:
            ang = math.atan2(v.co.y, v.co.x)
            lobe = 1 + 0.18 * math.sin(ang * 4 + k) + 0.1 * noise.noise(v.co * 4 + Vector((k, 0, 0)))
            v.co = Vector((v.co.x * 0.055 * lobe, v.co.y * 0.04 * lobe, v.co.z * 0.035))
        o = mesh_obj(name + ' soie', bm); o.data.materials.append(silk); smooth(o, 1)
        o.scale = (s, s, s)
        ang = k * 2.1
        o.location = (x + math.cos(ang) * 0.022 * s, y + math.sin(ang) * 0.018 * s, z + (0.045 + 0.015 * k) * s)
        o.rotation_euler = (0.5 * math.sin(ang), 0.5 * math.cos(ang), ang)

S = 1.35
rose = pebble('flacon rose', rose_glass, False); rose.scale = (S, S, S)
blue = pebble('flacon bleu', blue_glass, True); blue.scale = (S, S, S)
# emboîtés : se touchent et se penchent l'un vers l'autre ; tournés vers le visiteur
FACE = math.radians(-42)
def place(o, dx, tilt):
    rel = Vector((dx, 0, 0)); rel.rotate(Matrix.Rotation(FACE, 3, 'Z'))
    o.location = (PX + rel.x, PY + rel.y, TOP)
    o.rotation_euler = (0, math.radians(tilt), FACE)
    return rel
r1 = place(rose, -0.135 * S, 6)
r2 = place(blue, 0.135 * S, -6)
H = 0.25 * S
silk_knot('rose', PX + r1.x + 0.01, PY + r1.y, TOP + H - 0.005, S)
silk_knot('bleu', PX + r2.x - 0.01, PY + r2.y, TOP + H - 0.005, S)

# ---------------------------------------------------------------- mur rouge : affiche + typographie or
serif = J('InstrumentSerif-normal.ttf'); serif_i = J('InstrumentSerif-italic.ttf')
poster = J('poster.jpg')
if os.path.exists(poster):
    W, Hh = 0.9, 0.9 * 762 / 498
    box('cadre affiche', (W + 0.06, 0.04, Hh + 0.06), (10.6, RY1 - 0.02, 1.85), black_frame)
    plane('affiche', W, Hh, (10.6, RY1 - 0.045, 1.85), (math.radians(90), 0, 0), image_mat('affiche', poster, rough=0.5))
text('U N S E E N', serif, 0.24, (11.95, RY1 - 0.03, 3.05), gold, 0.006)
text('Feel what you cannot see.', serif_i, 0.12, (11.95, RY1 - 0.03, 2.8), gold, 0.003)
text('01', serif, 0.3, (12.05, RY1 - 0.03, 0.75), gold, 0.006)

# ---------------------------------------------------------------- lumières : clair-obscur
WARM = (1.0, 0.86, 0.72)
spot('projecteur flacons', (PX - 0.7, PY - 0.9, RH - 0.05), (PX, PY, TOP + 0.2), 900, WARM, angle=18, blend=0.6, soft=0.05)
spot('projecteur bustes', (BX - 1.6, BY - 1.8, RH - 0.05), (BX, BY, 1.7), 800, WARM, angle=22, blend=0.7, soft=0.08)
area('contre-jour bustes', (BX + 0.3, BY + 0.7, 2.8), (BX, BY, 1.7), 0.8, 80, (0.85, 0.88, 1.0))
spot('voilage', (18.0, 3.0, RH - 0.05), (18.0, 4.5, 1.2), 900, (0.9, 0.92, 1.0), angle=35, soft=0.1)
area('lettrage', (12.5, RY1 - 0.5, 3.6), (12.5, RY1, 2.9), 2.0, 140, WARM, size_y=0.12)
area('affiche', (10.6, RY1 - 0.5, 3.0), (10.6, RY1, 1.85), 1.0, 70, WARM, size_y=0.12)
area('remplissage', (10.5, -1.5, 3.0), (PX, PY, 1.0), 2.0, 25, (0.8, 0.85, 1.0))
world_hdri(J('studio.exr'), 0.05)
haze(0.004)

# ---------------------------------------------------------------- caméra
camera((9.6, -1.2, 1.45), (14.2, 3.6, 1.3), lens=32, fstop=2.2, focus=(PX, PY, TOP + 0.25))
render(a, exposure=0.0)
