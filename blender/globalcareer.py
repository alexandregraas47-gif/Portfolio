"""
Étage · GlobalCareer — projet personnel : la recherche d'emploi international transformée en voyage.

Un showroom produit, esprit keynote (bleu nuit, champagne) :
- au mur, le nom et la promesse « From career search to career journey » ;
- au centre, le globe lumineux sur sa colonne, trajectoires champagne au départ de Berlin et petit avion en vol ;
- à droite, l'appli en grand (page Japon) et une table de présentation : laptop (vol Berlin → Japon),
  tablette (offres) et téléphone (accueil), avec de vraies captures de l'interface sur données de démonstration.

Usage :  python blender/globalcareer.py -- --in <assets> --out <image.png> [--w --h --samples --seq]
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa

a = args()
sc = reset()
J = lambda f: os.path.join(a.inp, f)

# ---------------------------------------------------------------- matières
wall, wb = principled('enduit bleu nuit', (0.014, 0.022, 0.055), 0.75)
noise_bump(wall, wb, scale=9, strength=0.06, color_mix=((0.011, 0.018, 0.045), (0.02, 0.03, 0.07)))
floor, fb = principled('pierre noire polie', (0.012, 0.012, 0.015), 0.12, **{'Coat Weight': 0.8, 'Coat Roughness': 0.04})
noise_bump(floor, fb, scale=2.5, strength=0.01, color_mix=((0.008, 0.008, 0.01), (0.022, 0.022, 0.026)))
ceiling, _ = principled('plafond', (0.02, 0.022, 0.03), 0.9)
champ, _ = principled('champagne brossé', (0.94, 0.80, 0.62), 0.28, 1.0)
stone, _ = principled('socle laqué', (0.01, 0.012, 0.02), 0.2, **{'Coat Weight': 0.8, 'Coat Roughness': 0.05})
bezel, _ = principled('cadre écran', (0.006, 0.006, 0.008), 0.3, 0.5)
leather, lb = principled('cuir crème', (0.72, 0.64, 0.53), 0.42, **{'Coat Weight': 0.25})
noise_bump(leather, lb, scale=150, strength=0.05, detail=3)
shell, _ = principled('coque bleu nuit', (0.012, 0.018, 0.04), 0.25, **{'Coat Weight': 0.7, 'Coat Roughness': 0.06})
white_paint, _ = principled('peinture avion', (0.9, 0.9, 0.92), 0.15, **{'Coat Weight': 1.0, 'Coat Roughness': 0.03})
glow = emission('trajectoire', (1.0, 0.66, 0.34), 2.6)
pin = emission('repère', (1.0, 0.88, 0.7), 18.0)
strip = emission('ligne lumineuse', (1.0, 0.84, 0.64), 5.0)
white_txt = emission('lettrage blanc', (0.95, 0.95, 0.98), 2.2)
champ_txt = emission('lettrage champagne', (0.94, 0.80, 0.6), 2.0)

# ---------------------------------------------------------------- salle
box('plafond', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, RH + 0.1), ceiling)
box('sol', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, -0.1), floor)
box('mur fond', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY1 + 0.1, RH / 2), wall)
box('mur nord', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY0 - 0.1, RH / 2), wall)
box('mur ascenseur', (0.2, RY1 - RY0, RH), (RX0 - 0.1, 0, RH / 2), wall)
box('mur est', (0.2, RY1 - RY0, RH), (RX1 + 0.1, 0, RH / 2), wall)
# gorges lumineuses champagne au plafond (lignes de cabine) et plinthe lumineuse
for y in (-1.0, 2.0, 5.0):
    box('gorge', (RX1 - RX0 - 1.0, 0.05, 0.012), ((RX0 + RX1) / 2, y, RH - 0.01), strip)
box('plinthe', (RX1 - RX0, 0.02, 0.012), ((RX0 + RX1) / 2, RY1 - 0.02, 0.04), strip)
# ---------------------------------------------------------------- mur du fond : le nom, la promesse, et l'appli en grand
def screen(img, x, z, w, glow_k=1.2):
    im = C.images.load(J(img)); h = w * im.size[1] / im.size[0]
    box('cadre', (w + 0.05, 0.05, h + 0.05), (x, RY1 - 0.03, z), bezel, bevel=0.008)
    plane('écran ' + img, w, h, (x, RY1 - 0.06, z), (math.radians(90), 0, 0), image_mat(img, J(img), emissive=glow_k, rough=0.1))
    return h
SX = 18.4
h = screen('ui_offers.jpg', SX, 2.4, 4.2, 1.2)
TX = 12.5
text('GlobalCareer.', J('Inter-SemiBold.otf'), 0.62, (TX, RY1 - 0.05, 2.55), white_txt, extrude=0.004, align='CENTER')
text('FROM CAREER SEARCH TO CAREER JOURNEY', J('Inter-Medium.otf'), 0.12, (TX, RY1 - 0.05, 2.15), champ_txt,
     extrude=0.002, spacing=1.25, align='CENTER')
box('filet', (2.4, 0.01, 0.006), (TX, RY1 - 0.02, 1.95), strip)

# ---------------------------------------------------------------- le globe
GX, GY, GZ, R = 13.25, 1.7, 1.45, 0.56
root = bpy.data.objects.new('globe', None); link(root)

def ll(lat, lon, r=1.0):
    la, lo = math.radians(lat), math.radians(lon)
    return Vector((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la))) * r

bm = bmesh.new(); NU, NV = 128, 64
uvl = bm.loops.layers.uv.new()
grid = [[bm.verts.new(ll(-90 + 180 * j / NV, -180 + 360 * i / NU)) for i in range(NU + 1)] for j in range(NV + 1)]
for j in range(NV):
    for i in range(NU):
        f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
        for lp, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
            lp[uvl].uv = (ii / NU, jj / NV)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
earth = mesh_obj('terre', bm); smooth(earth, 0)
em = image_mat('terre', J('earth.jpg'), rough=0.45)
eb = em.node_tree.nodes['Principled BSDF']; et = [n for n in em.node_tree.nodes if n.type == 'TEX_IMAGE'][0]
em.node_tree.links.new(et.outputs['Color'], eb.inputs['Emission Color']); eb.inputs['Emission Strength'].default_value = 0.12
earth.data.materials.append(em); earth.scale = (R, R, R); earth.parent = root
for p in earth.data.polygons: p.use_smooth = True

# atmosphère : halo bleu sur le pourtour (layer weight)
atm = C.materials.new('atmosphère'); atm.use_nodes = True; nt = atm.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.12
es = nt.nodes.new('ShaderNodeEmission'); es.inputs['Color'].default_value = (0.25, 0.5, 1.0, 1); es.inputs['Strength'].default_value = 1.2
tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(lw.outputs['Facing'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(es.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=R * 1.035)
halo = bpy.context.active_object; halo.data.materials.append(atm); halo.parent = root
for p in halo.data.polygons: p.use_smooth = True

# trajectoires champagne depuis Berlin + repères des destinations
BER = (52.5, 13.4)
DEST = [(35.7, 139.7), (-33.9, 151.2), (43.7, -79.4), (1.3, 103.8), (49.3, -123.1), (49.6, 6.1), (-37.8, 145.0)]
def arc(p, q, lift=0.22):
    a_, b_ = ll(*p), ll(*q); om = math.acos(max(-1, min(1, a_.dot(b_))))
    cu = C.curves.new('arc', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0028 / R; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); n = 64; sp.points.add(n - 1)
    for k in range(n):
        t = k / (n - 1)
        v = (math.sin((1 - t) * om) * a_ + math.sin(t * om) * b_) / math.sin(om)
        v = v.normalized() * (1.0 + lift * math.sin(math.pi * t) * min(1.0, om))
        sp.points[k].co = (*v, 1)
    o = link(C.objects.new('trajectoire', cu)); o.data.materials.append(glow); o.scale = (R, R, R); o.parent = root
for d in DEST: arc(BER, d)
for c in [BER] + DEST:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.011 if c != BER else 0.017, location=ll(*c, R * 1.005))
    s = bpy.context.active_object; s.data.materials.append(pin); s.parent = root
# orientation : axe terrestre incliné de 20° vers le visiteur, longitude 50° E face à lui
az = math.atan2(-2.2 - GY, 11.0 - GX)
tilt = bpy.data.objects.new('orientation', None); link(tilt)
tilt.location = (GX, GY, GZ); tilt.rotation_euler = (0, 0, az)
root.parent = tilt; root.rotation_euler = (0, math.radians(20), 0)
spin = bpy.data.objects.new('rotation', None); link(spin)
for o in list(root.children): o.parent = spin
spin.parent = root; spin.rotation_euler = (0, 0, math.radians(-50))
# monture : méridien champagne (dans le plan de l'axe), pied, socle laqué
bpy.ops.mesh.primitive_torus_add(major_radius=R + 0.075, minor_radius=0.009, major_segments=128, minor_segments=12)
mer = bpy.context.active_object; mer.data.materials.append(champ)
mer.location = (0, 0, 0); mer.parent = root; mer.rotation_euler = (0, math.radians(90), 0)
cylinder('colonne', 0.03, GZ - R - 0.075 - 0.05, (GX, GY, 0.05 + (GZ - R - 0.075 - 0.05) / 2), champ)
cylinder('base', 0.34, 0.05, (GX, GY, 0.025), stone, segs=96)
cylinder('bague base', 0.345, 0.008, (GX, GY, 0.05), champ, segs=96)
bpy.ops.mesh.primitive_torus_add(major_radius=0.5, minor_radius=0.005, location=(GX, GY, 0.004)); bpy.context.active_object.data.materials.append(emission('anneau', (1.0, 0.84, 0.64), 1.5))

# ---------------------------------------------------------------- petit avion en vol au-dessus du globe
def aircraft(cx, cy, cz, s=0.25, yaw=0, pitch=8, roll=-12):
    parts = []
    def add(o): parts.append(o); return o
    prof = [(-1.0, 0.0), (-0.96, 0.05), (-0.85, 0.095), (-0.6, 0.11), (0.6, 0.11), (0.8, 0.09), (0.95, 0.05), (1.02, 0.015)]
    bm = bmesh.new(); seg = 32; rings = []
    for x, r in prof:
        rings.append([bm.verts.new((x, math.cos(i / seg * 6.2832) * r, math.sin(i / seg * 6.2832) * r + (0.03 if x > 0.75 else 0) * (x - 0.75) * 4)) for i in range(seg)])
    for j in range(len(rings) - 1):
        for i in range(seg):
            bm.faces.new((rings[j][i], rings[j][(i + 1) % seg], rings[j + 1][(i + 1) % seg], rings[j + 1][i]))
    f = add(mesh_obj('fuselage', bm)); f.data.materials.append(white_paint); smooth(f, 2)
    add(box('filet', (1.5, 0.225, 0.012), (-0.05, 0, 0.0), champ))
    for sy in (-1, 1):
        bm = bmesh.new()
        v = [bm.verts.new(p) for p in [(0.15, sy * 0.1, -0.03), (-0.2, sy * 0.1, -0.03), (-0.45, sy * 0.95, 0.03), (-0.33, sy * 0.95, 0.03)]]
        bm.faces.new(v if sy > 0 else list(reversed(v)))
        w = add(mesh_obj('aile', bm)); w.data.materials.append(principled('aile', (0.75, 0.76, 0.8), 0.3, 0.6)[0])
        w.modifiers.new('ep', 'SOLIDIFY').thickness = 0.025
        e = add(cylinder('réacteur', 0.045, 0.22, (0.0, sy * 0.4, -0.09), white_paint)); e.rotation_euler = (0, math.radians(90), 0)
        hs = add(box('stabilisateur', (0.16, 0.3, 0.012), (0.86, sy * 0.17, 0.06), white_paint)); hs.rotation_euler = (0, 0, sy * math.radians(-25))
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in [(0.62, 0, 0.08), (0.98, 0, 0.08), (1.08, 0, 0.42), (0.92, 0, 0.42)]]
    bm.faces.new(v)
    fin = add(mesh_obj('dérive', bm)); fin.data.materials.append(champ)
    m = fin.modifiers.new('ep', 'SOLIDIFY'); m.thickness = 0.018; m.offset = 0
    r_ = bpy.data.objects.new('avion', None); link(r_)
    for o in parts: o.parent = r_
    r_.scale = (s, s, s); r_.location = (cx, cy, cz)
    r_.rotation_euler = (math.radians(roll), math.radians(-pitch), math.radians(yaw))
aircraft(GX - 0.5, GY - 0.25, GZ + 0.62, s=0.16, yaw=25)

# ---------------------------------------------------------------- la table de présentation : laptop, tablette, téléphone (vraies captures)
alu, _ = principled('aluminium sidéral', (0.16, 0.17, 0.19), 0.3, 1.0)
glass_black, _ = principled('verre noir', (0.004, 0.004, 0.005), 0.05)
TBX, TBY, K = 14.35, 0.8, 1.3          # K : appareils à l'échelle « vitrine »
yaw = math.atan2(-2.2 - TBY, 11.0 - TBX) + math.pi / 2
tab = bpy.data.objects.new('table', None); link(tab); tab.location = (TBX, TBY, 0); tab.rotation_euler = (0, 0, yaw)
def P(o): o.parent = tab; return o
P(box('plateau', (1.5, 0.72, 0.05), (0, 0, 0.875), stone, bevel=0.01))
P(box('chant champagne', (1.505, 0.725, 0.012), (0, 0, 0.85), champ, bevel=0.004))
for x in (-0.6, 0.6): P(box('pied', (0.06, 0.6, 0.85), (x, 0, 0.425), stone, bevel=0.01))
TOP = 0.9
def device(name, img, x, w, h, z0, tilt, depth=0.007, frame_m=0.008, mat=alu):
    hinge = P(bpy.data.objects.new(name, None)); link(hinge)
    hinge.location = (x, 0.05, z0); hinge.rotation_euler = (math.radians(-tilt), 0, 0)
    for o in (box(name + ' coque', (w + 2 * frame_m, depth, h + 2 * frame_m), (0, 0, h / 2 + frame_m), mat, bevel=0.004),
              box(name + ' verre', (w + 2 * frame_m - 0.002, 0.001, h + 2 * frame_m - 0.002), (0, -depth / 2 - 0.0005, h / 2 + frame_m), glass_black),
              plane(name + ' écran', w, h, (0, -depth / 2 - 0.0012, h / 2 + frame_m), (math.radians(90), 0, 0), image_mat(name, J(img), emissive=1.3, rough=0.08))):
        o.parent = hinge
    return hinge
# laptop : base + écran incliné
lw_, lh_ = 0.33 * K, 0.33 * K * 9 / 16
P(box('laptop base', (lw_ + 0.02, 0.24 * K, 0.012), (-0.42, -0.06, TOP + 0.006), alu, bevel=0.004))
device('laptop', 'ui_flight.jpg', -0.42, lw_, lh_, TOP + 0.012, 14, depth=0.006, frame_m=0.01)
# tablette sur son support
tw_, th_ = 0.24 * K, 0.24 * K / 1.439
P(box('support tablette', (0.12, 0.12, 0.012), (0.18, 0.06, TOP + 0.006), champ, bevel=0.003))
device('tablette', 'ui_offers.jpg', 0.18, tw_, th_, TOP + 0.03, 18)
# téléphone sur son support
pw_, ph_ = 0.068 * K, 0.068 * K * 932 / 430
P(box('support téléphone', (0.07, 0.07, 0.01), (0.56, 0.05, TOP + 0.005), champ, bevel=0.003))
device('téléphone', 'ui_phone.jpg', 0.56, pw_, ph_, TOP + 0.02, 12, depth=0.008, frame_m=0.004)

# ---------------------------------------------------------------- trois totems lumineux : les fonctionnalités, façon keynote
CAM = Vector((11.0, -2.2)); FW = (Vector((16.2, 6.0)) - CAM).normalized(); RT = Vector((FW.y, -FW.x))
for k, (ang, dist) in enumerate(((19.0, 8.6), (24.3, 8.6), (29.6, 8.6))):
    t = math.tan(math.radians(ang)); pos = CAM + FW * dist + RT * dist * t
    face = math.atan2(CAM.y - pos.y, CAM.x - pos.x)
    tot = bpy.data.objects.new('totem', None); link(tot); tot.location = (pos.x, pos.y, 0); tot.rotation_euler = (0, 0, face + math.pi / 2)
    for o in (box('totem cadre', (0.78, 0.06, 1.92), (0, 0.0, 1.03), champ, bevel=0.006),
              box('totem dos', (0.76, 0.064, 1.9), (0, 0.0, 1.03), bezel, bevel=0.004),
              plane('totem écran', 0.74, 1.76, (0, -0.034, 1.03), (math.radians(90), 0, 0),
                    image_mat('totem %d' % k, J('totem0%d.jpg' % (k + 1)), emissive=1.1, rough=0.1)),
              box('totem socle', (0.84, 0.3, 0.06), (0, 0, 0.03), stone, bevel=0.005)):
        o.parent = tot

# ---------------------------------------------------------------- plantes en pot (angles de la salle)
import random
rnd = random.Random(5)
leafm, _ = principled('feuillage', (0.025, 0.12, 0.05), 0.5, **{'Subsurface Weight': 0.15})
def plant(px, py, h=1.7):
    cylinder('pot', 0.26, 0.55, (px, py, 0.275), stone, r2=0.21)
    cylinder('bord pot', 0.262, 0.02, (px, py, 0.55), champ)
    for k in range(16):
        ang = k * 2.4 + rnd.random() * 0.3; L_ = 0.8 + rnd.random() * 0.5
        bm = bmesh.new(); nu = 20; rows = []
        for j in range(3):
            row = []
            for i in range(nu + 1):
                u = i / nu; w = math.sin(u * math.pi) * 0.16 * (j - 1)
                row.append(bm.verts.new((u * L_ * 0.6, w, u * L_ * 1.0 - 0.7 * u * u * L_ + abs(w) * 0.3)))
            rows.append(row)
        for j in range(2):
            for i in range(nu):
                bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
        lf = mesh_obj('feuille', bm); lf.data.materials.append(leafm)
        for p_ in lf.data.polygons: p_.use_smooth = True
        lf.location = (px, py, 0.55); lf.rotation_euler = (rnd.uniform(-0.25, 0.25), -0.15 - rnd.random() * 0.3, ang)
plant(16.0, 4.9)
plant(20.4, 5.3)
plant(9.3, 5.3)

# ---------------------------------------------------------------- lumières (heure bleue)
CHAMP = (1.0, 0.84, 0.66); BLUE = (0.55, 0.68, 1.0)
spot('globe', (GX - 1.2, GY - 1.6, RH - 0.05), (GX, GY, GZ), 520, CHAMP, angle=24, soft=0.1)
spot('nom', (TX, RY1 - 2.0, RH - 0.05), (TX, RY1, 2.4), 200, CHAMP, angle=45, soft=0.1)
spot('table', (TBX - 0.3, TBY - 0.9, RH - 0.05), (TBX, TBY, 0.95), 300, (1.0, 0.95, 0.9), angle=34, soft=0.15)
area('lumière douce', (11.0, -2.5, 3.6), (15, 2, 1), 3, 380, BLUE)
for x in (10.5, 15.5, 19.5):
    spot('lavage mur', (x, RY1 - 0.6, RH - 0.05), (x, RY1, 0.5), 260, BLUE if x < 15 else CHAMP, angle=55, soft=0.2)
area('remplissage chaud', (16.5, -1.0, 3.8), (16, 3, 1), 2.5, 90, CHAMP)
world_hdri(J('studio.exr'), 0.05)


spot('totems', (18.0, -0.5, RH - 0.05), (19.0, 1.0, 1.2), 300, CHAMP, angle=45, soft=0.2)
haze(0.005)

camera((11.0, -2.2, 1.55), (16.2, 6.0, 1.45), lens=28, fstop=2.8, focus=(GX, GY, GZ))
render(a)
