"""
Cabine d'ascenseur (Blender / Cycles) : vue de l'intérieur, face aux portes.
--seq N rend N images, des portes fermées aux portes grandes ouvertes (la lumière de l'étage entre).
La fermeture = la même séquence jouée à l'envers. Le numéro d'étage est affiché par le site (HTML).

Usage :  python blender/elevator.py -- --in <assets> --out <dossier|image.png> --seq 24
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa

a = args()
sc = reset()
J = lambda f: os.path.join(a.inp, f)

steel, _ = principled('inox brossé', (0.62, 0.6, 0.58), 0.28, 1.0)
nt = steel.node_tree; b = nt.nodes['Principled BSDF']
tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 400)
nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Detail'].default_value = 4; nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.18; mr.inputs['To Max'].default_value = 0.38
nt.links.new(nz.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
walnut, wb = principled('noyer', (0.14, 0.075, 0.04), 0.4, **{'Coat Weight': 0.3})
noise_bump(walnut, wb, scale=40, strength=0.05, color_mix=((0.09, 0.045, 0.025), (0.19, 0.1, 0.055)))
floor, fb = principled('pierre sombre', (0.03, 0.03, 0.032), 0.25, **{'Coat Weight': 0.4})
noise_bump(floor, fb, scale=6, strength=0.05, color_mix=((0.02, 0.02, 0.022), (0.05, 0.05, 0.055)))
brass, _ = principled('laiton', (0.86, 0.66, 0.38), 0.22, 1.0)
mirror, _ = principled('miroir fumé', (0.25, 0.24, 0.26), 0.05, 1.0)
black, _ = principled('noir', (0.01, 0.01, 0.012), 0.4)

# cabine : 2,0 (profondeur X) x 2,2 (largeur Y) x 2,6 (hauteur) ; portes au bout, en x = 1.0
W, D, Hc = 2.2, 2.0, 2.6
box('sol', (D, W, 0.1), (0, 0, -0.05), floor)
box('plafond', (D, W, 0.08), (0, 0, Hc + 0.04), black)
box('mur fond', (0.08, W, Hc), (-D / 2, 0, Hc / 2), mirror)
for sy in (-1, 1):
    box('paroi', (D, 0.08, Hc), (0, sy * W / 2, Hc / 2), walnut)
    box('main courante', (D - 0.3, 0.04, 0.04), (0, sy * (W / 2 - 0.08), 0.95), brass, bevel=0.012)
# plafond lumineux
box('dalle lumineuse', (1.4, 1.6, 0.02), (0, 0, Hc - 0.01), emission('dalle', (1.0, 0.92, 0.82), 6))
# façade avant : montants + linteau autour de l'ouverture (largeur 1,1 m)
OW = 1.1
for sy in (-1, 1):
    box('montant', (0.08, (W - OW) / 2, Hc), (D / 2, sy * (OW / 2 + (W - OW) / 4), Hc / 2), steel)
box('linteau', (0.08, OW, Hc - 2.15), (D / 2, 0, 2.15 + (Hc - 2.15) / 2), steel)
# boutons laiton
for k in range(6):
    cylinder('bouton', 0.022, 0.012, (D / 2 - 0.05, OW / 2 + 0.18, 1.0 + k * 0.08), brass).rotation_euler = (0, math.radians(90), 0)
# portes coulissantes (2 vantaux)
doorL = box('porte gauche', (0.04, OW / 2, 2.15), (D / 2 + 0.02, -OW / 4, 1.075), steel)
doorR = box('porte droite', (0.04, OW / 2, 2.15), (D / 2 + 0.02, OW / 4, 1.075), steel)
# derrière les portes : la lumière de l'étage (très claire, se fond avec la salle)
box('palier', (0.05, 4, 4), (D / 2 + 1.2, 0, 2), emission('palier', (1.0, 0.96, 0.9), 9))
area('lumière palier', (D / 2 + 0.6, 0, 1.5), (0, 0, 1.2), 1.2, 400, (1.0, 0.95, 0.88), size_y=2.0)
area('plafonnier', (0, 0, Hc - 0.1), (0, 0, 0), 1.2, 140, (1.0, 0.9, 0.8), size_y=1.4)
world_hdri(J('studio.exr'), 0.05)

camera((-0.55, 0.0, 1.58), (D / 2 + 2, 0, 1.45), lens=24, fstop=None)

if a.seq:
    # animation des portes : ouverture progressive (accélère puis ralentit)
    sc_ = bpy.context.scene
    os.makedirs(a.out, exist_ok=True)
    render_ = render
    def door_seq():
        n = a.seq
        for i in range(1, n + 1):
            t = (i - 1) / (n - 1); t = t * t * (3 - 2 * t)
            off = t * (OW / 2 - 0.02)
            doorL.location.y = -OW / 4 - off; doorR.location.y = OW / 4 + off
            sc_.render.filepath = os.path.join(a.out, '%03d.jpg' % i)
            bpy.ops.render.render(write_still=True)
            print('IMAGE', i, '/', n, flush=True)
    import lib
    lib.sequence = lambda a_: door_seq()
    lib.render(a)
else:
    render(a)
