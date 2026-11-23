"""Ảnh tham chiếu sạch (Muse image-to-image, miễn phí) cho 1 quái người từ sheet 2D cũ — prompt CHUNG, không cần mô tả tay.
python muse_ref.py <mon_id> [front|back ...]   → work/muse/<mon_id>_<view>.png (bỏ qua nếu đã có)"""
import sys, os, json
sys.path.insert(0, '/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gear_v2')
import muse
from PIL import Image
R = '/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc'
W = R + '/art/v3/work'
SPR = R + '/client/assets/sprites'
STYLE = ("Chibi game character proportions exactly like the reference (big head, short body). Flat cel-shaded colours with soft simple "
         "shading, clean thin dark-brown outline, crisp detail, single character centred, the whole body in frame with feet visible, plain "
         "pure white background, no ground shadow, no text.")
KEEP = ("Keep the SAME face, hairstyle, headwear, clothing, armour, colours, belt and accessories exactly as in the reference sprite. "
        "Remove every weapon, bow, quiver, staff, fan, shield and held object: both hands are open and EMPTY. ")
APOSE = ("Standing in a neutral A-pose: arms straight and held away from the body at about 30 degrees, hands open, legs straight and "
         "slightly apart. ")
def src_img(mid, d):
    meta = json.load(open(SPR + '/sprites.json')).get('mon_' + mid, {})
    cw, ch = meta.get('cell', [128, 128])
    im = Image.open(f'{SPR}/mon_{mid}_{d}.png').convert('RGBA').crop((0, 0, cw, ch))
    bb = im.getbbox(); pad = 6
    im = im.crop((max(bb[0] - pad, 0), max(bb[1] - pad, 0), min(bb[2] + pad, cw), min(bb[3] + pad, ch)))
    o = Image.new('RGBA', im.size, (255, 255, 255, 255)); o.alpha_composite(im)
    k = max(1, min(10, 1024 // max(o.size)))
    p = f'{W}/muse/in_{mid}_{d}.png'
    o.convert('RGB').resize((o.width * k, o.height * k), Image.NEAREST).save(p)
    return p
def gen(mid, view):
    out = f'{W}/muse/{mid}_{view}.png'
    if os.path.exists(out):
        return
    if view == 'front':
        p = ("Clean full-body FRONT view character model reference of this exact chibi Three Kingdoms character. " + KEEP + APOSE +
             "Facing the camera straight on, eye-level orthographic view, no perspective, symmetric. " + STYLE)
        refs = [src_img(mid, 'down')]
    else:
        p = ("Clean full-body BACK view (seen from directly behind) character model reference of this exact chibi Three Kingdoms "
             "character. " + KEEP + "Same neutral A-pose as the front reference image: arms held away from the body at about 30 "
             "degrees, legs slightly apart. Eye-level orthographic view. " + STYLE)
        refs = [f'{W}/muse/{mid}_front.png', src_img(mid, 'up')]
    muse.gen(out.replace('.png', '_raw.png'), p, '1024x1536', refs)
    Image.open(out.replace('.png', '_raw.png')).convert('RGB').save(out)
    print('ok', mid, view)
if __name__ == '__main__':
    mid = sys.argv[1]
    for v in (sys.argv[2:] or ['front', 'back']):
        gen(mid, v)
