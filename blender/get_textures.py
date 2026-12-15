"""Télécharge les textures PBR (Poly Haven, CC0) utilisées par les rendus : couleur, normale (OpenGL), rugosité, en 2k.
usage : python3 blender/get_textures.py <dossier>"""
import json, os, sys, urllib.request
IDS = ['american_walnut_veneer', 'wool_boucle', 'poly_wool_herringbone', 'leather_white', 'asphalt_02',
       'box_profile_metal_sheet', 'brushed_concrete', 'fabric_pattern_07',
       # hall et tarmac
       'granite_tile', 'marble_01', 'large_grey_tiles', 'clean_asphalt', 'asphalt_floor', 'concrete_floor_02', 'concrete_tiles',
       'grey_plaster_02', 'metal_plate', 'brown_leather',
       # style BER : noyer européen (murs, encadrements de portes)
       'european_walnut_veneer_04']
HDRI = ['kloofendal_48d_partly_cloudy_puresky']
UA = {'User-Agent': 'Mozilla/5.0 (render-pipeline)'}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA))
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for i in IDS:
    files = json.load(get(f'https://api.polyhaven.com/files/{i}'))
    for key, suf in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('Rough', 'rough')):
        if key not in files: print('manque', i, key); continue
        url = files[key]['2k']['jpg']['url']; dst = os.path.join(out, f'{i}_{suf}.jpg')
        if not os.path.exists(dst): open(dst, 'wb').write(get(url).read())
    print('ok', i)
for i in HDRI:
    files = json.load(get(f'https://api.polyhaven.com/files/{i}'))
    url = files['hdri']['4k']['hdr']['url']; dst = os.path.join(out, f'{i}_4k.hdr')
    if not os.path.exists(dst): open(dst, 'wb').write(get(url).read())
    print('ok', i)
