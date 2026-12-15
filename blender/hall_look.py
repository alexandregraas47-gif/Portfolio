"""Hall et tarmac réalistes (textures Poly Haven CC0, voir get_textures.py) :
- sol en granit poli qui reflète baie, sièges et plafonniers ;
- vrai ciel photographié (HDRI) + soleil aligné qui traverse les vitres et dessine l'ombre des montants ;
- sièges en cuir, piètements en alu brossé, piliers inox, murs enduits ;
- tarmac : dalles de béton de l'aire de stationnement, asphalte du taxiway, marquages peints usés
  (lignes d'entrée de poste, axe de taxiway, limite d'aire, lignes de sécurité rouges, voie de service), traces de pneus."""
import math, os
import bpy
from mathutils import Vector
import textures as TX
from textures import N

M = bpy.data.materials.get


def _rgb(h):
    h = h.lstrip('#'); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))


def glass_lets_sun_through():
    """les vitrages laissent passer la lumière directe (sinon Cycles les rend opaques au soleil)"""
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        p = m.node_tree.nodes.get('Principled BSDF')
        if not p or p.inputs['Transmission Weight'].default_value < 0.5 or m.get('sunlit'): continue
        m['sunlit'] = True
        nt = m.node_tree; out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if not out or not out.inputs['Surface'].is_linked: continue
        src = out.inputs['Surface'].links[0].from_socket
        lp = nt.nodes.new('ShaderNodeLightPath'); tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        tr.inputs['Color'].default_value = (0.9, 0.93, 0.92, 1)
        mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(lp.outputs['Is Shadow Ray'], mx.inputs['Fac'])
        nt.links.new(src, mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
        if not m.get('frosted'): p.inputs['Roughness'].default_value = 0.0
        p.inputs['IOR'].default_value = 1.5


def sky(tex, rot_deg=24.0, strength=1.0, sun_w=5.5):
    """monde : HDRI de ciel (Kloofendal, Poly Haven) tourné pour que le soleil vienne de l'ouest,
    son disque écrêté et remplacé par une lampe soleil nette au même endroit"""
    w = bpy.context.scene.world or bpy.data.worlds.new('monde'); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = math.radians(rot_deg)
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(tex, 'kloofendal_48d_partly_cloudy_puresky_4k.hdr'), check_existing=True)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    cl = nt.nodes.new('ShaderNodeMix'); cl.data_type = 'RGBA'; cl.blend_type = 'DARKEN'; cl.inputs['Factor'].default_value = 1.0
    cl.inputs['B'].default_value = (40, 40, 40, 1); nt.links.new(env.outputs['Color'], cl.inputs['A'])
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = strength
    nt.links.new(cl.outputs['Result'], bg.inputs['Color'])
    out = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0], out.inputs['Surface'])
    # direction du soleil dans l'image (pixel le plus lumineux : u 0.595, élévation 47.8°), tournée comme le monde
    az = (0.595 - 0.5) * 2 * math.pi; el = math.radians(47.8)
    d = Vector((-math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
    c, s = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))
    d = Vector((c * d.x - s * d.y, s * d.x + c * d.y, d.z))
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN']: bpy.data.objects.remove(o)
    L = bpy.data.lights.new('soleil', 'SUN'); L.energy = sun_w; L.angle = math.radians(0.6); L.color = (1.0, 0.93, 0.82)
    o = bpy.data.objects.new('soleil', L); bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.view_settings.exposure = float(os.environ.get('AG_EXPO', 0.45))
    return d


def interior(tex):
    TX.setup(tex)
    # sol : grandes dalles de calcaire beige adouci (esprit BER : pierre claire chaude, reflets doux)
    fl = M('Airport building02-0039')
    if fl:
        TX.pbr(fl, 'marble_01', 4.0, tint=(0.93, 0.84, 0.7), rough_mul=0.45, normal=0.3, coat=0.35, gray=True)
        fl.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value = 0.1
    # sièges : cuir bleu nuit
    st = M('Airport building02-0031')
    if st: TX.pbr(st, 'brown_leather', 0.35, tint=(0.2, 0.3, 0.75), rough_mul=0.8, gray=True, coat=0.15)
    # piètements, accoudoirs : aluminium brossé
    for n in ('Airport building02-0024', 'Airport building02-0014'):
        m = M(n)
        if not m: continue
        p = N(m).p
        if p:
            p.inputs['Base Color'].default_value = (0.78, 0.79, 0.8, 1); p.inputs['Metallic'].default_value = 1.0
            p.inputs['Roughness'].default_value = 0.22
            p.inputs['Anisotropic'].default_value = 0.6
    # piliers : acier peint gris clair satiné (pas d'inox miroir)
    for n in ('Airport building02-0009', 'Airport building02-0044'):   # 0044 = fûts des colonnes
        m = M(n)
        if m and N(m).p:
            p = N(m).p
            for l in list(p.inputs['Base Color'].links): m.node_tree.links.remove(l)
            for k in ('Metallic', 'Roughness', 'Specular IOR Level'):
                for l in list(p.inputs[k].links): m.node_tree.links.remove(l)
            p.inputs['Base Color'].default_value = (0.52, 0.53, 0.54, 1); p.inputs['Metallic'].default_value = 0.0; p.inputs['Roughness'].default_value = 0.35
            TX.grain(m, scale=0.003, strength=0.04, rough=(0.3, 0.4))
    # murs et cloisons : enduit fin, plafond : grain
    for n in ('Airport building02-0019', 'Airport building02-0018'):
        m = M(n)
        if m: TX.pbr(m, 'grey_plaster_02', 2.0, tint=(1.55, 1.52, 1.45), rough_mul=1.0, normal=0.5, gray=True)
    # noyer (placage vernis satiné) : mur du grand tableau et modules plein autour des portes d'embarquement
    for n in ('Airport building02-0021', 'façade porte'):
        m = M(n)
        if m: TX.pbr(m, 'european_walnut_veneer_04', 1.2, tint=(0.5, 0.4, 0.33), rough_mul=0.8, normal=0.4, coat=0.25)
    for n in ('Airport building02-0007', 'Airport building02-0001', 'Airport building02-0026', 'Airport building02-0008', 'Airport building02-0027', 'Airport building02-0003'):
        m = M(n)
        if m:
            TX.grain(m, scale=0.003, strength=0.05, rough=(0.3, 0.45))
            p = N(m).p
            if p and n in ('Airport building02-0007', 'Airport building02-0001', 'Airport building02-0026'):
                p.inputs['Metallic'].default_value = 0.6     # montants de baie : alu laqué
    # plafond clair (blanc chaud), comme les grands halls BER
    for c in (M('Airport building02-0023'), M('Airport building02-0027')):
      if c and N(c).p:
        p = N(c).p
        for l in list(p.inputs['Base Color'].links): c.node_tree.links.remove(l)
        p.inputs['Base Color'].default_value = (0.82, 0.8, 0.76, 1); p.inputs['Metallic'].default_value = 0.0
        TX.grain(c, scale=0.003, strength=0.03, rough=(0.55, 0.7))
    # portes d'embarquement : verre dépoli (on ne voit pas à travers, comme les vraies portes de passerelle)
    dm = M('Airport building02-0025')
    if dm and N(dm).p:
        p = N(dm).p; p.inputs['Roughness'].default_value = 0.45; p.inputs['Base Color'].default_value = (0.86, 0.9, 0.92, 1)
        p.inputs['Transmission Weight'].default_value = 0.85
        dm['frosted'] = True
    # la baie du modèle n'a pas de vitres : on pose de vrais vitrages (reflets du hall, soleil qui passe)
    gl = bpy.data.materials.new('vitrage baie'); gl.use_nodes = True
    p = gl.node_tree.nodes['Principled BSDF']; p.inputs['Transmission Weight'].default_value = 1.0; p.inputs['Roughness'].default_value = 0.0
    p.inputs['Base Color'].default_value = (0.9, 0.95, 0.96, 1); p.inputs['IOR'].default_value = 1.5
    for x in (-17.32, 11.72):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x, -5.9, 3.25), rotation=(0, math.radians(90), 0))
        o = bpy.context.active_object; o.name = 'vitrage baie'; o.scale = (6.5, 49.2, 1); o.data.materials.append(gl)
    glass_lets_sun_through()


def tarmac(mat, conc, stands, west=-17.2, east=11.6):
    """sol extérieur. stands : liste de (x_baie, y) des postes (ligne d'entrée jaune perpendiculaire à la baie)"""
    TX.pbr(mat, 'clean_asphalt', 3.0, tint=(0.75, 0.75, 0.75), rough_mul=1.0, gray=True)
    g = N(mat)
    geo = g.new('ShaderNodeNewGeometry'); sp = g.new('ShaderNodeSeparateXYZ'); g.k(geo.outputs['Position'], sp.inputs[0])
    X, Y = sp.outputs['X'], sp.outputs['Y']
    # aire de stationnement en dalles de béton (jusqu'à ~85 m de la baie), asphalte au-delà
    apron = g.math('MULTIPLY', g.math('GREATER_THAN', X, west - 85), g.math('LESS_THAN', X, east + 85))
    TX.pbr(mat, 'concrete_floor_02', 4.0, tint=(0.95, 0.95, 0.92), rough_mul=1.0, mask=apron, gray=True)
    g = N(mat)

    def band(v, c, w):   # 1 dans la bande |v - c| < w/2
        return g.math('LESS_THAN', g.math('ABSOLUTE', g.math('SUBTRACT', v, c)), w / 2)

    def dash(v, period, on):
        return g.math('LESS_THAN', g.math('FRACT', g.math('DIVIDE', v, period)), on / period)

    def between(v, a, b):
        return g.math('MULTIPLY', g.math('GREATER_THAN', v, a), g.math('LESS_THAN', v, b))

    def add(a, b): return g.math('MAXIMUM', a, b)

    # joints des dalles (5 m)
    def joint(v, size=5.0):
        f = g.math('FRACT', g.math('DIVIDE', v, size)); return g.math('LESS_THAN', g.math('MINIMUM', f, g.math('SUBTRACT', 1.0, f)), 0.015 / size)
    jt = g.math('MULTIPLY', add(joint(X), joint(Y)), apron)
    # ---- marquages
    yel = None; red = None; wht = None
    for side, bx in ((-1, west), (1, east)):
        far = bx + side * 85
        # limite d'aire : double ligne jaune continue
        e = add(band(X, far, 0.15), band(X, far - side * 0.45, 0.15))
        # axe du taxiway, 23 m plus loin
        e = add(e, band(X, far + side * 23, 0.15))
        yel = e if yel is None else add(yel, e)
        # ligne de sécurité rouge (zone de manœuvre des passerelles), à 30 m de la baie
        r = band(X, bx + side * 30, 0.2); red = r if red is None else add(red, r)
        # voie de service : deux lignes blanches, l'extérieure en tirets
        wl = add(band(X, bx + side * 36, 0.15), g.math('MULTIPLY', band(X, bx + side * 43, 0.15), dash(Y, 6, 3)))
        wht = wl if wht is None else add(wht, wl)
    for sx, sy, nose in stands:
        side = -1 if sx < 0 else 1
        lo, hi = sorted((sx, sx + side * 108))
        s = g.math('MULTIPLY', band(Y, sy, 0.15), between(X, lo, hi))
        # barre d'arrêt sous la roue avant (≈ 3 m derrière le nez), perpendiculaire à la ligne
        s = add(s, g.math('MULTIPLY', band(X, nose + side * 3.0, 0.3), band(Y, sy, 4.0)))
        yel = add(yel, s)
    # usure de la peinture
    nz = g.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 10
    g.k(g.pos(0.35), nz.inputs['Vector'])
    wear = g.math('GREATER_THAN', nz.outputs['Fac'], 0.36)
    paint = g.math('MULTIPLY', add(add(yel, red), wht), wear)
    old = g.p.inputs['Base Color']; prev = old.links[0].from_socket
    c = g.mix(jt, prev, (0.05, 0.05, 0.05))
    c = g.mix(g.math('MULTIPLY', yel, wear), c, _rgb('#e3a51c'))
    c = g.mix(g.math('MULTIPLY', red, wear), c, _rgb('#b3261e'))
    c = g.mix(g.math('MULTIPLY', wht, wear), c, (0.85, 0.85, 0.83))
    # traces de pneus et taches d'huile dans l'axe des postes
    oil = g.new('ShaderNodeTexNoise'); oil.inputs['Scale'].default_value = 1.0; oil.inputs['Detail'].default_value = 4
    g.k(g.pos(3.0), oil.inputs['Vector'])
    st = None
    for sx, sy, _ in stands:
        b = band(Y, sy, 9.0); st = b if st is None else add(st, b)
    stain = g.math('MULTIPLY', g.math('MULTIPLY', g.math('GREATER_THAN', oil.outputs['Fac'], 0.55), 0.45), st if st is not None else 0.0)
    c = g.mix(stain, c, (0.04, 0.04, 0.04), 'MULTIPLY')
    g.k(c, old)
    rough = g.p.inputs['Roughness'].links[0].from_socket
    g.k(g.math('ADD', g.math('MULTIPLY', rough, g.math('SUBTRACT', 1.0, g.math('MULTIPLY', paint, 0.35))), 0.0), g.p.inputs['Roughness'])
    # béton du rez-de-chaussée
    if conc: TX.pbr(conc, 'concrete_floor_02', 3.0, tint=(0.9, 0.9, 0.88), gray=True)
