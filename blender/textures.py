"""Matières réalistes : textures PBR (Poly Haven, CC0 — voir get_textures.py) et reliefs procéduraux.
Chaque fonction prend un matériau existant et branche couleur / normale / rugosité sur son Principled BSDF."""
import os
import bpy

TEX = None   # dossier des textures, fixé par setup()


def setup(folder):
    global TEX
    TEX = folder


def _img(path, srgb=True):
    im = bpy.data.images.load(path, check_existing=True)
    if not srgb: im.colorspace_settings.name = 'Non-Color'
    return im


class N:
    """raccourcis de nœuds sur un matériau"""
    def __init__(self, mat):
        self.nt = mat.node_tree; self.n = self.nt.nodes; self.k = self.nt.links.new
        self.p = self.n.get('Principled BSDF')

    def new(self, t, **kw):
        x = self.n.new(t)
        for a, v in kw.items(): setattr(x, a, v)
        return x

    def math(self, op, a, b=None):
        m = self.new('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): m.inputs[i].default_value = float(v)
            else: self.k(v, m.inputs[i])
        return m.outputs[0]

    def mix(self, fac, a, b, blend='MIX'):
        m = self.new('ShaderNodeMix', data_type='RGBA', blend_type=blend)
        for s, v in (('Factor', fac), ('A', a), ('B', b)):
            if isinstance(v, (int, float)): m.inputs[s].default_value = float(v)
            elif isinstance(v, tuple): m.inputs[s].default_value = v if len(v) == 4 else (*v, 1)
            else: self.k(v, m.inputs[s])
        return m.outputs['Result']

    def pos(self, scale):
        """position monde en mètres / taille du motif"""
        g = self.new('ShaderNodeNewGeometry'); v = self.new('ShaderNodeVectorMath', operation='SCALE')
        self.k(g.outputs['Position'], v.inputs[0]); v.inputs['Scale'].default_value = 1.0 / scale
        return v.outputs['Vector']

    def tex(self, tid, kind, vec, srgb=False):
        t = self.new('ShaderNodeTexImage', projection='BOX', projection_blend=0.25)
        t.image = _img(os.path.join(TEX, f'{tid}_{kind}.jpg'), srgb); self.k(vec, t.inputs['Vector'])
        return t


def pbr(mat, tid, scale, tint=None, rough_mul=1.0, normal=1.0, mask=None, coat=None, gray=False):
    """habille un matériau d'une texture PBR projetée en boîte (motif de `scale` m). tint : couleur multipliée.
    mask (sortie 0..1) : n'applique la texture que là où mask = 1, l'ancienne couleur ailleurs."""
    if not mat or not mat.use_nodes: return
    g = N(mat)
    if not g.p: return
    vec = g.pos(scale)
    d = g.tex(tid, 'diff', vec, srgb=True).outputs['Color']
    if gray:                                                   # on ne garde que la matière (valeurs), la couleur vient de tint
        bw = _bw(g, d); c = g.new('ShaderNodeCombineColor'); [g.k(bw, c.inputs[i]) for i in range(3)]; d = c.outputs[0]
    if tint: d = g.mix(1.0, d, tint, 'MULTIPLY')
    old = g.p.inputs['Base Color']
    prev = old.links[0].from_socket if old.is_linked else tuple(old.default_value)
    col = g.mix(mask, prev, d) if mask is not None else d
    g.k(col, old)
    r = g.tex(tid, 'rough', vec).outputs['Color']
    r = g.math('MULTIPLY', _bw(g, r), rough_mul)
    if mask is not None: r = g.math('ADD', g.math('MULTIPLY', r, mask), g.math('MULTIPLY', g.p.inputs['Roughness'].default_value, g.math('SUBTRACT', 1.0, mask)))
    g.k(r, g.p.inputs['Roughness'])
    nm = g.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = normal
    g.k(g.tex(tid, 'nor', vec).outputs['Color'], nm.inputs['Color'])
    nrm = nm.outputs['Normal']
    if mask is not None:
        geo = g.new('ShaderNodeNewGeometry'); vm = g.new('ShaderNodeMix', data_type='VECTOR'); g.k(mask, vm.inputs['Factor'])
        g.k(geo.outputs['Normal'], vm.inputs[4]); g.k(nrm, vm.inputs[5]); nrm = vm.outputs[1]
    g.k(nrm, g.p.inputs['Normal'])
    if coat is not None: g.p.inputs['Coat Weight'].default_value = coat
    g.p.inputs['Metallic'].default_value = 0.0


def _bw(g, c):
    b = g.new('ShaderNodeRGBToBW'); g.k(c, b.inputs[0]); return b.outputs[0]


def grain(mat, scale=0.004, strength=0.08, rough=(0.38, 0.5)):
    """grain fin de plastique moulé / peinture (« peau d'orange ») + rugosité irrégulière"""
    if not mat or not mat.use_nodes: return
    g = N(mat)
    if not g.p or g.p.inputs['Normal'].is_linked: return
    nz = g.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 6
    g.k(g.pos(scale), nz.inputs['Vector'])
    bm = g.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = strength; bm.inputs['Distance'].default_value = 0.001
    g.k(nz.outputs['Fac'], bm.inputs['Height']); g.k(bm.outputs['Normal'], g.p.inputs['Normal'])
    big = g.new('ShaderNodeTexNoise'); big.inputs['Scale'].default_value = 1.0; g.k(g.pos(0.6), big.inputs['Vector'])
    mr = g.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = rough
    g.k(big.outputs['Fac'], mr.inputs['Value'])
    if not g.p.inputs['Roughness'].is_linked: g.k(mr.outputs['Result'], g.p.inputs['Roughness'])


def panels(mat, piv, IN=0.0254, frame=0.53, stringers=(4.3, 6.95, 7.95, 8.6)):
    """carlingue : jointures de tôles (cadres tous les ~53 cm groupés par panneaux de 1,6 m, lisses longitudinales),
    lignes de rivets, et vernis à reflets irréguliers — uniquement sur la face extérieure"""
    if not mat or not mat.use_nodes: return
    g = N(mat)
    if not g.p: return
    tc = g.new('ShaderNodeTexCoord'); tc.object = piv
    sep = g.new('ShaderNodeSeparateXYZ'); g.k(tc.outputs['Object'], sep.inputs[0])
    y = g.math('MULTIPLY', sep.outputs['Y'], IN); z = g.math('MULTIPLY', sep.outputs['Z'], IN)
    back = g.new('ShaderNodeNewGeometry').outputs['Backfacing']
    ext = g.math('SUBTRACT', 1.0, back)
    def seam(v, period, w):
        f = g.math('FRACT', g.math('DIVIDE', v, period))
        return g.math('LESS_THAN', g.math('MINIMUM', f, g.math('SUBTRACT', 1.0, f)), w / period)
    s = seam(y, frame * 3, 0.01)
    for zz in stringers:
        s = g.math('MAXIMUM', s, g.math('LESS_THAN', g.math('ABSOLUTE', g.math('SUBTRACT', z, zz)), 0.008))
    # rivets : points tous les 4 cm le long des jointures transversales
    riv = g.math('MULTIPLY', seam(y, frame * 3, 0.022), g.math('LESS_THAN', g.math('FRACT', g.math('DIVIDE', z, 0.045)), 0.18))
    h = g.math('MULTIPLY', g.math('ADD', g.math('MULTIPLY', s, -1.0), g.math('MULTIPLY', riv, 0.5)), ext)
    bm = g.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.35; bm.inputs['Distance'].default_value = 0.0015
    g.k(h, bm.inputs['Height'])
    # grain de peinture par-dessus
    nz = g.new('ShaderNodeTexNoise'); nz.inputs['Detail'].default_value = 5; g.k(g.pos(0.005), nz.inputs['Vector'])
    bm2 = g.new('ShaderNodeBump'); bm2.inputs['Strength'].default_value = 0.04; bm2.inputs['Distance'].default_value = 0.001
    g.k(nz.outputs['Fac'], bm2.inputs['Height']); g.k(bm2.outputs['Normal'], bm.inputs['Normal'])
    g.k(bm.outputs['Normal'], g.p.inputs['Normal'])
    # jointures un peu plus sombres + salissures légères sous le ventre et derrière les réacteurs
    old = g.p.inputs['Base Color']; prev = old.links[0].from_socket if old.is_linked else tuple(old.default_value)
    dirt = g.new('ShaderNodeTexNoise'); dirt.inputs['Detail'].default_value = 8; g.k(g.pos(1.2), dirt.inputs['Vector'])
    low = g.math('MULTIPLY', g.math('LESS_THAN', z, 4.6), g.math('MULTIPLY', dirt.outputs['Fac'], 0.35))
    dark = g.math('MULTIPLY', g.math('ADD', g.math('MULTIPLY', s, 0.45), low), ext)
    g.k(g.mix(dark, prev, (0.25, 0.24, 0.22), 'MULTIPLY'), old)
    big = g.new('ShaderNodeTexNoise'); g.k(g.pos(2.5), big.inputs['Vector'])
    mr = g.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.18; mr.inputs['To Max'].default_value = 0.34
    g.k(big.outputs['Fac'], mr.inputs['Value'])
    if not g.p.inputs['Roughness'].is_linked: g.k(mr.outputs['Result'], g.p.inputs['Roughness'])


def floor_mask(mat, zmax):
    """1 sur le sol (position monde z < zmax et face tournée vers le haut), 0 ailleurs"""
    g = N(mat); geo = g.new('ShaderNodeNewGeometry')
    sp = g.new('ShaderNodeSeparateXYZ'); g.k(geo.outputs['Position'], sp.inputs[0])
    sn = g.new('ShaderNodeSeparateXYZ'); g.k(geo.outputs['Normal'], sn.inputs[0])
    return g.math('MULTIPLY', g.math('LESS_THAN', sp.outputs['Z'], zmax), g.math('GREATER_THAN', sn.outputs['Z'], 0.7))


def outward_mask(mat, ax, az):
    """1 sur les faces tournées vers l'extérieur d'un tunnel d'axe y passant par (ax, az)"""
    g = N(mat); geo = g.new('ShaderNodeNewGeometry')
    d = g.new('ShaderNodeVectorMath', operation='SUBTRACT'); g.k(geo.outputs['Position'], d.inputs[0]); d.inputs[1].default_value = (ax, 0, az)
    m = g.new('ShaderNodeVectorMath', operation='MULTIPLY'); g.k(d.outputs[0], m.inputs[0]); m.inputs[1].default_value = (1, 0, 1)
    dot = g.new('ShaderNodeVectorMath', operation='DOT_PRODUCT'); g.k(m.outputs[0], dot.inputs[0]); g.k(geo.outputs['Normal'], dot.inputs[1])
    nrm = g.new('ShaderNodeVectorMath', operation='NORMALIZE'); g.k(m.outputs[0], nrm.inputs[0])
    g.k(nrm.outputs[0], dot.inputs[0])
    sn = g.new('ShaderNodeSeparateXYZ'); g.k(geo.outputs['Normal'], sn.inputs[0])
    return g.math('MULTIPLY', g.math('GREATER_THAN', dot.outputs['Value'], 0.4), g.math('LESS_THAN', g.math('ABSOLUTE', sn.outputs['Y']), 0.5))


def slabs(mat, size=5.0):
    """tarmac : dalles de béton brossé avec joints sombres"""
    pbr(mat, 'brushed_concrete', 3.0, tint=(0.62, 0.62, 0.6), rough_mul=1.0)
    g = N(mat); p = g.pos(size); sp = g.new('ShaderNodeSeparateXYZ'); g.k(p, sp.inputs[0])
    def j(v):
        f = g.math('FRACT', v); return g.math('LESS_THAN', g.math('MINIMUM', f, g.math('SUBTRACT', 1.0, f)), 0.012 / size)
    joint = g.math('MAXIMUM', j(sp.outputs['X']), j(sp.outputs['Y']))
    old = g.p.inputs['Base Color']; prev = old.links[0].from_socket
    g.k(g.mix(joint, prev, (0.08, 0.08, 0.08)), old)


def joints(mat, period=1.22, width=0.006, mask=None):
    """joints verticaux entre panneaux (le long de y, en m) : liseré sombre en creux"""
    if not mat or not mat.use_nodes: return
    g = N(mat)
    if not g.p: return
    geo = g.new('ShaderNodeNewGeometry'); sp = g.new('ShaderNodeSeparateXYZ'); g.k(geo.outputs['Position'], sp.inputs[0])
    f = g.math('FRACT', g.math('DIVIDE', sp.outputs['Y'], period))
    j = g.math('LESS_THAN', g.math('MINIMUM', f, g.math('SUBTRACT', 1.0, f)), width / period)
    if mask is not None: j = g.math('MULTIPLY', j, mask)
    old = g.p.inputs['Base Color']; prev = old.links[0].from_socket if old.is_linked else tuple(old.default_value)
    g.k(g.mix(j, prev, (0.12, 0.12, 0.12)), old)
    bm = g.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.5; bm.inputs['Distance'].default_value = 0.002
    g.k(g.math('SUBTRACT', 1.0, j), bm.inputs['Height'])
    if g.p.inputs['Normal'].is_linked: g.k(g.p.inputs['Normal'].links[0].from_socket, bm.inputs['Normal'])
    g.k(bm.outputs['Normal'], g.p.inputs['Normal'])
