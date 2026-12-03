"""
Salle 01 · DUO by UNSEEN — rendu photo-réaliste (Blender / Cycles).

Univers repris du Canva du projet : fond charbon, voilage de soie blanche en contre-jour,
mur rouge sang-de-bœuf (Les Amants, Magritte), typographie or, flacons en verre dépoli
rose poudré (arrondi) et bleu ardoise (à facettes) qui s'emboîtent, bouchons de soie nouée,
socle de pierre brute.

Usage :  python blender/duo.py --in <dossier assets> --out <image.png> [--w 1600 --h 900 --samples 128]
"""
import argparse, math, os, sys
import bpy, bmesh
from mathutils import Vector, noise

ap = argparse.ArgumentParser()
ap.add_argument('--in', dest='inp', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--w', type=int, default=1600)
ap.add_argument('--h', type=int, default=900)
ap.add_argument('--samples', type=int, default=128)
ap.add_argument('--novolume', action='store_true')
a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
C = bpy.data

# ---------------------------------------------------------------- utilitaires
def link(o):
    sc.collection.objects.link(o); return o

def mesh_obj(name, bm):
    me = C.meshes.new(name); bm.to_mesh(me); bm.free()
    return link(C.objects.new(name, me))

def box(name, size, loc, mat, bevel=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    o = mesh_obj(name, bm); o.location = loc; o.data.materials.append(mat)
    if bevel:
        m = o.modifiers.new('bevel', 'BEVEL'); m.width = bevel; m.segments = 3
    return o

def smooth(o, levels=2):
    for p in o.data.polygons: p.use_smooth = True
    m = o.modifiers.new('sub', 'SUBSURF'); m.levels = levels; m.render_levels = levels
    return o

def principled(name, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, **kw):
    m = C.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    for k, v in kw.items():
        inp = b.inputs[k]
        inp.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 else v
    return m, b

def noise_bump(mat, bsdf, scale=8.0, strength=0.15, detail=8.0, color_mix=None, rough_range=None):
    """Relief et variations procédurales (enduit, pierre, béton)."""
    nt = mat.node_tree; n = nt.nodes; L = nt.links
    tc = n.new('ShaderNodeTexCoord'); tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = scale; tex.inputs['Detail'].default_value = detail
    tex.inputs['Roughness'].default_value = 0.6
    L.new(tc.outputs['Object'], tex.inputs['Vector'])
    bump = n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = strength
    L.new(tex.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    if color_mix:
        ramp = n.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color = (*color_mix[0], 1); ramp.color_ramp.elements[1].color = (*color_mix[1], 1)
        L.new(tex.outputs['Fac'], ramp.inputs['Fac']); L.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    if rough_range:
        mr = n.new('ShaderNodeMapRange')
        mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = rough_range
        L.new(tex.outputs['Fac'], mr.inputs['Value']); L.new(mr.outputs['Result'], bsdf.inputs['Roughness'])

# ---------------------------------------------------------------- matières
plaster, pb = principled('enduit charbon', (0.035, 0.034, 0.036), 0.85)
noise_bump(plaster, pb, scale=14, strength=0.06, color_mix=((0.028, 0.027, 0.03), (0.05, 0.048, 0.05)))

oxblood, ob = principled('enduit rouge', (0.22, 0.035, 0.03), 0.9)
noise_bump(oxblood, ob, scale=6, strength=0.35, detail=12, color_mix=((0.13, 0.02, 0.018), (0.30, 0.055, 0.045)))

floor, fb = principled('béton ciré sombre', (0.05, 0.048, 0.05), 0.25, **{'Coat Weight': 0.4, 'Coat Roughness': 0.15})
noise_bump(floor, fb, scale=3, strength=0.03, color_mix=((0.035, 0.034, 0.037), (0.075, 0.072, 0.076)), rough_range=(0.18, 0.45))

ceiling, cb = principled('plafond', (0.03, 0.03, 0.032), 0.9)

stone, sb = principled('pierre brute', (0.2, 0.19, 0.17), 0.85)
noise_bump(stone, sb, scale=9, strength=0.8, detail=15, color_mix=((0.10, 0.095, 0.085), (0.30, 0.28, 0.25)))

gold, _ = principled('or', (0.95, 0.72, 0.42), 0.22, 1.0)
black_frame, _ = principled('cadre noir', (0.01, 0.01, 0.012), 0.35, 0.6)

def frosted(name, color, rough=0.22):
    m, b = principled(name, color, rough, **{'Transmission Weight': 1.0, 'IOR': 1.5})
    b.inputs['Coat Weight'].default_value = 0.6; b.inputs['Coat Roughness'].default_value = 0.08
    return m
rose_glass = frosted('verre rose poudré', (0.95, 0.60, 0.62), 0.3)
blue_glass = frosted('verre bleu ardoise', (0.30, 0.50, 0.75), 0.3)

silk, sk = principled('soie blanche', (0.86, 0.84, 0.80), 0.32, **{'Sheen Weight': 1.0, 'Sheen Roughness': 0.3})
sk.inputs['Subsurface Weight'].default_value = 0.15

# voilage : mélange transparent / translucide (s'illumine à contre-jour)
veil = C.materials.new('voilage'); veil.use_nodes = True
vn = veil.node_tree.nodes; vl = veil.node_tree.links
for nd in list(vn):
    if nd.type == 'BSDF_PRINCIPLED': vn.remove(nd)
out = vn['Material Output']
tr = vn.new('ShaderNodeBsdfTransparent'); tl = vn.new('ShaderNodeBsdfTranslucent')
tl.inputs['Color'].default_value = (0.95, 0.94, 0.92, 1)
dif = vn.new('ShaderNodeBsdfDiffuse'); dif.inputs['Color'].default_value = (0.9, 0.89, 0.87, 1)
mix1 = vn.new('ShaderNodeMixShader'); mix1.inputs['Fac'].default_value = 0.35
vl.new(tl.outputs[0], mix1.inputs[1]); vl.new(dif.outputs[0], mix1.inputs[2])
mix2 = vn.new('ShaderNodeMixShader'); mix2.inputs['Fac'].default_value = 0.5
vl.new(tr.outputs[0], mix2.inputs[1]); vl.new(mix1.outputs[0], mix2.inputs[2])
vl.new(mix2.outputs[0], out.inputs['Surface'])
veil.blend_method = 'BLEND' if hasattr(veil, 'blend_method') else None

# ---------------------------------------------------------------- la salle (repère : X vers la baie, Y vers le mur rouge, Z en haut)
RX0, RX1, RY0, RY1, RH = 1.8, 21.0, -6.0, 6.0, 4.4
box('sol', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, -0.1), floor)
box('plafond', (RX1 - RX0, RY1 - RY0, 0.2), ((RX0 + RX1) / 2, 0, RH + 0.1), ceiling)
box('mur rouge', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY1 + 0.1, RH / 2), oxblood)
box('mur nord', (RX1 - RX0, 0.2, RH), ((RX0 + RX1) / 2, RY0 - 0.1, RH / 2), plaster)
box('mur ascenseur', (0.2, RY1 - RY0, RH), (RX0 - 0.1, 0, RH / 2), plaster)
# gorge lumineuse au plafond (le long du mur rouge) : lumière rasante qui révèle l'enduit
cove = box('gorge', (RX1 - RX0 - 1, 0.1, 0.05), ((RX0 + RX1) / 2, RY1 - 0.35, RH - 0.15), ceiling)

# baie (est) : ciel du soir derrière le voilage
sky = C.materials.new('ciel'); sky.use_nodes = True
e = sky.node_tree.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (0.25, 0.32, 0.6, 1); e.inputs['Strength'].default_value = 0.9
sky.node_tree.links.new(e.outputs[0], sky.node_tree.nodes['Material Output'].inputs['Surface'])
box('ciel', (0.05, RY1 - RY0, RH), (RX1 + 0.6, 0, RH / 2), sky)
for yy in (-6, -3, 0, 3, 6):
    box('meneau', (0.12, 0.12, RH), (RX1 + 0.3, yy, RH / 2), black_frame)

# voilage plissé : grand rideau devant la baie + un pan qui tombe près du socle
def curtain(name, x, y0, y1, height, folds, amp, sway=0.0):
    bm = bmesh.new(); nu, nv = 160, 40
    verts = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            u, v = i / nu, j / nv
            y = y0 + (y1 - y0) * u
            pleat = math.sin(u * folds * math.pi * 2) * amp * (0.6 + 0.4 * math.sin(u * 7.1 + 1.3))
            n = noise.noise(Vector((u * 6, v * 2.5, x))) * amp * 0.8
            dx = pleat + n + sway * (1 - v) ** 2 * math.sin(u * 3)
            row.append(bm.verts.new((x + dx, y, height * v)))
        verts.append(row)
    for j in range(nv):
        for i in range(nu):
            bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
    o = mesh_obj(name, bm); o.data.materials.append(veil)
    for p in o.data.polygons: p.use_smooth = True
    return o
curtain('voilage baie', RX1 - 0.25, RY0 + 0.2, RY1 - 0.2, RH - 0.05, 22, 0.09)
curtain('voilage socle', 17.2, 2.2, 4.6, RH - 0.05, 5, 0.12, sway=0.25)

# ---------------------------------------------------------------- socle + flacons (l'objet de la salle)
PX, PY = 14.0, 2.2
box('socle', (0.85, 0.85, 0.82), (PX, PY, 0.41), stone, bevel=0.015)
TOP = 0.82
K = 1.45  # échelle des flacons

def rose_bottle():
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.0)
    for v in bm.verts:
        z = v.co.z
        # flacon arrondi, épaules douces, base aplatie
        sx = 0.20 * (1.0 + 0.10 * (1 - z)) ; sy = 0.12; sz = 0.21
        v.co = Vector((v.co.x * sx, v.co.y * sy, max(z, -0.9) * sz))
    o = mesh_obj('flacon rose', bm); o.data.materials.append(rose_glass)
    for p in o.data.polygons: p.use_smooth = True
    return o

def blue_bottle():
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__('mathutils').Matrix.Rotation(0.4, 3, 'Z'))
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.19, v.co.y * 0.12, max(v.co.z, -0.85) * 0.22))
    o = mesh_obj('flacon bleu', bm); o.data.materials.append(blue_glass)
    bv = o.modifiers.new('bevel', 'BEVEL'); bv.width = 0.004; bv.segments = 2
    return o

def cap(name, x, z, k=1.0):
    # bague dorée
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.045, radius2=0.045, depth=0.025)
    g = mesh_obj(name + ' bague', bm); g.scale = (k, k, k); g.location = (x, PY, z + 0.012 * k); g.data.materials.append(gold)
    for p in g.data.polygons: p.use_smooth = True
    # soie nouée : un tore torsadé et bosselé + un cœur
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=1.0)
    for v in bm.verts:
        ang = math.atan2(v.co.y, v.co.x)
        lobe = 1 + 0.22 * math.sin(ang * 5 + v.co.z * 3) + 0.08 * noise.noise(v.co * 3)
        v.co = Vector((v.co.x * 0.085 * lobe, v.co.y * 0.075 * lobe, v.co.z * 0.06))
    s = mesh_obj(name + ' soie', bm); s.scale = (k, k, k); s.location = (x, PY, z + 0.075 * k); s.data.materials.append(silk)
    smooth(s, 1)

rb = rose_bottle(); rb.scale = (K, K, K); rb.location = (PX - 0.13 * K, PY, TOP + 0.20 * K); rb.rotation_euler = (0, math.radians(7), 0); smooth(rb, 1)
bb = blue_bottle(); bb.scale = (K, K, K); bb.location = (PX + 0.15 * K, PY + 0.01, TOP + 0.205 * K); bb.rotation_euler = (0, math.radians(-8), 0)
cap('flacon rose', PX - 0.105 * K, TOP + 0.40 * K, K * 0.72)
cap('flacon bleu', PX + 0.125 * K, TOP + 0.415 * K, K * 0.72)

# le duo est tourné pour faire face au point de vue de la visite (les deux flacons visibles côte à côte)
from mathutils import Matrix
FACE = math.radians(-50)
for ob in [o for o in sc.objects if o.name.startswith('flacon')]:
    rel = Vector((ob.location.x - PX, ob.location.y - PY, 0)); rel.rotate(Matrix.Rotation(FACE, 3, 'Z'))
    ob.location.x, ob.location.y = PX + rel.x, PY + rel.y
    ob.rotation_euler.rotate_axis('Z', FACE) if False else None
    ob.rotation_euler = (Matrix.Rotation(FACE, 4, 'Z') @ ob.rotation_euler.to_matrix().to_4x4()).to_euler()

# ---------------------------------------------------------------- mur rouge : affiche + typographie or
poster_img = os.path.join(a.inp, 'poster.jpg')
if os.path.exists(poster_img):
    pm = C.materials.new('affiche'); pm.use_nodes = True
    pn = pm.node_tree.nodes; bsdf = pn['Principled BSDF']; bsdf.inputs['Roughness'].default_value = 0.5
    it = pn.new('ShaderNodeTexImage'); it.image = C.images.load(poster_img)
    pm.node_tree.links.new(it.outputs['Color'], bsdf.inputs['Base Color'])
    W, Hh = 1.05, 1.05 * 762 / 498
    box('cadre affiche', (W + 0.08, 0.04, Hh + 0.08), (16.4, RY1 - 0.02, 2.05), black_frame)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(16.4, RY1 - 0.045, 2.05), rotation=(math.radians(90), 0, 0))
    pl = bpy.context.active_object; pl.scale = (W, Hh, 1); pl.data.materials.append(pm)

def text(body, font, size, loc, mat, extrude=0.006, spacing=1.0):
    cu = C.curves.new('t', 'FONT'); cu.body = body; cu.font = C.fonts.load(font)
    cu.size = size; cu.extrude = extrude; cu.space_character = spacing; cu.align_x = 'LEFT'
    o = link(C.objects.new(body, cu)); o.location = loc; o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(mat); return o
serif = os.path.join(a.inp, 'InstrumentSerif-normal.ttf'); serif_i = os.path.join(a.inp, 'InstrumentSerif-italic.ttf')
text('U N S E E N', serif, 0.26, (13.05, RY1 - 0.03, 2.55), gold, 0.008)
text('Feel what you cannot see.', serif_i, 0.13, (13.05, RY1 - 0.03, 2.3), gold, 0.004)
text('01', serif, 0.42, (13.05, RY1 - 0.03, 1.55), gold, 0.01)

# ---------------------------------------------------------------- lumières
def area(name, loc, rot, size, power, color, shape='RECTANGLE', size_y=None):
    l = C.lights.new(name, 'AREA'); l.energy = power; l.color = color; l.shape = shape
    l.size = size
    if size_y is not None: l.size_y = size_y
    o = link(C.objects.new(name, l)); o.location = loc; o.rotation_euler = rot; return o

# projecteur sur les flacons (chaud, cône doux)
sp = C.lights.new('projecteur', 'SPOT'); sp.energy = 1400; sp.color = (1.0, 0.9, 0.8)
sp.spot_size = math.radians(26); sp.spot_blend = 0.7; sp.shadow_soft_size = 0.12
o = link(C.objects.new('projecteur', sp)); o.location = (PX - 0.6, PY - 0.5, RH - 0.05)
o.rotation_euler = (Vector((PX, PY, TOP + 0.3)) - o.location).to_track_quat('-Z', 'Y').to_euler()
# contre-jour froid depuis la baie
area('baie', (RX1 + 0.4, 0, RH / 2), (0, math.radians(-90), 0), 11.5, 700, (0.6, 0.7, 1.0), size_y=4.2)
# gorge lumineuse : rasante sur le mur rouge
area('gorge', ((RX0 + RX1) / 2, RY1 - 0.4, RH - 0.25), (math.radians(-25), 0, 0), 17, 700, (1.0, 0.72, 0.55), size_y=0.12)
# lampe sur le lettrage doré
area('lampe lettrage', (13.9, RY1 - 0.55, 3.3), (math.radians(-30), 0, 0), 2.4, 480, (1.0, 0.85, 0.7), size_y=0.12)
# lampe à tableau sur l'affiche
area('lampe affiche', (16.4, RY1 - 0.5, 3.25), (math.radians(-40), 0, 0), 1.1, 90, (1.0, 0.88, 0.75), size_y=0.12)

# monde : studio HDRI très atténué (reflets doux dans le verre)
world = C.worlds.new('monde'); sc.world = world; world.use_nodes = True
wn = world.node_tree.nodes; bg = wn['Background']
env = wn.new('ShaderNodeTexEnvironment'); env.image = C.images.load(os.path.join(a.inp, 'studio.exr'))
world.node_tree.links.new(env.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.12

# légère brume dans la pièce : rend visible le faisceau du projecteur
if not a.novolume:
    vol = C.materials.new('brume'); vol.use_nodes = True
    vt = vol.node_tree; vt.nodes.remove(vt.nodes['Principled BSDF'])
    pv = vt.nodes.new('ShaderNodeVolumePrincipled'); pv.inputs['Density'].default_value = 0.012
    pv.inputs['Anisotropy'].default_value = 0.35
    vt.links.new(pv.outputs[0], vt.nodes['Material Output'].inputs['Volume'])
    box('brume', (RX1 - RX0 - 0.2, RY1 - RY0 - 0.2, RH - 0.1), ((RX0 + RX1) / 2, 0, RH / 2), vol)

# ---------------------------------------------------------------- caméra (point d'arrêt de la visite : x ≈ 7.5)
cam = C.cameras.new('cam'); cam.lens = 38; cam.sensor_width = 36
cam.dof.use_dof = True; cam.dof.aperture_fstop = 2.2
co = link(C.objects.new('cam', cam)); co.location = (9.7, -1.1, 1.45)
target = Vector((PX + 0.35, PY + 1.0, 1.25))
co.rotation_euler = (target - co.location).to_track_quat('-Z', 'Y').to_euler()
cam.dof.focus_distance = (Vector((PX, PY, TOP + 0.35)) - co.location).length
sc.camera = co

# ---------------------------------------------------------------- rendu
r = sc.render; r.engine = 'CYCLES'; r.resolution_x = a.w; r.resolution_y = a.h; r.resolution_percentage = 100
r.image_settings.file_format = 'PNG'; r.filepath = a.out
cy = sc.cycles; cy.device = 'CPU'; cy.samples = a.samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02
cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
cy.max_bounces = 8; cy.transmission_bounces = 8; cy.volume_bounces = 1; cy.caustics_reflective = False; cy.caustics_refractive = False
cy.volume_step_rate = 4.0
try:
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as ex:
    print('look:', ex)
sc.view_settings.exposure = 0.0
bpy.ops.render.render(write_still=True)
print('RENDU OK ->', a.out)
