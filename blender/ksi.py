"""
Étage · KSI × Meridian — projet personnel : une compagnie aérienne hyper-premium et son groupe hôtelier.

Un seul étage coupé en deux par un portique doré :
- à gauche, le salon première classe KSI Airlines (bleu nuit et or) : maquette d'avion sur socle, fauteuils
  de salon, écran du site KSI ;
- à droite, le lobby Meridian Hospitality Group (émeraude et or) : lustre en cristal, palmier, écran du site Meridian.
L'or (filet au sol, portique, lettrages) relie les deux marques.

Usage :  python blender/ksi.py -- --in <assets> --out <image.png> [--w --h --samples --seq]
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa

a = args()
sc = reset()
J = lambda f: os.path.join(a.inp, f)
rnd = random.Random(11)
SPLIT = 15.2   # frontière entre les deux univers (axe X)

# ---------------------------------------------------------------- matières
navy, nb = principled('laque bleu nuit', (0.012, 0.022, 0.07), 0.3, **{'Coat Weight': 0.5, 'Coat Roughness': 0.15})
noise_bump(navy, nb, scale=8, strength=0.03, color_mix=((0.01, 0.018, 0.06), (0.016, 0.03, 0.09)))
emerald, eb = principled('enduit émeraude', (0.01, 0.07, 0.045), 0.6)
noise_bump(emerald, eb, scale=9, strength=0.1, color_mix=((0.007, 0.055, 0.035), (0.016, 0.1, 0.065)))
gold, _ = principled('or', (0.95, 0.72, 0.38), 0.2, 1.0)
ceiling, _ = principled('plafond', (0.05, 0.05, 0.06), 0.9)
carpet, cpb = principled('moquette bleu nuit', (0.02, 0.03, 0.08), 1.0, **{'Sheen Weight': 0.5})
noise_bump(carpet, cpb, scale=500, strength=0.25, detail=2)
marble, mb = principled('marbre crème', (0.75, 0.70, 0.62), 0.15, **{'Coat Weight': 0.6, 'Coat Roughness': 0.05})
noise_bump(marble, mb, scale=3, strength=0.02, color_mix=((0.62, 0.56, 0.48), (0.85, 0.80, 0.72)))
white_paint, _ = principled('peinture avion', (0.9, 0.9, 0.92), 0.15, **{'Coat Weight': 1.0, 'Coat Roughness': 0.03})
navy_paint, _ = principled('livrée bleu nuit', (0.015, 0.03, 0.1), 0.12, 0.3, **{'Coat Weight': 1.0, 'Coat Roughness': 0.03})
leather, lb = principled('cuir cognac', (0.32, 0.13, 0.05), 0.45, **{'Coat Weight': 0.2})
noise_bump(leather, lb, scale=150, strength=0.06, detail=3)
velvet, _ = principled('velours émeraude', (0.01, 0.12, 0.07), 0.8, **{'Sheen Weight': 1.0, 'Sheen Roughness': 0.5})
stone, sb = principled('pierre noire', (0.03, 0.03, 0.035), 0.3, **{'Coat Weight': 0.4})
crystal, _ = principled('cristal', (1, 1, 1), 0.0, **{'Transmission Weight': 1.0, 'IOR': 1.6})
bezel, _ = principled('cadre écran', (0.01, 0.01, 0.01), 0.3, 0.5)

# ---------------------------------------------------------------- salle
box('plafond', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, RH + 0.1), ceiling)
# sol : moquette côté KSI, marbre côté Meridian, filet d'or à la frontière
box('sol ksi', (SPLIT - RX0, RY1 - RY0, 0.2), ((RX0 + SPLIT) / 2, 0, -0.1), carpet)
box('sol meridian', (RX1 - SPLIT, RY1 - RY0, 0.2), ((SPLIT + RX1) / 2, 0, -0.1), marble)
box('filet or', (0.05, RY1 - RY0, 0.012), (SPLIT, 0, 0.006), gold)
# murs du fond : bleu nuit à gauche, émeraude à droite
box('mur ksi', (SPLIT - RX0, 0.2, RH), ((RX0 + SPLIT) / 2, RY1 + 0.1, RH / 2), navy)
box('mur meridian', (RX1 - SPLIT, 0.2, RH), ((SPLIT + RX1) / 2, RY1 + 0.1, RH / 2), emerald)
box('mur nord', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY0 - 0.1, RH / 2), navy)
box('mur ascenseur', (0.2, RY1 - RY0, RH), (RX0 - 0.1, 0, RH / 2), navy)
box('mur est', (0.2, RY1 - RY0, RH), (RX1 + 0.1, 0, RH / 2), emerald)
# portique doré à la frontière, contre le mur du fond (deux colonnes + linteau)
for dx in (-0.45, 0.45):
    box('colonne', (0.14, 0.14, RH - 0.5), (SPLIT + dx, RY1 - 0.08, (RH - 0.5) / 2), gold, bevel=0.01)
box('linteau', (1.04, 0.16, 0.12), (SPLIT, RY1 - 0.08, RH - 0.44), gold, bevel=0.01)
# filets d'or horizontaux sur le mur KSI (esprit cabine première classe)
for z in (0.9, 3.6):
    box('filet mur', (SPLIT - 0.6 - RX0, 0.01, 0.02), ((RX0 + SPLIT - 0.6) / 2, RY1 - 0.005, z), gold)
# pilastres + corniche dorés sur le mur Meridian (esprit palace)
for x in (16.6, 19.6):
    box('pilastre', (0.24, 0.06, RH - 0.3), (x, RY1 - 0.03, (RH - 0.3) / 2), gold, bevel=0.008)
box('corniche', (RX1 - SPLIT - 0.5, 0.1, 0.1), ((SPLIT + 0.5 + RX1) / 2, RY1 - 0.05, RH - 0.25), gold, bevel=0.01)

# ---------------------------------------------------------------- écrans (captures des deux sites) + lettrages
def screen(x, img, z=2.0, w=2.1):
    h = w * 800 / 1280
    box('cadre', (w + 0.06, 0.05, h + 0.06), (x, RY1 - 0.03, z), bezel, bevel=0.008)
    plane('écran', w, h, (x, RY1 - 0.06, z), (math.radians(90), 0, 0), image_mat('site ' + img, J(img), emissive=1.3, rough=0.12))
def frame(img, x, y, z, w, wall='back', border=0.035):
    """Tirage encadré (cadre doré fin, passe-partout crème) accroché au mur du fond ou au mur est."""
    im = C.images.load(J(img)); h = w * im.size[1] / im.size[0]
    mat = image_mat('tirage ' + img, J(img), rough=0.35)
    if wall == 'back':
        box('cadre', (w + 2 * border + 0.08, 0.04, h + 2 * border + 0.08), (x, RY1 - 0.02, z), gold, bevel=0.006)
        box('passe-partout', (w + 0.08, 0.042, h + 0.08), (x, RY1 - 0.025, z), principled('passe', (0.85, 0.82, 0.76), 0.8)[0])
        plane('tirage', w, h, (x, RY1 - 0.05, z), (math.radians(90), 0, 0), mat)
        area('lampe tableau', (x, RY1 - 0.45, z + h / 2 + 0.25), (x, RY1, z), w * 0.6, 40 * w, (1.0, 0.88, 0.72), size_y=0.08)
    else:  # mur est (x = RX1), face au visiteur (-X)
        box('cadre', (0.04, w + 2 * border + 0.08, h + 2 * border + 0.08), (RX1 - 0.02, y, z), gold, bevel=0.006)
        box('passe-partout', (0.042, w + 0.08, h + 0.08), (RX1 - 0.025, y, z), principled('passe', (0.85, 0.82, 0.76), 0.8)[0])
        plane('tirage', w, h, (RX1 - 0.05, y, z), (math.radians(90), 0, math.radians(-90)), mat)
        area('lampe tableau', (RX1 - 0.45, y, z + h / 2 + 0.25), (RX1, y, z), w * 0.6, 40 * w, (1.0, 0.88, 0.72), size_y=0.08)
    return h

# --- KSI : l'avion, les cabines, le lounge, le service à bord
frame('p_sovereign.jpg', 12.75, 0, 2.62, 2.3)
frame('p_residence.jpg', 11.15, 0, 1.38, 0.95)
frame('p_executive.jpg', 12.75, 0, 1.38, 0.95)
frame('p_lounge.jpg', 14.25, 0, 1.38, 0.95)
frame('p_dome.jpg', 10.35, 0, 2.62, 0.95)
# --- Meridian : le lobby, le palace, les Maldives, Accor
frame('p_mer_home3.jpg', 18.1, 0, 2.25, 2.45)
frame('p_mer_home1.jpg', 0, 4.1, 2.4, 1.6, wall='east')
frame('p_mer_brand2.jpg', 0, 1.6, 2.4, 1.6, wall='east')
frame('p_accor.jpg', 0, -0.9, 2.4, 1.6, wall='east')
serif, serif_i = J('playfair-normal.ttf'), J('playfair-italic.ttf')
text('KSI AIRLINES', serif, 0.2, (11.6, RY1 - 0.03, 3.72), gold, 0.006, spacing=1.25)
text('Beyond First Class', serif_i, 0.12, (14.15, RY1 - 0.03, 3.74), gold, 0.004)
text('MERIDIAN', serif, 0.26, (16.95, RY1 - 0.03, 3.6), gold, 0.008, spacing=1.25)
text('Where the world’s finest journeys end', serif_i, 0.11, (16.95, RY1 - 0.03, 3.38), gold, 0.004)

# ---------------------------------------------------------------- côté KSI : maquette d'avion sur socle
PX, PY = 13.3, 2.4
box('socle avion', (1.1, 0.7, 0.95), (PX, PY, 0.475), stone, bevel=0.01)
box('plateau socle', (1.14, 0.74, 0.02), (PX, PY, 0.96), gold, bevel=0.004)
def aircraft(cx, cy, cz, s=0.55, yaw=-35):
    parts = []
    def add(o): parts.append(o); return o
    # fuselage : section ronde, nez et cône de queue effilés
    prof = [(-1.0, 0.0), (-0.96, 0.05), (-0.85, 0.095), (-0.6, 0.11), (0.6, 0.11), (0.8, 0.09), (0.95, 0.05), (1.02, 0.015)]
    bm = bmesh.new(); seg = 40; rings = []
    for x, r in prof:
        rings.append([bm.verts.new((x, math.cos(i / seg * 6.2832) * r, math.sin(i / seg * 6.2832) * r + (0.03 if x > 0.75 else 0) * (x - 0.75) * 4)) for i in range(seg)])
    for j in range(len(rings) - 1):
        for i in range(seg):
            bm.faces.new((rings[j][i], rings[j][(i + 1) % seg], rings[j + 1][(i + 1) % seg], rings[j + 1][i]))
    f = add(mesh_obj('fuselage', bm)); f.data.materials.append(navy_paint); smooth(f, 2)
    # filet doré (cheatline) et ventre bleu nuit
    add(box('cheatline', (1.5, 0.225, 0.012), (-0.05, 0, 0.02), gold))
    # ailes en flèche
    for sy in (-1, 1):
        bm = bmesh.new()
        v = [bm.verts.new(p) for p in [(0.15, sy * 0.1, -0.03), (-0.2, sy * 0.1, -0.03), (-0.45, sy * 0.95, 0.03), (-0.33, sy * 0.95, 0.03)]]
        bm.faces.new(v if sy > 0 else list(reversed(v)))
        w = add(mesh_obj('aile', bm)); w.data.materials.append(principled('aile', (0.55, 0.56, 0.6), 0.3, 0.6)[0])
        sol = w.modifiers.new('ep', 'SOLIDIFY'); sol.thickness = 0.025
        e = add(cylinder('réacteur', 0.045, 0.22, (0.0, sy * 0.4, -0.09), gold)); e.rotation_euler = (0, math.radians(90), 0)
        h = add(box('stabilisateur', (0.16, 0.3, 0.012), (0.86, sy * 0.17, 0.06), white_paint)); h.rotation_euler = (0, 0, sy * math.radians(-25))
    fin = add(box('dérive', (0.3, 0.012, 0.32), (0.85, 0, 0.24), gold)); fin.rotation_euler = (0, math.radians(-30), 0)
    add(box('filet dérive', (0.08, 0.014, 0.3), (0.83, 0, 0.24), gold)).rotation_euler = (0, math.radians(-30), 0)
    root = bpy.data.objects.new('avion', None); link(root)
    for o in parts: o.parent = root
    root.scale = (s, s, s); root.location = (cx, cy, cz); root.rotation_euler = (0, math.radians(-6), math.radians(yaw))
    return root
aircraft(PX, PY, 1.25, s=0.62)
cylinder('mât', 0.012, 0.27, (PX, PY, 1.1), gold)

# fauteuils de salon (cuir cognac) près de la baie, côté KSI
def lounge_chair(x, y, rot):
    parts = [box('assise', (0.75, 0.7, 0.32), (0, 0, 0.3), leather, bevel=0.08, segments=5),
             box('dossier', (0.2, 0.7, 0.6), (0.3, 0, 0.62), leather, bevel=0.08, segments=5)]
    for sy in (-1, 1): parts.append(box('accoudoir', (0.7, 0.14, 0.42), (0.02, sy * 0.36, 0.4), leather, bevel=0.06, segments=5))
    parts.append(box('socle fauteuil', (0.6, 0.55, 0.12), (0, 0, 0.07), gold, bevel=0.01))
    root = bpy.data.objects.new('fauteuil', None); link(root)
    for o in parts: o.parent = root
    root.location = (x, y, 0); root.rotation_euler = (0, 0, rot)
cream, cr_ = principled('cuir crème', (0.78, 0.70, 0.58), 0.4, **{'Coat Weight': 0.25})
noise_bump(cream, cr_, scale=150, strength=0.05, detail=3)
walnut, wn_ = principled('noyer', (0.17, 0.09, 0.045), 0.3, **{'Coat Weight': 0.5})
def residence_seat(x, y, rot):
    """Le fauteuil The Residence : coque en noyer, assise et dossier en cuir crème, console avec lampe dorée."""
    parts = [box('coque', (0.95, 0.9, 0.42), (0, 0, 0.21), walnut, bevel=0.05, segments=4),
             box('assise', (0.72, 0.62, 0.16), (-0.03, 0, 0.5), cream, bevel=0.06, segments=5),
             box('dossier', (0.2, 0.62, 0.85), (0.3, 0, 0.92), cream, bevel=0.08, segments=5),
             box('appui-tête', (0.16, 0.36, 0.2), (0.34, 0, 1.42), cream, bevel=0.07, segments=5),
             box('console', (0.9, 0.22, 0.62), (0.0, 0.56, 0.31), walnut, bevel=0.03),
             box('plateau console', (0.9, 0.24, 0.02), (0.0, 0.56, 0.63), gold)]
    for sy in (-1,):
        parts.append(box('accoudoir', (0.72, 0.12, 0.18), (-0.03, sy * 0.38, 0.66), cream, bevel=0.05, segments=4))
    lamp = cylinder('lampe', 0.05, 0.22, (0.25, 0.56, 0.75), gold, r2=0.08); parts.append(lamp)
    root = bpy.data.objects.new('residence', None); link(root)
    for o in parts: o.parent = root
    root.location = (x, y, 0); root.rotation_euler = (0, 0, rot)
    pl = C.lights.new('lampe residence', 'POINT'); pl.energy = 12; pl.color = (1.0, 0.8, 0.55); pl.shadow_soft_size = 0.05
    lo = link(C.objects.new('lampe residence', pl)); lo.parent = root; lo.location = (0.25, 0.56, 0.82)
residence_seat(11.55, 4.45, math.radians(71))
lounge_chair(13.85, 4.8, math.radians(-75))
# guéridon : champagne, flûtes, cloche de service dorée (le service à bord du site)
TX, TY = 12.55, 4.75
cylinder('guéridon', 0.3, 0.03, (TX, TY, 0.62), stone)
cylinder('pied guéridon', 0.03, 0.6, (TX, TY, 0.31), gold)
bottle_glass, _ = principled('verre bouteille', (0.02, 0.08, 0.04), 0.05, **{'Transmission Weight': 0.6, 'IOR': 1.5})
cylinder('bouteille', 0.045, 0.24, (TX - 0.12, TY + 0.05, 0.755), bottle_glass)
cylinder('col', 0.017, 0.1, (TX - 0.12, TY + 0.05, 0.92), bottle_glass, r2=0.012)
cylinder('capsule or', 0.02, 0.06, (TX - 0.12, TY + 0.05, 0.95), gold)
for dx, dy in ((0.06, -0.1), (0.13, -0.02)):
    cylinder('flûte', 0.026, 0.16, (TX + dx, TY + dy, 0.79), crystal, r2=0.02)
    cylinder('pied flûte', 0.003, 0.08, (TX + dx, TY + dy, 0.675), crystal)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, location=(TX + 0.05, TY + 0.15, 0.64))
dome = bpy.context.active_object; dome.scale = (1, 1, 0.8); dome.data.materials.append(gold); smooth(dome, 1)
cylinder('plat', 0.16, 0.01, (TX + 0.05, TY + 0.15, 0.64), gold)
# vitrine du partenariat FC Barcelona × KSI : le maillot sous verre, sur un pied laiton, face au visiteur
VX, VY = 10.45, 1.05
yaw = math.atan2(-(VX - 9.2), (VY + 1.6))
im = C.images.load(J('p_barca_maillot.jpg')); VW = 0.6; VH = VW * im.size[1] / im.size[0]
root = bpy.data.objects.new('vitrine barça', None); link(root); root.location = (VX, VY, 0); root.rotation_euler = (0, 0, yaw)
for o in [box('caisson', (VW + 0.12, 0.1, VH + 0.12), (0, 0, 1.25), gold, bevel=0.01),
          box('fond', (VW + 0.02, 0.102, VH + 0.02), (0, 0.0, 1.25), navy),
          box('pied vitrine', (0.06, 0.06, 0.75), (0, 0.05, 0.38), gold),
          box('base vitrine', (0.5, 0.35, 0.04), (0, 0.05, 0.02), gold, bevel=0.01)]:
    o.parent = root
mai = plane('maillot', VW, VH, (0, -0.052, 1.25), (math.radians(90), 0, 0), image_mat('maillot', J('p_barca_maillot.jpg'), emissive=0.35, rough=0.6)); mai.parent = root
pt = text('FC BARCELONA × KSI AIRLINES', J('playfair-normal.ttf'), 0.045, (0, -0.06, 1.25 - VH / 2 - 0.12), gold, 0.002, align='CENTER'); pt.parent = root
spot('spot maillot', (VX - 0.3, VY - 1.4, RH - 0.05), (VX, VY, 1.25), 420, (1.0, 0.92, 0.82), angle=22, soft=0.06)
# photo des ambassadeurs, petit format sur le pupitre à côté


# ---------------------------------------------------------------- côté Meridian : lustre, palmier, banquette
LX, LY = 17.6, 2.6
cylinder('tige lustre', 0.012, 0.9, (LX, LY, RH - 0.45), gold)
for k, (r, z, n) in enumerate([(0.75, RH - 1.15, 36), (0.55, RH - 1.35, 28), (0.33, RH - 1.55, 18)]):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.018, location=(LX, LY, z))
    ring = bpy.context.active_object; ring.data.materials.append(gold)
    for i in range(n):
        t = i / n * math.pi * 2
        for j in range(3):   # pampilles en cascade
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.028 - j * 0.004,
                                                  location=(LX + math.cos(t) * r, LY + math.sin(t) * r, z - 0.07 - j * 0.07))
            c = bpy.context.active_object; c.data.materials.append(crystal)
    cylinder('ampoules', r * 0.95, 0.02, (LX, LY, z + 0.02), emission('flamme %d' % k, (1.0, 0.8, 0.55), 12))
l = C.lights.new('lustre', 'POINT'); l.energy = 380; l.color = (1.0, 0.82, 0.6); l.shadow_soft_size = 0.4
link(C.objects.new('lustre', l)).location = (LX, LY, RH - 1.35)
# palmier en pot
def palm(px, py):
    cylinder('pot', 0.3, 0.6, (px, py, 0.3), gold, r2=0.24)
    trunk = cylinder('tronc', 0.05, 1.4, (px, py, 1.25), principled('tronc', (0.2, 0.13, 0.07), 0.9)[0], r2=0.035)
    leafm, _ = principled('palme', (0.03, 0.16, 0.05), 0.5, **{'Subsurface Weight': 0.15})
    for k in range(18):
        ang = k * 2.4 + rnd.random() * 0.3; L_ = 1.1 + rnd.random() * 0.5
        bm = bmesh.new(); nu = 24; rows = []
        for j in range(3):
            row = []
            for i in range(nu + 1):
                u = i / nu; w = math.sin(u * math.pi) * 0.2 * (j - 1)
                droop = -0.55 * u * u * L_
                row.append(bm.verts.new((u * L_, w, droop + abs(w) * 0.3)))
            rows.append(row)
        for j in range(2):
            for i in range(nu):
                bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
        lf = mesh_obj('palme', bm); lf.data.materials.append(leafm)
        for p in lf.data.polygons: p.use_smooth = True
        lf.location = (px, py, 1.95); lf.rotation_euler = (rnd.uniform(-0.2, 0.2), -0.25, ang)
palm(20.2, 4.9)
# banquette de velours émeraude sous l'écran Meridian
box('banquette', (2.0, 0.6, 0.42), (18.1, RY1 - 0.65, 0.25), velvet, bevel=0.1, segments=5)
box('pieds banquette', (1.9, 0.5, 0.05), (18.1, RY1 - 0.65, 0.025), gold)

# ---------------------------------------------------------------- lumières
WARM = (1.0, 0.82, 0.62)
spot('spot avion', (PX - 0.8, PY - 1.4, RH - 0.05), (PX, PY, 1.25), 700, (1.0, 0.92, 0.85), angle=26, soft=0.08)
spot('spot ksi', (12.4, RY1 - 1.8, RH - 0.05), (12.4, RY1, 2.4), 380, (0.85, 0.9, 1.0), angle=45, soft=0.1)
spot('spot meridian', (18.1, RY1 - 1.8, RH - 0.05), (18.1, RY1, 2.4), 380, WARM, angle=45, soft=0.1)
spot('portique', (SPLIT, RY1 - 1.2, RH - 0.05), (SPLIT, RY1, 2.0), 300, WARM, angle=30, soft=0.1)
area('gorge ksi', ((RX0 + SPLIT) / 2, RY1 - 0.4, RH - 0.15), ((RX0 + SPLIT) / 2, RY1, 1.5), 12, 220, (0.6, 0.7, 1.0), size_y=0.1)
area('remplissage', (10.0, -2.0, 3.2), (15, 2, 1), 3, 160, (1.0, 0.92, 0.85))
world_hdri(J('studio.exr'), 0.08)
haze(0.004)

camera((9.2, -1.6, 1.5), (14.9, 3.9, 1.55), lens=28, fstop=2.8, focus=(PX, PY, 1.2))
render(a)
