"""Outils communs aux scènes Blender de la tour (une salle = un script)."""
import argparse, math, os, sys
import bpy, bmesh
from mathutils import Vector, Matrix, noise

C = bpy.data

# Dimensions communes à toutes les salles (repère : X vers la baie, Y vers le mur du fond, Z en haut)
RX0, RX1, RY0, RY1, RH = 1.8, 21.0, -6.0, 6.0, 4.4


def args(extra=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--in', dest='inp', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--w', type=int, default=1600)
    ap.add_argument('--h', type=int, default=900)
    ap.add_argument('--samples', type=int, default=128)
    if extra: extra(ap)
    return ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def link(o):
    bpy.context.scene.collection.objects.link(o); return o


def mesh_obj(name, bm):
    me = C.meshes.new(name); bm.to_mesh(me); bm.free()
    return link(C.objects.new(name, me))


def box(name, size, loc, mat, bevel=0.0, segments=3):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    o = mesh_obj(name, bm); o.location = loc
    if mat: o.data.materials.append(mat)
    if bevel:
        m = o.modifiers.new('bevel', 'BEVEL'); m.width = bevel; m.segments = segments
    return o


def cylinder(name, r, depth, loc, mat, segs=48, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    o = mesh_obj(name, bm); o.location = loc
    if mat: o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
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
        b.inputs[k].default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 else v
    return m, b


def noise_bump(mat, bsdf, scale=8.0, strength=0.15, detail=8.0, color_mix=None, rough_range=None, coord='Object'):
    nt = mat.node_tree; n = nt.nodes; L = nt.links
    tc = n.new('ShaderNodeTexCoord'); tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = scale; tex.inputs['Detail'].default_value = detail
    tex.inputs['Roughness'].default_value = 0.6
    L.new(tc.outputs[coord], tex.inputs['Vector'])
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


def emission(name, color, strength):
    m = C.materials.new(name); m.use_nodes = True
    e = m.node_tree.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (*color, 1); e.inputs['Strength'].default_value = strength
    m.node_tree.links.new(e.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface'])
    return m


def image_mat(name, path, emissive=0.0, rough=0.5):
    m = C.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    it = nt.nodes.new('ShaderNodeTexImage'); it.image = C.images.load(path)
    nt.links.new(it.outputs['Color'], b.inputs['Base Color'])
    if emissive:
        nt.links.new(it.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emissive
        b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    return m


def plane(name, w, h, loc, rot, mat):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (w, h, 1)
    if mat: o.data.materials.append(mat)
    return o


def text(body, font, size, loc, mat, extrude=0.006, spacing=1.0, rot=(math.radians(90), 0, 0), align='LEFT'):
    cu = C.curves.new('t', 'FONT'); cu.body = body; cu.font = C.fonts.load(font)
    cu.size = size; cu.extrude = extrude; cu.space_character = spacing; cu.align_x = align
    o = link(C.objects.new(body, cu)); o.location = loc; o.rotation_euler = rot
    o.data.materials.append(mat); return o


def area(name, loc, target, size, power, color, size_y=None):
    l = C.lights.new(name, 'AREA'); l.energy = power; l.color = color; l.shape = 'RECTANGLE'
    l.size = size; l.size_y = size if size_y is None else size_y
    o = link(C.objects.new(name, l)); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o


def spot(name, loc, target, power, color, angle=30, blend=0.7, soft=0.1):
    l = C.lights.new(name, 'SPOT'); l.energy = power; l.color = color
    l.spot_size = math.radians(angle); l.spot_blend = blend; l.shadow_soft_size = soft
    o = link(C.objects.new(name, l)); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o


def world_hdri(path, strength):
    sc = bpy.context.scene
    w = C.worlds.new('monde'); sc.world = w; w.use_nodes = True
    wn = w.node_tree.nodes; bg = wn['Background']
    env = wn.new('ShaderNodeTexEnvironment'); env.image = C.images.load(path)
    w.node_tree.links.new(env.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength


def haze(density):
    vol = C.materials.new('brume'); vol.use_nodes = True
    vt = vol.node_tree; vt.nodes.remove(vt.nodes['Principled BSDF'])
    pv = vt.nodes.new('ShaderNodeVolumePrincipled'); pv.inputs['Density'].default_value = density
    pv.inputs['Anisotropy'].default_value = 0.35
    vt.links.new(pv.outputs[0], vt.nodes['Material Output'].inputs['Volume'])
    return box('brume', (RX1 - RX0 - 0.2, RY1 - RY0 - 0.2, RH - 0.1), ((RX0 + RX1) / 2, 0, RH / 2), vol)


def camera(loc, target, lens=35, fstop=2.4, focus=None):
    sc = bpy.context.scene
    cam = C.cameras.new('cam'); cam.lens = lens; cam.sensor_width = 36
    cam.dof.use_dof = fstop is not None
    if fstop: cam.dof.aperture_fstop = fstop
    co = link(C.objects.new('cam', cam)); co.location = loc
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.dof.focus_distance = (Vector(focus or target) - Vector(loc)).length
    sc.camera = co; return co


def render(a, look='AgX - Medium High Contrast', exposure=0.0):
    sc = bpy.context.scene
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x = a.w; r.resolution_y = a.h; r.resolution_percentage = 100
    r.image_settings.file_format = 'PNG'; r.filepath = a.out
    cy = sc.cycles; cy.device = 'CPU'; cy.samples = a.samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02
    cy.use_denoising = True
    try: cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    cy.max_bounces = 8; cy.transmission_bounces = 8; cy.volume_bounces = 1
    cy.caustics_reflective = False; cy.caustics_refractive = False; cy.volume_step_rate = 4.0
    try:
        sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = look
    except Exception as ex: print('look:', ex)
    sc.view_settings.exposure = exposure
    bpy.ops.render.render(write_still=True)
    print('RENDU OK ->', a.out)
