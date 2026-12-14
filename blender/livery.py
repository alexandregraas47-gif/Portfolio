"""Livrées du 777 « universel » : un même avion, peint aux couleurs de chaque destination du portfolio.
Les marques sont celles des projets d'Alex (fictives ou personnelles) ; aucune marque tierce n'est peinte.

apply(piv, objs, k)  — piv : l'empty parent de l'avion (repère du modèle, en pouces) ; objs : ses objets ; k : n° de destination.
"""
import math, os
import bpy
from mathutils import Vector

def H(h):
    """couleur hexadécimale (sRGB) → valeurs linéaires attendues par les shaders"""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)
# n° = data-k de l'écran des départs
LIVERIES = [
    dict(name='KSI × SATURN', fin='K×S', tail='#7a1f33', engine='#7a1f33', band='#3fa7b5', belly='#d9dde2', text='#7a1f33', fintext='#ffffff'),
    dict(name='FASHION LAB', fin='FL', tail='#7b2236', engine='#111111', band='#d9c7b8', belly='#e9e3d8', text='#111111', fintext='#e9e3d8'),
    dict(name='GLOBALCAREER', fin='GC', tail='#0b111d', engine='#0b111d', band='#f0d4af', belly='#0b111d', text='#0b111d', fintext='#f0d4af'),
    dict(name='ORION', fin='O', tail='#05060a', engine='#2f6bff', band='#2f6bff', belly='#05060a', text='#05060a', fintext='#f0c27a'),
    dict(name="CHILD'N'FUN", fin='CNF', tail='#e9a23b', engine='#e9a23b', band='#88aaaa', belly='#d9dde2', text='#e9a23b', fintext='#ffffff'),
    dict(name='S-CLASS W223', fin='W223', tail='#1a1c1f', engine='#9aa0a6', band='#9aa0a6', belly='#2b2e33', text='#1a1c1f', fintext='#c9ced3'),
]
IN = 0.0254
FUS_X, FUS_R = 1.55 / IN, 3.25 / IN        # axe et rayon (élargi) du fuselage, repère du modèle
BELLY_Z, BAND_Z = 4.95 / IN, 5.22 / IN     # ventre sous 4,95 m, bande jusqu'à 5,22 m (sous le plancher cabine 5,58 m)


def _paint(mat, rgb, metal=None, rough=None):
    if not mat or not mat.node_tree: return
    p = mat.node_tree.nodes.get('Principled BSDF')
    if not p: return
    for l in list(p.inputs['Base Color'].links): mat.node_tree.links.remove(l)
    p.inputs['Base Color'].default_value = (*rgb, 1)
    if metal is not None: p.inputs['Metallic'].default_value = metal
    if rough is not None: p.inputs['Roughness'].default_value = rough


def _hull(mat, piv, L):
    """carlingue : blanc, bande de couleur et ventre teinté (masque limité au fuselage, les ailes restent blanches)"""
    if not mat or not mat.node_tree: return
    nt = mat.node_tree; N = nt.nodes; K = nt.links.new
    p = N.get('Principled BSDF')
    if not p: return
    base = p.inputs['Base Color'].default_value[:]
    tc = N.new('ShaderNodeTexCoord'); tc.object = piv
    sep = N.new('ShaderNodeSeparateXYZ'); K(tc.outputs['Object'], sep.inputs[0])
    def m(op, a, b=None, v=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        if isinstance(a, float): n.inputs[0].default_value = a
        else: K(a, n.inputs[0])
        if b is not None:
            if isinstance(b, float): n.inputs[1].default_value = b
            else: K(b, n.inputs[1])
        return n.outputs[0]
    geo = N.new('ShaderNodeNewGeometry')   # l'habillage intérieur est la face arrière de la même peau : on ne peint que l'extérieur
    fus = m('MULTIPLY', m('LESS_THAN', m('ABSOLUTE', m('SUBTRACT', sep.outputs['X'], float(FUS_X))), float(FUS_R)), m('SUBTRACT', 1.0, geo.outputs['Backfacing']))
    z = sep.outputs['Z']
    belly = m('MULTIPLY', m('LESS_THAN', z, float(BELLY_Z)), fus)
    band = m('MULTIPLY', m('MULTIPLY', m('GREATER_THAN', z, float(BELLY_Z)), m('LESS_THAN', z, float(BAND_Z))), fus)
    def mix(fac, a, b):
        n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; K(fac, n.inputs['Factor'])
        if isinstance(a, tuple): n.inputs['A'].default_value = a
        else: K(a, n.inputs['A'])
        n.inputs['B'].default_value = b; return n.outputs['Result']
    c = mix(belly, tuple(base), (*H(L['belly']), 1))
    c = mix(band, c, (*H(L['band']), 1))
    K(c, p.inputs['Base Color'])


def _text(body, font, size, color, emissive=0.0):
    cu = bpy.data.curves.new('livrée', 'FONT'); cu.body = body; cu.size = size; cu.extrude = 0.004
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new('livrée ' + body, cu); bpy.context.scene.collection.objects.link(o)
    mat = bpy.data.materials.new('peinture ' + body)
    p = mat.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*H(color), 1); p.inputs['Roughness'].default_value = 0.35
    p.inputs['Coat Weight'].default_value = 0.5
    o.data.materials.append(mat); return o


def _stick(o, piv, p_model, side, up=(0, 0, 1)):
    """pose un texte à plat sur la carlingue : on lance un rayon depuis l'extérieur vers le point visé"""
    mw = piv.matrix_world; sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    tgt = mw @ Vector(p_model)
    out = mw.to_3x3() @ Vector((side, 0, 0)); out.normalize()
    hit, loc, nor, *_ = sc.ray_cast(dg, tgt + out * 8, -out)
    if not hit: loc, nor = tgt, out
    if nor.dot(out) < 0: nor = -nor
    fwd = (mw.to_3x3() @ Vector((0, -1, 0))).normalized()     # nez du modèle = -y
    x = -fwd if side > 0 else fwd                              # se lit du nez vers la queue, des deux côtés
    zz = nor.normalized(); y = zz.cross(x).normalized(); x = y.cross(zz)
    from mathutils import Matrix
    R = Matrix((x, y, zz)).transposed().to_4x4()
    o.matrix_world = Matrix.Translation(loc + nor * 0.012) @ R
    o.parent = piv; o.matrix_parent_inverse = piv.matrix_world.inverted()


def apply(piv, objs, k, fonts):
    L = LIVERIES[k]
    mats = {m.name: m for o in objs if o.type == 'MESH' for m in o.data.materials if m}
    _paint(mats.get('Red_1'), H(L['tail']), rough=0.3)                 # dérive
    _paint(mats.get('material_70'), H(L['engine']), rough=0.3)         # nacelles des réacteurs
    # la peau du fuselage est « Ivory » (aussi l'habillage intérieur, au-dessus du plancher : non touché) + la section arrière
    # mot « Airline » d'origine : il est incrusté dans la dérive (le cacher laisse un trou), on le peint donc comme elle
    _paint(mats.get('0128_White'), H(L['tail']), rough=0.3)
    for n in ('Ivory', 'Color_001_1'):
        _paint(mats.get(n), (0.93, 0.93, 0.92), rough=0.32); _hull(mats.get(n), piv, L)
    bpy.context.view_layer.update()
    # nom de la destination au-dessus des hublots, en arrière de la porte avant ; monogramme sur la dérive
    for side in (1, -1):
        t = _text(L['name'], fonts['name'], 1.25, L['text'])
        _stick(t, piv, (FUS_X + side * 3.0 / IN, 25.5 / IN, 7.6 / IN), side)
        f = _text(L['fin'], fonts['fin'], 1.5, L['fintext'])
        _stick(f, piv, (1.5 / IN + side * 0.3 / IN, 71.3 / IN, 12.2 / IN), side)
    return L
