"""
Embarquement · l'intérieur de la passerelle télescopique, de la porte A10 jusqu'à la porte de l'avion.
Couloir aux sections télescopiques, moquette bleu nuit avec filet doré, bandeaux vitrés sur le tarmac,
réglettes au plafond ; au bout, la porte ouverte de l'avion et la lumière chaude de la cabine.

Usage :  python blender/jetbridge.py -- --in <assets> --out <dossier> [--w --h --samples --seq]
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa

a = args()
sc = reset()
J = lambda f: os.path.join(a.inp, f)

L, W, H = 19.0, 2.5, 2.45          # longueur, largeur, hauteur intérieures
carpet, cb = principled('moquette', (0.03, 0.05, 0.13), 0.9)
noise_bump(carpet, cb, scale=300, strength=0.2, detail=2)
panel, _ = principled('panneau', (0.78, 0.79, 0.8), 0.45, 0.1)
rib, _ = principled('nervure', (0.55, 0.56, 0.58), 0.35, 0.7)
glass, _ = principled('vitrage', (0.85, 0.9, 0.95), 0.03, **{'Transmission Weight': 1.0, 'IOR': 1.45})
pearl, _ = principled('fuselage', (0.9, 0.89, 0.86), 0.25, **{'Coat Weight': 1.0})
seal, _ = principled('joint', (0.05, 0.05, 0.06), 0.6)
gold = emission('filet or', (1.0, 0.75, 0.35), 2.5)
led = emission('réglette', (1.0, 0.96, 0.9), 9.0)
cabin = emission('cabine', (1.0, 0.86, 0.66), 6.0)

# sections télescopiques : chaque tronçon un peu plus étroit que le précédent
for k, (x0, x1) in enumerate(((0, 7), (7, 13.5), (13.5, L))):
    s = 1 - k * 0.035; w, h = W * s, H * s; cx = (x0 + x1) / 2; ln = x1 - x0
    box('sol', (ln, w, 0.05), (cx, 0, -0.025), carpet)
    box('plafond', (ln, w, 0.05), (cx, 0, h + 0.025), panel)
    for sy in (-1, 1):
        box('mur bas', (ln, 0.05, h * 0.42), (cx, sy * w / 2, h * 0.21), panel)
        box('vitrage', (ln, 0.03, h * 0.3), (cx, sy * w / 2, h * 0.57), glass)
        box('mur haut', (ln, 0.05, h * 0.28), (cx, sy * w / 2, h * 0.86), panel)
        box('main courante', (ln, 0.06, 0.05), (cx, sy * (w / 2 - 0.06), 0.95), rib)
    box('filet doré', (ln, 0.04, 0.006), (cx, 0, 0.003), gold)
    for x in range(int(x0) + 1, int(x1), 2):
        box('réglette', (0.9, 0.12, 0.02), (x, 0, h - 0.01), led)
    # jointure entre deux tronçons
    box('cadre tronçon', (0.12, w + 0.1, 0.12), (x0, 0, h), rib);
    for sy in (-1, 1): box('cadre tronçon', (0.12, 0.12, h), (x0, sy * w / 2, h / 2), rib)

# bout de la passerelle : la carlingue et la porte ouverte
FX = L + 0.05
box('fuselage', (0.2, 6, 4), (FX + 0.1, 0, 1.4), pearl)
for sy in (-1, 1): box('soufflet', (0.3, 0.35, H), (L - 0.1, sy * (W / 2 - 0.17), H / 2), seal)
box('soufflet haut', (0.3, W, 0.3), (L - 0.1, 0, H - 0.15), seal)
DW, DH = 1.05, 1.95
# ouverture : on évide la carlingue par deux montants et un linteau autour de la porte
box('montant g', (0.25, 0.25, DH), (FX + 0.1, -DW / 2 - 0.12, DH / 2), pearl, bevel=0.06)
box('montant d', (0.25, 0.25, DH), (FX + 0.1, DW / 2 + 0.12, DH / 2), pearl, bevel=0.06)
bpy.data.objects['fuselage'].hide_render = True
for sy in (-1, 1):
    box('carlingue', (0.2, 2.4, 4), (FX + 0.1, sy * (DW / 2 + 1.45), 1.4), pearl)
box('linteau', (0.2, DW + 0.5, 2.2), (FX + 0.1, 0, DH + 1.1), pearl)
box('cabine sol', (4, 3, 0.05), (FX + 2.2, 0, -0.02), principled('sol cabine', (0.35, 0.3, 0.26), 0.6)[0])
box('cabine fond', (0.1, 3, 2.4), (FX + 2.6, 0, 1.2), principled('mur cabine', (0.92, 0.9, 0.86), 0.5)[0])
area('lumière cabine', (FX + 1.4, 0, 2.2), (FX + 1.4, 0, 0), 1.6, 260, (1.0, 0.86, 0.66))
box('bandeau cabine', (0.02, 1.6, 0.06), (FX + 2.54, 0, 2.0), cabin)
t = text('WELCOME ABOARD', J('Inter-SemiBold.otf'), 0.12, (FX + 2.53, 0, 1.55), emission('lettrage', (0.95, 0.8, 0.5), 3.0), extrude=0.002, align='CENTER')
t.rotation_euler = (math.radians(90), 0, math.radians(90))

world_hdri(J('sky.exr'), 0.7)
sun = C.lights.new('soleil', 'SUN'); sun.energy = 2.5; sun.angle = math.radians(2)
so = link(C.objects.new('soleil', sun)); so.rotation_euler = (math.radians(50), 0, math.radians(30))
box('tarmac', (200, 200, 0.1), (0, 0, -3.5), principled('tarmac', (0.15, 0.15, 0.16), 0.85)[0])

camera((L - 3.2, 0, 1.62), (L + 3, 0, 1.2), lens=24, fstop=5.6, focus=(FX, 0, 1.2))
os.makedirs(a.out, exist_ok=True)
render(a, start=(0.6, 0.0, 1.66), start_target=(10, 0, 1.45))
