"""Sinh server/assets/occlude.json: vùng che khuất của từng prop (cây, bụi, đá, nhà…) để server không cho quái
mọc / đứng lang thang ở chỗ bị che (docs/SPAWN_ZONE.md).

uv run --with pillow python tools/gen_occlude.py

Mỗi prop: [w, h, pad] — w, h = khung ảnh thật (bỏ viền trong suốt) ở tỉ lệ vẽ 1.0, gốc = giữa chân;
pad = khoảng chừa quanh vật (1 ô = nav_cell 32 px): cây 56 (≈1,75 ô), bụi / sậy 32 (1 ô), đá 40 (≈1,25 ô),
vật mảnh (cờ, lửa trại, đèn, cột) 24, nhà / lều / công trình 64 (2 ô). Prop thấp hơn 60 px (bờ ruộng, bao cát…) không che quái → bỏ.
"""
import glob, json, os, re
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPR = os.path.join(ROOT, 'client/assets/sprites')
OUT = os.path.join(ROOT, 'server/assets/occlude.json')

TREE = re.compile(r'tree|pine|willow|bamboo|vines|ancient|spire')
BUSH = re.compile(r'bush|reeds|fern|grass|haystack')
ROCK = re.compile(r'rock|boulder|stump|mound')
THIN = re.compile(r'^fire$|flag|banner|lantern|post|spears|censer|pillar_broken|scarecrow')
SKIP = re.compile(r'_anim$|_v$|^wall|^gate|fx_|smoke|mist|blaze|wisp|stream')

out = {}
for f in sorted(glob.glob(os.path.join(SPR, 'prop_*.png'))):
    k = os.path.basename(f)[5:-4]
    if SKIP.search(k):
        continue
    b = Image.open(f).getchannel('A').getbbox()
    if not b:
        continue
    w, h = b[2] - b[0], b[3] - b[1]
    if h < 60:
        continue
    pad = 56 if TREE.search(k) else 32 if BUSH.search(k) else 40 if ROCK.search(k) else 24 if THIN.search(k) else 64
    out[k] = [w, h, pad]
doc = ('Sinh bởi tools/gen_occlude.py — đừng sửa tay. [w, h, pad] theo ảnh prop: vùng che = '
       'x ∈ chân ± (w/2 + pad), y ∈ [chân − h + 30 − pad, chân + pad]. Tường / nhà dùng h của prop cùng tên.')
lines = [f'  {json.dumps(k)}: {json.dumps(v)}' for k, v in sorted(out.items())]
open(OUT, 'w').write('{\n"_doc": ' + json.dumps(doc, ensure_ascii=False) + ',\n"props": {\n' + ',\n'.join(lines) + '\n}\n}\n')
print(len(out), 'props →', OUT)
