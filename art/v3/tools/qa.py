"""QA chặn cho sheet quái v3. python qa.py <mon_id> [...]  → work/qa/<id>.json + work/qa/<id>_contact.png (cũ | mới, 2x). Mã thoát 1 nếu có lỗi.
Kiểm: (1) cùng kích thước + bố cục hàng với sheet đang dùng, không khung rỗng; (2) lề ≥2 px, không chạm mép ô;
(3) hướng mặt (số đo xương từ Godot): đứng thẳng → hướng xuống / nghiêng phải thấy mặt (đầu lệch camera ≤100°), hông không lật (≤60°);
(4) bóng cao / rộng trong ±12% trung vị sheet cũ từng hướng; (5) ΔE màu: trung bình ΔE tới bảng màu sheet cũ ≤ 12."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from assemble import rgb2lab, old_palette, bbox, W, SPR, DIRS
MARGIN = 2
FACE_MAX = 100.0
HIPS_MAX = 60.0
SIL_TOL = 0.12
DE_MAX = 12.0

def font(s):
    try:
        return ImageFont.load_default(size=s)
    except TypeError:
        return ImageFont.load_default()

def check(mid):
    job = json.load(open(f'{W}/godot/jobs/{mid}.json'))
    meta = json.load(open(f'{W}/fr/{mid}/meta.json'))
    cw, ch = job['cell']
    rows = job['rows_spec']
    old = 'mon_' + mid
    res = {'id': mid, 'template': job.get('template'), 'fail': [], 'stats': {}}
    F = res['fail']
    pal = old_palette(old, (cw, ch))
    des = []
    for d in DIRS:
        o = np.array(Image.open(f'{SPR}/{old}_{d}.png').convert('RGBA'))
        n_ = np.array(Image.open(f'{W}/sheets/{old}_{d}.png').convert('RGBA'))
        if o.shape != n_.shape:
            F.append(f'{d}: size {n_.shape[1]}x{n_.shape[0]} != {o.shape[1]}x{o.shape[0]}')
            continue
        hs = {'old': [], 'new': []}; ws = {'old': [], 'new': []}
        for r, (row, n) in enumerate(rows):
            for f in range(o.shape[1] // cw):
                cn = n_[r * ch:(r + 1) * ch, f * cw:(f + 1) * cw]
                co = o[r * ch:(r + 1) * ch, f * cw:(f + 1) * cw]
                tag = f'{row}_{d}_{f}'
                if f >= n:
                    if cn[:, :, 3].any():
                        F.append(f'{tag}: ngoài số khung nhưng có hình')
                    continue
                a = cn[:, :, 3] > 0
                if not a.any():
                    F.append(f'{tag}: khung rỗng'); continue
                if a[:MARGIN].any() or a[-MARGIN:].any() or a[:, :MARGIN].any() or a[:, -MARGIN:].any():
                    F.append(f'{tag}: chạm lề <{MARGIN}px')
                for k, c in (('old', co), ('new', cn)):
                    b = bbox(c)
                    if b:
                        hs[k].append(b[3] - b[1] + 1); ws[k].append(b[2] - b[0] + 1)
                # màu: bỏ điểm viền tối
                px = cn[a][:, :3].astype(np.float32)
                px = px[px.sum(1) > 150]
                if len(px):
                    lab = rgb2lab(px)
                    des.append(np.sqrt(((lab[:, None] - pal[0][None]) ** 2).sum(-1)).min(1))
        for k, v in (('h', hs), ('w', ws)):
            r_ = np.median(v['new']) / np.median(v['old'])
            res['stats'][f'{d}_{k}_ratio'] = round(float(r_), 3)
            if abs(r_ - 1) > SIL_TOL:
                F.append(f'{d}: bóng {"cao" if k == "h" else "rộng"} lệch {(r_ - 1) * 100:+.0f}% (>±{SIL_TOL * 100:.0f}%)')
    de = float(np.concatenate(des).mean()) if des else 99
    res['stats']['deltaE_mean'] = round(de, 2)
    if de > DE_MAX:
        F.append(f'ΔE trung bình {de:.1f} > {DE_MAX}')
    # hướng mặt
    nface = 0
    for key, frs in meta['frames'].items():
        row, d = key.rsplit('_', 1)
        if d not in DIRS or row not in dict(rows):
            continue
        for f, fr in enumerate(frs):
            if 'head_cam' not in fr or fr.get('upright', 1) < 0.6:
                continue
            nface += 1
            if d in ('down', 'side') and fr['head_cam'] > FACE_MAX:
                F.append(f'{row}_{d}_{f}: mặt khuất (đầu lệch camera {fr["head_cam"]:.0f}°)')
            if fr['hips_dev'] > HIPS_MAX:
                F.append(f'{row}_{d}_{f}: thân lật hướng ({fr["hips_dev"]:.0f}°)')
    res['stats']['facing_frames_checked'] = nface
    res['pass'] = not F
    # ảnh soi: từng hướng cũ | mới, 2x
    blocks = []
    for d in DIRS:
        o = Image.open(f'{SPR}/{old}_{d}.png').convert('RGBA'); n_ = Image.open(f'{W}/sheets/{old}_{d}.png').convert('RGBA')
        b = Image.new('RGBA', (o.width * 2 + 12, o.height + 18), (107, 140, 115, 255))
        b.alpha_composite(o, (0, 18)); b.alpha_composite(n_, (o.width + 12, 18))
        dr = ImageDraw.Draw(b); dr.text((4, 2), f'{d}  OLD', fill=(255, 255, 255), font=font(13)); dr.text((o.width + 16, 2), f'{d}  NEW 3D', fill=(255, 230, 120), font=font(13))
        blocks.append(b.resize((b.width * 2, b.height * 2), Image.NEAREST))
    cs = Image.new('RGB', (blocks[0].width, sum(x.height for x in blocks) + 40), (60, 80, 60))
    dr = ImageDraw.Draw(cs)
    dr.text((8, 8), f"{mid}  [{res['template']}]  QA: {'PASS' if res['pass'] else 'FAIL (' + str(len(F)) + ')'}", fill=(255, 255, 255) if res['pass'] else (255, 120, 120), font=font(24))
    y = 40
    for b in blocks:
        cs.paste(b.convert('RGB'), (0, y)); y += b.height
    os.makedirs(W + '/qa', exist_ok=True)
    cs.save(f'{W}/qa/{mid}_contact.png')
    json.dump(res, open(f'{W}/qa/{mid}.json', 'w'), ensure_ascii=False, indent=1)
    return res

if __name__ == '__main__':
    bad = 0
    for mid in sys.argv[1:]:
        r = check(mid)
        bad += not r['pass']
        print(f"{mid:24s} {'PASS' if r['pass'] else 'FAIL'}  {json.dumps(r['stats'])}")
        for x in r['fail'][:15]:
            print('   -', x)
        if len(r['fail']) > 15:
            print(f'   ... +{len(r["fail"]) - 15}')
    sys.exit(1 if bad else 0)
