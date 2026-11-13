"""to_rig.py <norm_name...> : đưa lớp out/norm/<name>.png (khung thân gốc+PAD) vào khung rig Nam 896x1200 → out/rigsrc/<name>.png"""
import json, sys, re
from PIL import Image
XF = json.load(open('raw/rig_xf.json')); XN = json.load(open('raw/rig_xf_nunam.json'))
for n in sys.argv[1:]:
    g, d = re.search(r'_(nam|nu)_(?:p\d_)?(down|side|up)$', n).groups()
    x = (XF if g == 'nam' else XN)[f'{g}_{d}']
    im = Image.open(f'out/norm/{n}.png').convert('RGBA')
    r = im.resize((round(im.width * x['s']), round(im.height * x['s'])), Image.LANCZOS)
    cv = Image.new('RGBA', (896, 1200), (0, 0, 0, 0)); cv.paste(r, (round(x['tx']), round(x['ty'])), r)
    cv.save(f'out/rigsrc/{n}.png')
