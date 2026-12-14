"""Livrées du 777 « universel » : un même avion, peint aux couleurs de chaque destination du portfolio.
Les marques sont celles des projets d'Alex (fictives ou personnelles) ; aucune marque tierce n'est peinte.

apply(piv, objs, k)  — piv : l'empty parent de l'avion (repère du modèle, en pouces) ; objs : ses objets ; k : n° de destination.
"""
import math, os
import bpy, bmesh
from mathutils import Vector, Matrix

def H(h):
    """couleur hexadécimale (sRGB) → valeurs linéaires attendues par les shaders"""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)
# n° = data-k de l'écran des départs. Chaque livrée : couleurs + motif de dérive + débord sur l'arrière du fuselage.
# stripes : bandes parallèles au bord d'attaque de la dérive (décalage en m, largeur en m, couleur)
LIVERIES = [
    dict(name='KSI × SATURN', fin='K×S', tail='#7a1f33', tail2='#4a0f1e', engine='#7a1f33', band='#3fa7b5', belly='#d9dde2', text='#7a1f33', fintext='#ffffff',
         stripes=[(2.2, 0.55, '#3fa7b5'), (3.0, 0.25, '#ffffff')], wrap=True, pin='#3fa7b5'),
    dict(name='FASHION LAB', fin='FL', tail='#111111', tail2='#2a2a2a', engine='#111111', band='#7b2236', belly='#e9e3d8', text='#111111', fintext='#e9e3d8',
         stripes=[(2.4, 0.9, '#7b2236')], wrap=True, pin='#7b2236'),
    dict(name='GLOBALCAREER', fin='GC', tail='#0b111d', tail2='#1c2b45', engine='#0b111d', band='#f0d4af', belly='#0b111d', text='#0b111d', fintext='#f0d4af',
         stripes=[(2.6, 0.35, '#f0d4af'), (3.2, 0.12, '#f0d4af')], wrap=True, pin='#f0d4af'),
    dict(name='ORION', fin='O', tail='#05060a', tail2='#1d3fa8', engine='#05060a', band='#2f6bff', belly='#05060a', text='#05060a', fintext='#f0c27a',
         stripes=[(2.5, 0.3, '#2f6bff')], wrap=True, pin='#2f6bff', stars=True),
    dict(name="CHILD'N'FUN", fin='CNF', tail='#e9a23b', tail2='#d9772a', engine='#e9a23b', band='#88aaaa', belly='#d9dde2', text='#e07a2a', fintext='#ffffff',
         stripes=[(1.6, 0.5, '#88aaaa'), (2.4, 0.5, '#f2d05c'), (3.2, 0.5, '#e0607e')], wrap=True, pin='#88aaaa'),
    dict(name='S-CLASS W223', fin='W223', tail='#1a1c1f', tail2='#5d636b', engine='#1a1c1f', band='#9aa0a6', belly='#2b2e33', text='#1a1c1f', fintext='#c9ced3',
         stripes=[(2.5, 0.12, '#c9ced3'), (2.8, 0.12, '#c9ced3')], wrap=True, pin='#9aa0a6'),
]
IN = 0.0254
FUS_X, FUS_R = 1.55 / IN, 3.25 / IN        # axe et rayon (élargi) du fuselage, repère du modèle
BELLY_Z, BAND_Z = 4.95 / IN, 5.22 / IN     # ventre sous 4,95 m, bande jusqu'à 5,22 m (sous le plancher cabine 5,58 m)


def _paint(mat, rgb, metal=None, rough=None, coat=0.6):
    if not mat or not mat.node_tree: return
    p = mat.node_tree.nodes.get('Principled BSDF')
    if not p: return
    for l in list(p.inputs['Base Color'].links): mat.node_tree.links.remove(l)
    p.inputs['Base Color'].default_value = (*rgb, 1)
    if metal is not None: p.inputs['Metallic'].default_value = metal
    if rough is not None: p.inputs['Roughness'].default_value = rough
    p.inputs['Coat Weight'].default_value = coat; p.inputs['Coat Roughness'].default_value = 0.06   # vernis avion


class G:
    """petit constructeur de graphe : coordonnées du modèle (en m) et opérations, pour écrire la livrée comme des formules"""
    def __init__(self, mat, piv):
        self.nt = mat.node_tree; self.N = self.nt.nodes; self.K = self.nt.links.new
        self.p = self.N.get('Principled BSDF')
        tc = self.N.new('ShaderNodeTexCoord'); tc.object = piv
        sep = self.N.new('ShaderNodeSeparateXYZ'); self.K(tc.outputs['Object'], sep.inputs[0])
        self.x, self.y, self.z = (self.m('MULTIPLY', sep.outputs[a], IN) for a in 'XYZ')
        self.pos = tc.outputs['Object']
        self.back = self.N.new('ShaderNodeNewGeometry').outputs['Backfacing']

    def m(self, op, a, b=None):
        n = self.N.new('ShaderNodeMath'); n.operation = op
        for k, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[k].default_value = float(v)
            else: self.K(v, n.inputs[k])
        return n.outputs[0]

    def between(self, v, lo, hi): return self.m('MULTIPLY', self.m('GREATER_THAN', v, lo), self.m('LESS_THAN', v, hi))
    def lin(self, a, ka, b, kb, c=0.0): return self.m('ADD', self.m('ADD', self.m('MULTIPLY', a, ka), self.m('MULTIPLY', b, kb)), c)

    def mix(self, fac, a, b):
        n = self.N.new('ShaderNodeMix'); n.data_type = 'RGBA'; self.K(fac, n.inputs['Factor'])
        for sock, v in (('A', a), ('B', b)):
            if isinstance(v, tuple): n.inputs[sock].default_value = v if len(v) == 4 else (*v, 1)
            else: self.K(v, n.inputs[sock])
        return n.outputs['Result']


def _tail_colour(g, L):
    """motif de dérive, aussi prolongé sur l'arrière du fuselage : dégradé vertical + bandes parallèles au bord d'attaque"""
    t = g.m('MINIMUM', g.m('MAXIMUM', g.m('DIVIDE', g.m('SUBTRACT', g.z, 7.0), 11.0), 0.0), 1.0)
    c = g.mix(t, H(L['tail']), H(L['tail2']))
    d = g.lin(g.y, 1.0, g.z, -0.78, -(65.2 - 0.78 * 8.2))       # distance (approx.) en arrière du bord d'attaque
    on_fin = g.m('GREATER_THAN', g.z, 8.35)                    # bandes sur la dérive seulement (sinon elles se croisent sous la queue)
    for off, w, col in L.get('stripes', []):
        c = g.mix(g.m('MULTIPLY', g.between(d, off, off + w), on_fin), c, H(col))
    if L.get('stars'):                                          # ORION : semis d'étoiles sur la dérive
        v = g.N.new('ShaderNodeTexVoronoi'); v.feature = 'F1'; v.inputs['Scale'].default_value = 0.035; g.K(g.pos, v.inputs['Vector'])
        st = g.m('MULTIPLY', g.m('LESS_THAN', v.outputs['Distance'], 0.1), g.m('GREATER_THAN', g.z, 9.0))
        c = g.mix(st, c, (1.0, 0.92, 0.78))
    return c


def _hull(mat, piv, L):
    """carlingue : blanc verni, ventre qui remonte vers la queue souligné d'un filet, arrière aux couleurs de la dérive"""
    if not mat or not mat.node_tree or not mat.node_tree.nodes.get('Principled BSDF'): return
    g = G(mat, piv); base = g.p.inputs['Base Color'].default_value[:]
    fus = g.m('MULTIPLY', g.m('LESS_THAN', g.m('ABSOLUTE', g.m('SUBTRACT', g.x, FUS_X * IN)), FUS_R * IN), g.m('SUBTRACT', 1.0, g.back))
    edge = g.m('ADD', g.m('MULTIPLY', g.m('MAXIMUM', g.m('SUBTRACT', g.y, 50.0), 0.0), 0.055), 4.95)   # ligne du ventre (m)
    belly = g.m('MULTIPLY', g.m('LESS_THAN', g.z, edge), fus)
    pin = g.m('MULTIPLY', g.between(g.m('SUBTRACT', g.z, edge), 0.10, 0.22), fus)
    c = g.mix(belly, tuple(base), H(L['belly']))
    c = g.mix(pin, c, H(L['pin']))
    if L.get('wrap'):
        w = g.lin(g.y, 1.0, g.z, 1.2, -1.2 * 5.6)               # frontière oblique : la couleur de queue avance sur le dos
        c = g.mix(g.m('MULTIPLY', g.between(w, 61.4, 62.2), fus), c, H(L['band']))
        c = g.mix(g.m('MULTIPLY', g.between(w, 62.45, 62.6), fus), c, H(L['pin']))
        c = g.mix(g.m('MULTIPLY', g.m('GREATER_THAN', w, 62.85), fus), c, _tail_colour(g, L))
    g.K(c, g.p.inputs['Base Color'])


def _fin(mat, piv, L):
    if not mat or not mat.node_tree or not mat.node_tree.nodes.get('Principled BSDF'): return
    g = G(mat, piv); g.K(_tail_colour(g, L), g.p.inputs['Base Color'])


def _engine(mat, piv, L, y0):
    """nacelle aux couleurs de la marque, lèvre d'entrée d'air en aluminium poli"""
    if not mat or not mat.node_tree or not mat.node_tree.nodes.get('Principled BSDF'): return
    g = G(mat, piv); lip = g.m('LESS_THAN', g.y, y0 + 0.32)
    g.K(g.mix(lip, H(L['engine']), (0.82, 0.83, 0.85)), g.p.inputs['Base Color'])
    g.K(lip, g.p.inputs['Metallic']); g.K(g.m('SUBTRACT', 0.3, g.m('MULTIPLY', lip, 0.18)), g.p.inputs['Roughness'])


def _text(body, font, size, color):
    """texte de livrée converti en maillage fin (pour épouser la carlingue)"""
    cu = bpy.data.curves.new('livrée', 'FONT'); cu.body = body; cu.size = size; cu.resolution_u = 6
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.font = bpy.data.fonts.load(font, check_existing=True)
    tmp = bpy.data.objects.new('tmp', cu); bpy.context.scene.collection.objects.link(tmp); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp); bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for _ in range(3): bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > size * 0.08], cuts=1, use_grid_fill=True)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('livrée ' + body, me); bpy.context.scene.collection.objects.link(o)
    mat = bpy.data.materials.new('peinture ' + body)
    p = mat.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*H(color), 1); p.inputs['Roughness'].default_value = 0.3
    p.inputs['Coat Weight'].default_value = 0.6
    o.data.materials.append(mat); return o


def _stick(o, piv, p_model, side, target=None, axis=(1, 0, 0)):
    """pose un texte sur la carlingue (rayon lancé de l'extérieur), puis le plaque sur sa courbure (shrinkwrap)"""
    mw = piv.matrix_world; sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    tgt = mw @ Vector(p_model)
    out = mw.to_3x3() @ (Vector(axis) * side); out.normalize()
    hit, loc, nor, _, ob, _ = sc.ray_cast(dg, tgt + out * 8, -out)
    if not hit: loc, nor = tgt, out
    if nor.dot(out) < 0: nor = -nor
    fwd = (mw.to_3x3() @ Vector((0, -1, 0))).normalized()     # nez du modèle = -y
    x = -fwd if side > 0 else fwd                              # se lit du nez vers la queue, des deux côtés
    zz = out; y = zz.cross(x).normalized(); x = y.cross(zz)
    R = Matrix((x, y, zz)).transposed().to_4x4()
    o.matrix_world = Matrix.Translation(loc + out * 0.02) @ R
    tg = target or (ob if hit else None)
    if tg is not None:
        sw = o.modifiers.new('plaqué', 'SHRINKWRAP'); sw.target = tg; sw.wrap_method = 'NEAREST_SURFACEPOINT'
        sw.wrap_mode = 'OUTSIDE_SURFACE'; sw.offset = E_OFF   # le décalage s'exprime dans le repère de la cible (pouces)
    bpy.context.view_layer.update()
    m = o.matrix_world.copy(); o.parent = piv; o.matrix_world = m


def _bbox_model(piv, objs):
    inv = piv.matrix_world.inverted(); pts = []
    for o in objs:
        mw = o.matrix_world; pts += [inv @ (mw @ v.co) for v in o.data.vertices]
    return pts


def apply(piv, objs, k, fonts):
    L = LIVERIES[k]
    mats = {m.name: m for o in objs if o.type == 'MESH' for m in o.data.materials if m}
    bpy.context.view_layer.update()
    for n in ('Red_1', '0128_White'):                                  # dérive (le mot « Airline » y est incrusté : peint pareil)
        _paint(mats.get(n), H(L['tail']), rough=0.28); _fin(mats.get(n), piv, L)
    eng = [o for o in objs if o.type == 'MESH' and any(m and m.name == 'material_70' for m in o.data.materials)]
    pts = _bbox_model(piv, eng)
    y0 = min(p.y for p in pts) * IN if pts else 0.0
    _paint(mats.get('material_70'), H(L['engine']), rough=0.3); _engine(mats.get('material_70'), piv, L, y0)
    # la peau du fuselage est « Ivory » (aussi l'habillage intérieur : faces arrière, non peintes) + la section arrière
    for n in ('Ivory', 'Color_001_1'):
        _paint(mats.get(n), (0.94, 0.94, 0.93), rough=0.28); _hull(mats.get(n), piv, L)
    bpy.context.view_layer.update()
    skin = next((o for o in objs if o.type == 'MESH' and any(m and m.name == 'Ivory' for m in o.data.materials)), None)
    for side in (1, -1):
        # grand nom au-dessus des hublots, en arrière de la porte avant ; monogramme sur la dérive
        t = _text(L['name'], fonts['name'], E_NAME, L['text'])
        _stick(t, piv, (FUS_X + side * 3.0 / IN, 27.0 / IN, 7.5 / IN), side, skin)
        f = _text(L['fin'], fonts['fin'], min(3.4, 7.5 / len(L['fin'])), L['fintext'])
        _stick(f, piv, (1.5 / IN + side * 0.3 / IN, 70.7 / IN, 12.7 / IN), side)
        if pts:                                                        # nom sur la nacelle extérieure de chaque côté
            side_pts = [p for p in pts if (p.x - FUS_X) * side > 0]
            if side_pts:
                cx = sum(p.x for p in side_pts) / len(side_pts); cy = sum(p.y for p in side_pts) / len(side_pts)
                cz = sum(p.z for p in side_pts) / len(side_pts); r = max(abs(p.x - cx) for p in side_pts)
                e = _text(L['name'], fonts['name'], 0.42, L['fintext'] if L['engine'] != '#d9dde2' else L['text'])
                _stick(e, piv, (cx + side * r, cy + 0.6 / IN, cz), side)
    return L


E_NAME = float(os.environ.get('AG_NAMESIZE', 1.55))
E_OFF = float(os.environ.get('AG_OFF', 0.6))
