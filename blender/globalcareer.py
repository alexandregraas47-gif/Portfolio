"""
Étage · GlobalCareer — projet personnel : la recherche d'emploi international transformée en voyage.

Un salon d'aviation premium à l'heure bleue (bleu nuit, noir, champagne) :
- au centre, le globe lumineux sur son socle, avec les trajectoires champagne entre Berlin et les destinations
  et un petit avion en vol (le globe et le vol sont le cœur de l'interface) ;
- au mur du fond, le grand écran : la vraie interface (vol Berlin → Japon) et le tableau des départs à palettes
  (veille 09:00 / 17:00) ;
- à droite, deux sièges premium dont les écrans de dossier affichent l'accueil de GlobalCareer, façon IFE.

Usage :  python blender/globalcareer.py -- --in <assets> --out <image.png> [--w --h --samples --seq]
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa

a = args()
sc = reset()
J = lambda f: os.path.join(a.inp, f)

# ---------------------------------------------------------------- matières
wall, wb = principled('enduit bleu nuit', (0.008, 0.012, 0.03), 0.75)
noise_bump(wall, wb, scale=9, strength=0.06, color_mix=((0.006, 0.009, 0.024), (0.012, 0.018, 0.042)))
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
# lames verticales champagne de part et d'autre de l'écran
for x in (9.25, 13.95):
    box('lame', (0.03, 0.02, 3.2), (x, RY1 - 0.01, 2.0), strip)

# ---------------------------------------------------------------- mur du fond : la vraie interface + tableau des départs
def screen(img, x, z, w, glow_k=1.2):
    im = C.images.load(J(img)); h = w * im.size[1] / im.size[0]
    box('cadre', (w + 0.05, 0.05, h + 0.05), (x, RY1 - 0.03, z), bezel, bevel=0.008)
    plane('écran ' + img, w, h, (x, RY1 - 0.06, z), (math.radians(90), 0, 0), image_mat(img, J(img), emissive=glow_k, rough=0.1))
    return h
SX = 11.6
h = screen('ui_flight.jpg', SX, 2.05, 4.1, 1.25)
text('GlobalCareer.', J('Inter-SemiBold.otf'), 0.34, (SX, RY1 - 0.05, 2.05 + h / 2 + 0.3), white_txt, extrude=0.004, align='CENTER')
text('FROM CAREER SEARCH TO CAREER JOURNEY', J('Inter-Medium.otf'), 0.085, (SX, RY1 - 0.05, 2.05 + h / 2 + 0.14), champ_txt,
     extrude=0.002, spacing=1.25, align='CENTER')
screen('board.png', 18.0, 2.7, 2.9, 1.9)
box('auvent tableau', (3.05, 0.25, 0.05), (18.0, RY1 - 0.13, 2.7 + 0.8), champ, bevel=0.008)

# ---------------------------------------------------------------- le globe
GX, GY, GZ, R = 13.4, 2.1, 1.55, 0.58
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
cylinder('pied', 0.018, GZ - R - 0.075 - 0.84, (GX, GY, 0.84 + (GZ - R - 0.075 - 0.84) / 2), champ)
cylinder('socle', 0.42, 0.8, (GX, GY, 0.4), stone, segs=96)
cylinder('bague', 0.425, 0.025, (GX, GY, 0.81), champ, segs=96)
bpy.ops.mesh.primitive_torus_add(major_radius=0.62, minor_radius=0.006, location=(GX, GY, 0.006)); bpy.context.active_object.data.materials.append(emission('anneau', (1.0, 0.84, 0.64), 2.0))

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
aircraft(GX + 0.25, GY - 0.35, GZ + 0.72, s=0.17, yaw=160)

# ---------------------------------------------------------------- deux sièges premium, écrans de dossier façon IFE (accueil GlobalCareer)
def seat(x, y):
    """Siège tourné vers le mur du fond (+Y) : on voit son dos et l'écran encastré."""
    parts = [box('coque', (0.78, 0.95, 0.45), (0, 0.05, 0.225), shell, bevel=0.05, segments=4),
             box('assise', (0.6, 0.62, 0.14), (0, 0.12, 0.52), leather, bevel=0.05, segments=5),
             box('dossier', (0.62, 0.2, 0.9), (0, -0.22, 0.98), leather, bevel=0.07, segments=5),
             box('dos coque', (0.74, 0.12, 1.08), (0, -0.33, 0.98), shell, bevel=0.05, segments=4),
             box('appui-tête', (0.36, 0.14, 0.2), (0, -0.2, 1.5), leather, bevel=0.06, segments=5)]
    for sx in (-1, 1):
        parts.append(box('accoudoir', (0.1, 0.7, 0.12), (sx * 0.36, 0.08, 0.66), shell, bevel=0.03))
        parts.append(box('filet accoudoir', (0.012, 0.7, 0.012), (sx * 0.41, 0.08, 0.72), champ))
    parts.append(box('cadre écran', (0.5, 0.012, 0.31), (0, -0.396, 1.12), bezel, bevel=0.004))
    parts.append(plane('IFE', 0.47, 0.264, (0, -0.403, 1.12), (math.radians(90), 0, 0),
                       image_mat('IFE', J('ui_home.jpg'), emissive=1.6, rough=0.1)))
    r_ = bpy.data.objects.new('siège', None); link(r_)
    for o in parts: o.parent = r_
    r_.location = (x, y, 0); r_.rotation_euler = (0, 0, math.radians(-43))
seat(16.5, 4.0)
seat(17.65, 4.35)

# ---------------------------------------------------------------- lumières (heure bleue)
CHAMP = (1.0, 0.84, 0.66); BLUE = (0.55, 0.68, 1.0)
spot('globe', (GX - 1.2, GY - 1.6, RH - 0.05), (GX, GY, GZ), 520, CHAMP, angle=24, soft=0.1)
spot('écran', (SX, RY1 - 2.2, RH - 0.05), (SX, RY1, 2.0), 160, BLUE, angle=50, soft=0.1)
spot('sièges', (16.4, 2.2, RH - 0.05), (17.0, 4.2, 0.9), 380, CHAMP, angle=40, soft=0.1)
area('lumière douce', (11.0, -2.5, 3.6), (15, 2, 1), 3, 260, BLUE)
for x in (10.5, 15.5, 19.5):
    spot('lavage mur', (x, RY1 - 0.6, RH - 0.05), (x, RY1, 0.5), 260, BLUE if x < 15 else CHAMP, angle=55, soft=0.2)
area('remplissage chaud', (16.5, -1.0, 3.8), (16, 3, 1), 2.5, 90, CHAMP)
world_hdri(J('studio.exr'), 0.05)
haze(0.005)

camera((11.0, -2.2, 1.55), (14.3, 6.0, 1.65), lens=28, fstop=2.8, focus=(GX, GY, GZ))
render(a)
