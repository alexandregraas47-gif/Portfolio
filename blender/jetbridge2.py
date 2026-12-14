"""
Embarquement · on traverse LA passerelle fournie par Alex (jetway.glb) jusqu'à l'A350 garé contre la cabine,
porte avant gauche ouverte. La double porte du bout de la passerelle est retirée, la carlingue est découpée
à l'emplacement de la porte L1 et le battant est rabattu vers l'avant, comme en vrai.

Usage :  python blender/jetbridge2.py -- --in <assets> --out <dossier ou image> [--w --h --samples --seq]
Variables : AG_VIEWS=1 (aperçus fixes), AG_DOORX (centre de la porte), AG_PLANE="dx,dy,dz" (ajustements).
"""
import math, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa

a = args()
sc = reset()
J = lambda f: os.path.join(a.inp, f)
MOD = os.environ.get('AG_ASSETS', J('models'))
E = lambda k, d: float(os.environ.get(k, d))


def imp(path):
    before = set(bpy.data.objects)
    if path.endswith('.glb'): bpy.ops.import_scene.gltf(filepath=path)
    else: bpy.ops.import_scene.fbx(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type != 'MESH': continue
        for m in o.data.materials:
            if not m or not m.use_nodes: continue
            nt = m.node_tree
            for n in list(nt.nodes):
                if n.type == 'TEX_IMAGE':
                    im = n.image
                    if not (im and (im.packed_file or (im.filepath and os.path.exists(bpy.path.abspath(im.filepath))))): nt.nodes.remove(n)
    return new


def bbox(objs):
    vs = [o.matrix_world @ Vector(c) for o in objs if o.type == 'MESH' for c in o.bound_box]
    return Vector([min(v[i] for v in vs) for i in range(3)]), Vector([max(v[i] for v in vs) for i in range(3)])


def delete_faces(o, test):
    bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if test(mw @ f.calc_center_median())], context='FACES')
    bm.to_mesh(o.data); bm.free()


# ---------------------------------------------------------------- la passerelle
jw = imp(os.path.join(MOD, 'jetway.glb'))
FLOOR = 5.77                      # sol de la cabine de passerelle
DX = E('AG_DOORX', -0.2)          # axe de la double porte du bout
DW2 = E('AG_DOORW', 0.75)         # demi-largeur de l'ouverture
cab = bpy.data.objects['SM_Jetway3']
# la tête de passerelle du modèle est braquée de ~12° : on la remet parallèle au fuselage (pivot sur la rotonde de jonction)
ROT = math.radians(E('AG_CABROT', -11.6)); PIV = Vector((E('AG_PIVX', -0.28), E('AG_PIVY', -19.2), 0))
Rm = Matrix.Translation(PIV) @ Matrix.Rotation(ROT, 4, 'Z') @ Matrix.Translation(-PIV)
for nm in ('SM_Jetway3', 'SM_JetwayGlass', 'SM_Jetway4'):
    o = bpy.data.objects[nm]; o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
    o.data.transform(Rm)
door0 = Rm @ Vector((-0.2, -22.0, 0)); DX = door0.x
import collections
hy = collections.Counter(round(p.center.y, 2) for p in cab.data.polygons if abs(p.normal.y) > 0.9 and FLOOR < p.center.z < 7.9 and abs(p.center.x - DX) < 1.0 and p.center.y < -20.8)
WY = hy.most_common(1)[0][0] if hy else door0.y
print('CAB', round(DX, 2), 'wall y', WY, hy.most_common(4))
for o in (cab, bpy.data.objects['SM_JetwayGlass']):
    delete_faces(o, lambda c: WY - 0.3 < c.y < WY + 0.3 and DX - DW2 < c.x < DX + DW2 and FLOOR - 0.05 < c.z < 7.95)
CAB_FRONT = min((p.center.y for p in cab.data.polygons), default=-23.0)
print('CAB_FRONT', round(CAB_FRONT, 2))

# moquette bleu nuit sur le sol (faces tournées vers le haut, sous 6 m)
carpet, cb = principled('moquette', (0.03, 0.05, 0.13), 0.9)
noise_bump(carpet, cb, scale=300, strength=0.2, detail=2)
for o in jw:
    if o.type != 'MESH' or o.name == 'SM_JetwayGlass': continue
    o.data.materials.append(carpet); k = len(o.data.materials) - 1; mw = o.matrix_world
    for p in o.data.polygons:
        c = mw @ p.center; n = (mw.to_3x3() @ p.normal)
        if n.z > 0.9 and 4.9 < c.z < 5.95 and c.y < -0.8: p.material_index = k
# parois intérieures : un gris chaud plus propre que le gris d'origine
m = bpy.data.materials.get('M_Jetway')
if m and m.use_nodes:
    p = m.node_tree.nodes.get('Principled BSDF')
    if p and not p.inputs['Base Color'].is_linked: p.inputs['Base Color'].default_value = (0.74, 0.74, 0.72, 1)
    if p: p.inputs['Metallic'].default_value = 0.0; p.inputs['Roughness'].default_value = 0.6   # panneaux laqués mats, pas de taches miroir
# vitrage de la cabine : verre clair légèrement teinté, qui laisse voir le tarmac et le ciel (et ne fait pas d'ombre)
gl = C.materials.new('vitre'); gl.use_nodes = True; gp = gl.node_tree.nodes['Principled BSDF']
gp.inputs['Base Color'].default_value = (0.86, 0.93, 0.95, 1); gp.inputs['Transmission Weight'].default_value = 1.0
gp.inputs['Roughness'].default_value = 0.0; gp.inputs['IOR'].default_value = 1.45
go = bpy.data.objects['SM_JetwayGlass']; go.data.materials.clear(); go.data.materials.append(gl); go.visible_shadow = False

# ---------------------------------------------------------------- l'avion : le 777 « universel » d'Alex, cabine comprise
# (boeing 777 FREE INTERIOR, Henry Chi, CC-BY-4.0) ; modèle en pouces, nez vers -y, flanc gauche vers +x
PLANE = os.environ.get('AG_PLANE', os.path.join(MOD, 'b777.glb'))
ac = imp(PLANE)
piv = bpy.data.objects.new('777', None); link(piv)
for o in ac:
    if o.parent is None: o.parent = piv
S7 = 0.0254
DOOR_Y = E('AG_DOORY', 15.3)      # centre de la porte L1 (repère du modèle, m)
SIDE_X = 4.62                     # flanc gauche du fuselage (repère du modèle, m)
FLOOR7 = 5.58                     # plancher cabine (repère du modèle, m)
piv.scale = (S7,) * 3; piv.rotation_euler = (0, 0, math.radians(90))   # nez vers +x, flanc gauche vers la passerelle (+y)
YC = CAB_FRONT - 0.05             # flanc de l'avion contre la cabine de passerelle
piv.location = (DX + DOOR_Y, YC - SIDE_X, FLOOR - FLOOR7)
LIFT = FLOOR - FLOOR7
bpy.context.view_layer.update()
FC = YC - (SIDE_X - 1.55)         # axe du fuselage
import livery
LIV = int(os.environ.get('AG_LIVERY', 0))
livery.apply(piv, ac, LIV, {'name': J('archivo-black.ttf'), 'fin': J('Inter-SemiBold.otf')})
print('PLANE', [round(v, 2) for v in bbox(ac)[0]], [round(v, 2) for v in bbox(ac)[1]])

# ouverture de la porte : on tranche la carlingue et l'habillage le long des 4 bords de la porte, puis on retire ce qui est dedans
DWID, DHT = 1.07, 1.88
X0, X1, Z0, Z1, YD = DX - DWID / 2, DX + DWID / 2, FLOOR + 0.01, FLOOR + DHT + 0.03, YC - 1.15
for o in ac:
    if o.type != 'MESH': continue
    b0, b1 = bbox([o])
    if not (b0.x < X1 and b1.x > X0 and b1.y > YD and b0.y < YC + 0.2 and b0.z < Z1 and b1.z > Z0): continue
    mw = o.matrix_world; inv = mw.inverted(); n3 = inv.to_3x3()
    bm = bmesh.new(); bm.from_mesh(o.data)
    for co, no in (((X0, 0, 0), (1, 0, 0)), ((X1, 0, 0), (1, 0, 0)), ((0, 0, Z0), (0, 0, 1)), ((0, 0, Z1), (0, 0, 1))):
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=inv @ Vector(co), plane_no=(n3 @ Vector(no)).normalized())
    kill = []
    for f in bm.faces:
        c = mw @ f.calc_center_median()
        if X0 < c.x < X1 and Z0 < c.z < Z1 and YD < c.y < YC + 0.2: kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data); bm.free()
    print('CUT', o.name, len(kill))
# embrasure : la tranche de la carlingue habillée (montants, linteau), comme une vraie porte d'avion
jamb, _ = principled('embrasure', (0.82, 0.8, 0.76), 0.45)
DEP = YC - YD
for sx in (-1, 1): box('embrasure', (0.06, DEP, DHT + 0.05), (DX + sx * (DWID / 2 + 0.03), (YC + YD) / 2, FLOOR + DHT / 2 + 0.02), jamb)
box('embrasure haut', (DWID + 0.12, DEP, 0.06), (DX, (YC + YD) / 2, Z1 + 0.03), jamb)
pearl, _ = principled('porte avion', (0.92, 0.92, 0.9), 0.3, **{'Coat Weight': 0.6})
trim, _ = principled('joint porte', (0.7, 0.71, 0.72), 0.35, 0.6)
box('battant', (DWID, 0.14, DHT), (DX + DWID + 0.35, YC + 0.32, FLOOR + DHT / 2 + 0.03), pearl, bevel=0.18)
box('seuil', (DWID + 0.1, DEP + 0.3, 0.03), (DX, (YC + YD) / 2 + 0.15, FLOOR - 0.005), trim)

# lumière de cabine : chaude, le long des allées
def warm(loc, w):
    l = C.lights.new('cabine', 'POINT'); l.energy = w; l.color = (1.0, 0.88, 0.72); l.shadow_soft_size = 0.5
    link(C.objects.new('cabine', l)).location = loc
for dx in range(-14, 6, 3):
    for dy in (-1.3, 1.3): warm((DX + dx, FC + dy, FLOOR + 1.65), 18)
warm((DX, YC - 1.2, FLOOR + 1.7), 25)
# éclairage d'ambiance d'un vrai long-courrier : bandeaux LED blanc chaud au plafond et au-dessus des hublots
def strip(name, x0, x1, y, z, w, col, k):
    m = emission(name, col, k); box(name, (x1 - x0, w, 0.02), ((x0 + x1) / 2, y, z), m)
CEIL = E('AG_CEIL', 7.55)
for sy in (-1, 1):
    strip('bandeau plafond', DX - 26, DX + 6, FC + sy * 1.15, CEIL - 0.03, 0.06, (1.0, 0.86, 0.68), 5)
    strip('lèche-mur', DX - 26, DX + 6, FC + sy * 2.38, CEIL + 0.05, 0.05, (1.0, 0.9, 0.78), 3)
for sy in (-1, 1):   # lumière douce rasante le long du plafond (aires étroites tournées vers le bas)
    l = C.lights.new('cove', 'AREA'); l.shape = 'RECTANGLE'; l.size = 30; l.size_y = 0.15; l.energy = E('AG_COVE', 160); l.color = (1.0, 0.87, 0.72)
    link(C.objects.new('cove', l)).location = (DX - 10, FC + sy * 1.15, CEIL - 0.06)
# encadrement de l'ouverture (joint sombre) : la découpe se lit comme une porte ouverte
seal, _ = principled('joint caoutchouc', (0.08, 0.08, 0.09), 0.6)
for sx in (-1, 1): box('montant', (0.07, 0.45, DHT - 0.1), (DX + sx * (DWID / 2 + 0.02), YC - 0.2, FLOOR + DHT / 2 + 0.03), seal, bevel=0.02)
box('linteau', (DWID + 0.1, 0.45, 0.07), (DX, YC - 0.2, FLOOR + DHT + 0.02), seal, bevel=0.02)
# vestibule : habillage beige de la paroi d'en face, avec la porte R1 fermée
beige, _ = principled('habillage cabine', (0.78, 0.74, 0.66), 0.55)
doorin, _ = principled('porte R1', (0.86, 0.84, 0.8), 0.4)
FY = FC - 2.55
box('habillage R1', (2.6, 0.06, 2.3), (DX, FY, FLOOR + 1.15), beige)
box('porte R1', (DWID, 0.05, DHT), (DX, FY + 0.05, FLOOR + DHT / 2 + 0.03), doorin, bevel=0.12)
box('poignée R1', (0.35, 0.06, 0.05), (DX, FY + 0.1, FLOOR + 1.05), principled('alu', (0.6, 0.6, 0.62), 0.3, 1.0)[0], bevel=0.02)
box('hublot R1', (0.22, 0.04, 0.3), (DX, FY + 0.09, FLOOR + 1.55), principled('verre fumé', (0.1, 0.12, 0.14), 0.05)[0], bevel=0.08)

# ---------------------------------------------------------------- lumière et décor
# ciel physique (diffusion multiple) : bleu profond au zénith, horizon laiteux, soleil d'après-midi
SUN_EL, SUN_AZ = math.radians(E('AG_SUNEL', 32)), math.radians(E('AG_SUNAZ', 150))
w = C.worlds.new('ciel'); sc.world = w; w.use_nodes = True; wn = w.node_tree.nodes; bg = wn['Background']
sky = wn.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False
sky.sun_elevation = SUN_EL; sky.sun_rotation = SUN_AZ; sky.altitude = 50; sky.air_density = 1.0; sky.aerosol_density = 0.6; sky.ozone_density = 1.0
# les nuages de l'HDRI se superposent au ciel physique, seulement pour ce que voit la caméra
env = wn.new('ShaderNodeTexEnvironment'); env.image = C.images.load(J('sky.exr'))
lp = wn.new('ShaderNodeLightPath'); mx = wn.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'SCREEN'
mx.inputs['Factor'].default_value = 0.55
wl = w.node_tree.links; wl.new(sky.outputs['Color'], mx.inputs['A']); wl.new(env.outputs['Color'], mx.inputs['B'])
cam = wn.new('ShaderNodeMix'); cam.data_type = 'RGBA'; wl.new(lp.outputs['Is Camera Ray'], cam.inputs['Factor'])
km = wn.new('ShaderNodeMix'); km.data_type = 'RGBA'; km.blend_type = 'MULTIPLY'; km.inputs['Factor'].default_value = 1
wl.new(sky.outputs['Color'], km.inputs['A']); km.inputs['B'].default_value = (*(E('AG_SKY', 0.35),) * 3, 1)
wl.new(km.outputs['Result'], cam.inputs['A']); wl.new(env.outputs['Color'], cam.inputs['B']); wl.new(cam.outputs['Result'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = 1.0
sun = C.lights.new('soleil', 'SUN'); sun.energy = E('AG_SUNW', 4.5); sun.angle = math.radians(0.8); sun.color = (1.0, 0.9, 0.76)
so = link(C.objects.new('soleil', sun)); so.rotation_euler = (math.radians(90) - SUN_EL, 0, SUN_AZ + math.radians(90))
# tarmac : béton strié, taches, ligne de guidage jaune
tm = C.materials.new('tarmac'); tm.use_nodes = True; tn = tm.node_tree.nodes; tb = tn['Principled BSDF']
nz = tn.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.35; nz.inputs['Detail'].default_value = 8
ramp = tn.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (0.11, 0.11, 0.115, 1); ramp.color_ramp.elements[1].color = (0.2, 0.2, 0.2, 1)
tm.node_tree.links.new(nz.outputs['Fac'], ramp.inputs['Fac']); tm.node_tree.links.new(ramp.outputs['Color'], tb.inputs['Base Color'])
tb.inputs['Roughness'].default_value = 0.8
bmp = tn.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.15; tm.node_tree.links.new(nz.outputs['Fac'], bmp.inputs['Height']); tm.node_tree.links.new(bmp.outputs['Normal'], tb.inputs['Normal'])
box('tarmac', (400, 400, 0.1), (0, 0, LIFT - 0.05), tm)
yel, _ = principled('ligne jaune', (0.85, 0.6, 0.05), 0.6)
box('ligne', (160, 0.2, 0.012), (DX - 30, FC, LIFT + 0.002), yel)
box('ligne stop', (0.2, 8, 0.012), (DX + 12, FC, LIFT + 0.002), yel)
def lamp(loc, w):
    l = C.lights.new('plafonnier', 'POINT'); l.energy = w; l.color = (1.0, 0.94, 0.86); l.shadow_soft_size = 0.4
    link(C.objects.new('plafonnier', l)).location = loc
# tunnel : une rampe LED continue au plafond (bandeau lumineux + lumière surfacique), comme les passerelles récentes
TOP = E('AG_TOP', 7.62)
box('rampe LED', (0.12, 17.5, 0.02), (-0.28, -9.6, TOP), emission('rampe LED', (1.0, 0.95, 0.88), 6))
l = C.lights.new('rampe', 'AREA'); l.shape = 'RECTANGLE'; l.size = 0.5; l.size_y = 17.5; l.energy = E('AG_RAMP', 900); l.color = (1.0, 0.94, 0.86)
link(C.objects.new('rampe', l)).location = (-0.28, -9.6, TOP - 0.04)
for y in range(-17, 0, 6): lamp((-0.28, y + 0.5, 7.3), 25)
lamp((0.2, -21.0, 7.8), 160)

# ---------------------------------------------------------------- matières : textures PBR (Poly Haven, CC0) et reliefs
if not os.environ.get('AG_NOTEX'):
    import textures as TX
    TX.setup(J('tex'))
    M = bpy.data.materials.get
    TX.panels(M('Ivory'), piv); TX.panels(M('Color_001_1'), piv)                    # carlingue : tôles, rivets, vernis
    TX.pbr(M('Wood_OSB'), 'american_walnut_veneer', 1.2, rough_mul=0.6, coat=0.4)      # cloisons des suites : placage noyer verni
    for n in ('Carpet_Aqua', 'Carpet_Ltblue2', 'Carpet_Aqua5', 'Carpet_Low_Gray'):      # assises : laine bouclée bleu nuit
        TX.pbr(M(n), 'wool_boucle', 0.25, tint=(0.1, 0.12, 0.2), gray=True)
    fc = M('FrontColor')
    if fc: TX.pbr(fc, 'poly_wool_herringbone', 0.6, tint=(0.2, 0.22, 0.3), mask=TX.floor_mask(fc, FLOOR + 0.08)); TX.grain(fc)   # moquette à chevrons au sol, plafond grainé
    for n in ('CoolGray4', 'Gainsboro_1', 'Silver', 'Charcoal', 'Color_005', 'Gray3', 'CoolGray8_58', 'Black', 'White'):
        TX.grain(M(n))
    for n in ('Gray_Glass', 'Gray_Glass_1'):                                             # hublots : verre sombre brillant
        gm = M(n)
        if gm and gm.node_tree.nodes.get('Principled BSDF'):
            b_ = gm.node_tree.nodes['Principled BSDF']; b_.inputs['Base Color'].default_value = (0.02, 0.025, 0.03, 1); b_.inputs['Roughness'].default_value = 0.04
            b_.inputs['Coat Weight'].default_value = 1.0
    jw = M('M_Jetway')
    if jw: TX.pbr(jw, 'box_profile_metal_sheet', 2.0, tint=(1.6, 1.62, 1.66), rough_mul=0.8, mask=TX.outward_mask(jw, -0.28, 6.9), gray=True); TX.grain(jw)
    TX.slabs(tm)
    TX.pbr(carpet, 'poly_wool_herringbone', 0.5, tint=(0.05, 0.07, 0.15), gray=True)   # passerelle : moquette à chevrons
    if jw: TX.joints(jw, 1.22, mask=TX.N(jw).math('SUBTRACT', 1.0, TX.outward_mask(jw, -0.28, 6.9)))   # panneaux intérieurs

# ---------------------------------------------------------------- caméra : du tunnel jusqu'au seuil de l'avion
EYE = 1.62
AISLE = FC + E('AG_AISLE', 1.55)
P = [(-0.28, -1.2, 5.04 + EYE), (-0.28, -10.0, 5.37 + EYE), (-0.25, -18.2, FLOOR + EYE), (DX, WY + 0.9, FLOOR + EYE), (DX, YC - 0.4, FLOOR + EYE),
     (DX, AISLE + 0.3, FLOOR + EYE), (DX - 0.5, AISLE, FLOOR + EYE), (DX - 3.5, AISLE, FLOOR + EYE)]
T = [(-0.28, -20, 6.6), (-0.25, -24, 6.9), (DX, -26, 7.1), (DX, -27, FLOOR + 1.45), (DX - 0.9, FC - 2, FLOOR + 1.45),
     (DX - 3, AISLE - 0.4, FLOOR + 1.4), (DX - 6, AISLE - 0.05, FLOOR + 1.4), (DX - 12, AISLE, FLOOR + 1.35)]


def _seg(pts, t, ref=None):
    """Catmull-Rom le long de pts ; l'avancée (segment, u) est mesurée sur ref (le trajet de la caméra)
    pour que le regard et la position progressent ensemble"""
    R = [Vector(p) for p in (ref or pts)]; V = [Vector(p) for p in pts]
    L = [(R[i + 1] - R[i]).length for i in range(len(R) - 1)]; d = t * sum(L)
    for i, l in enumerate(L):
        if d <= l or i == len(L) - 1:
            u = min(1, d / l) if l else 0
            p0 = V[max(0, i - 1)]; p1 = V[i]; p2 = V[i + 1]; p3 = V[min(len(V) - 1, i + 2)]
            return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
        d -= l


def along(pts, t):
    return _seg(pts, t, P)


camera(P[0], T[0], lens=22, fstop=8, focus=T[0])
co = sc.camera
r = sc.render; r.engine = 'CYCLES'; r.resolution_x = a.w; r.resolution_y = a.h
cy = sc.cycles; cy.device = 'CPU'; cy.samples = a.samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02; cy.use_denoising = True
cy.max_bounces = 8; cy.transmission_bounces = 8
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
os.makedirs(a.out if a.seq else os.path.dirname(a.out) or '.', exist_ok=True)


ONLY = [v for v in os.environ.get('AG_ONLY', '').split(',') if v]


def shot(loc, tgt, path):
    if ONLY and not any(path.endswith('_' + v + '.jpg') for v in ONLY): return
    co.location = Vector(loc); co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    co.data.dof.focus_distance = max(1.0, (Vector(tgt) - Vector(loc)).length)
    r.filepath = path; bpy.ops.render.render(write_still=True)


if os.environ.get('AG_RAY'):
    dg = bpy.context.evaluated_depsgraph_get()
    for zz in (0.5, 1.0, 1.5):
        o0 = Vector((DX, FC, FLOOR + zz)); d = Vector((0, 1, 0)); k = 0
        while k < 6:
            hit, loc, nor, idx, ob, _ = sc.ray_cast(dg, o0, d)
            if not hit: break
            print('RAY', zz, ob.name, round(loc.x,2), [m.name for m in ob.data.materials][:2] if ob.type == 'MESH' else '', round(loc.y, 3)); o0 = loc + d * 0.002; k += 1
    raise SystemExit
if os.environ.get('AG_PICK'):   # quels objets sont sous les pixels « u,v;u,v » de la vue _fin ?
    dg = bpy.context.evaluated_depsgraph_get(); loc = Vector((DX - 48, YC + 22, 12)); tgt = Vector((DX - 55, FC, 11))
    if os.environ.get('AG_PICKT'): tt = float(os.environ['AG_PICKT']); loc = along(P, tt); tgt = along(T, tt)
    co.location = loc; co.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()
    fr = co.data.view_frame(scene=sc)   # 0 haut-droite, 1 bas-droite, 2 bas-gauche, 3 haut-gauche
    for uv in os.environ['AG_PICK'].split(';'):
        u, v = (float(x) for x in uv.split(','))
        pt = fr[2].lerp(fr[1], u).lerp(fr[3].lerp(fr[0], u), 1 - v)
        d = (co.matrix_world @ pt - loc).normalized()
        hit, hl, nor, idx, ob, _ = sc.ray_cast(dg, loc, d)
        print('PICK', uv, ob.name if hit else '-', ob.active_material.name if hit and ob.active_material else '', tuple(round(x, 2) for x in hl))
    raise SystemExit
if os.environ.get('AG_CAB'):   # sonde de la section de cabine : plafond, coffres à bagages, parois
    dg = bpy.context.evaluated_depsgraph_get()
    for xx in (DX - 2, DX - 6, DX - 10):
        for lab, o0, d in (('up', (xx, AISLE, FLOOR + 1.6), (0, 0, 1)), ('upC', (xx, FC, FLOOR + 1.6), (0, 0, 1)),
                           ('+y', (xx, AISLE, FLOOR + 1.9), (0, 1, 0)), ('-y', (xx, AISLE, FLOOR + 1.9), (0, -1, 0)),
                           ('+y2', (xx, AISLE, FLOOR + 2.15), (0, 1, 0)), ('-y2', (xx, AISLE, FLOOR + 2.15), (0, -1, 0))):
            hit, loc, nor, idx, ob, _ = sc.ray_cast(dg, Vector(o0), Vector(d))
            print('CAB', round(xx - DX, 1), lab, ob.name if hit else '-', tuple(round(v, 2) for v in loc) if hit else '', ob.active_material.name if hit and ob.active_material else '')
    print('FC', FC, 'AISLE', AISLE, 'FLOOR', FLOOR, 'DX', DX)
    raise SystemExit
if os.environ.get('AG_PLAN'):   # vue en plan coupée à hauteur des yeux, avec le trajet de la caméra
    for k in range(60):
        q = along(P, k / 59); box('trace', (0.08, 0.08, 0.08), (q.x, q.y, FLOOR + 1.2), emission('trace', (1, 0.1, 0.1), 20))
    co.data.type = 'ORTHO'; co.data.ortho_scale = 22; co.data.clip_start = 30 - 1.6 - FLOOR; co.data.dof.use_dof = False
    r.resolution_x, r.resolution_y = 1600, 1000
    co.location = (DX - 6, -24, 30); co.rotation_euler = (0, 0, 0); r.filepath = f'{a.out}_plan.jpg'; bpy.ops.render.render(write_still=True)
    co.data.ortho_scale = 8; co.location = (DX - 1.5, -23.5, 30); r.filepath = f'{a.out}_plancab.jpg'; bpy.ops.render.render(write_still=True)
    co.data.clip_start = 30 - 0.9 - FLOOR; r.filepath = f'{a.out}_plancab_low.jpg'; bpy.ops.render.render(write_still=True)
    co.data.type = 'PERSP'; co.data.lens = 14; co.data.clip_start = 0.05; co.location = (DX, -19.0, FLOOR + 1.62)
    co.rotation_euler = (Vector((DX, -24, FLOOR + 1.2)) - co.location).to_track_quat('-Z', 'Y').to_euler(); r.resolution_x, r.resolution_y = 1280, 720
    r.filepath = f'{a.out}_cabwide.jpg'; bpy.ops.render.render(write_still=True)
elif os.environ.get('AG_VIEWS'):
    for k, t in enumerate((0.0, 0.45, 0.68, 0.76, 0.82, 0.86, 0.9, 0.95, 1.0)):
        shot(along(P, t), along(T, t), f'{a.out}_t{k}.jpg')
    co.data.dof.use_dof = False
    shot((DX - 0.3, FC - 1.0, FLOOR + 1.6), (DX, YC + 2, FLOOR + 1.1), f'{a.out}_back.jpg')
    shot((DX + 0.2, YC - 0.3, FLOOR + 1.6), (DX - 0.3, FY, FLOOR + 1.2), f'{a.out}_across.jpg')
    shot((DX - 14, YC + 34, 9), (DX - 14, FC, 7.5), f'{a.out}_liv.jpg')
    shot((DX - 48, YC + 22, 12), (DX - 55, FC, 11), f'{a.out}_fin.jpg')
    shot((DX + 14, -8, 12), (DX, -24, 6), f'{a.out}_ext.jpg')
    shot((DX + 3, YC + 9, 5), (DX, YC, 6.5), f'{a.out}_side.jpg')
elif a.seq:
    n = a.seq; sc.render.use_persistent_data = True
    lo, hi = (int(v) for v in a.frames.split('-')) if a.frames else (1, n)
    for i in range(lo, hi + 1):
        if os.environ.get('AG_SKIP') and (i - 1) % int(os.environ['AG_SKIP']) == 0: continue
        t = (i - 1) / (n - 1); t = t * t * (3 - 2 * t)
        # AG_OUTSIDE : seules les images où l'extérieur (donc la livrée) peut se voir ; la cabine est commune à toutes
        if os.environ.get('AG_OUTSIDE') and along(P, t).y < YC - 0.5: continue
        shot(along(P, t), along(T, t), os.path.join(a.out, '%03d.jpg' % i)); print('IMAGE', i, '/', n, flush=True)
