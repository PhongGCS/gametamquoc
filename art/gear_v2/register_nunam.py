"""register.py: tìm phép (scale, tx, ty) đưa khung out/norm (thân gốc + PAD) vào khung ảnh rig v1 896x1200,
ghi raw/rig_xf_nunam.json; xuất ảnh kiểm raw/_reg2.png."""
import json, numpy as np
from PIL import Image
RIG = {('nam', 'down'): 'chien_nam_down_rig_v1', ('nam', 'side'): 'chien_nam_side_rig_v1', ('nam', 'up'): 'chien_nam_up_rig_v1',
       ('nu', 'down'): 'chien_nam_down_rig_v1', ('nu', 'side'): 'chien_nam_side_rig_v1', ('nu', 'up'): 'chien_nam_up_rig_v1'}
def mask(im, thr=127): return np.asarray(im.convert('RGBA'))[..., 3] > thr
def place(im, s, tx, ty, size=(896, 1200)):
    r = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.BILINEAR)
    cv = Image.new('RGBA', size, (0, 0, 0, 0)); cv.paste(r, (round(tx), round(ty)), r); return cv
XF = {}; tiles = []
for (g, d), rn in RIG.items():
    rig = Image.open(f'../buoc2/work/rgba/{rn}.png').convert('RGBA'); R = mask(rig)
    body = Image.open(f'out/norm/body_{g}_{d}.png').convert('RGBA'); Bm = mask(body)
    # khởi đầu: khớp chiều cao + đáy chân + tâm ngang
    ry, rx = np.nonzero(R); by, bx = np.nonzero(Bm)
    s0 = (ry.max() - ry.min()) / (by.max() - by.min())
    best = None
    for s in np.arange(s0 * 0.88, s0 * 1.12, s0 * 0.01):
        bw = body.resize((max(1, round(body.width * s)), max(1, round(body.height * s))), Image.BILINEAR); M = mask(bw)
        yy, xx = np.nonzero(M)
        tx0 = (rx.min() + rx.max()) / 2 - (xx.min() + xx.max()) / 2; ty0 = ry.max() - yy.max()
        for dy in range(-24, 25, 4):
            for dx in range(-24, 25, 4):
                tx, ty = tx0 + dx, ty0 + dy
                cv = np.zeros_like(R); x0, y0 = int(tx), int(ty)
                ys2, xs2 = yy + y0, xx + x0; ok = (ys2 >= 0) & (ys2 < R.shape[0]) & (xs2 >= 0) & (xs2 < R.shape[1])
                cv[ys2[ok], xs2[ok]] = True
                iou = (cv & R).sum() / (cv | R).sum()
                if best is None or iou > best[0]: best = (iou, float(s), float(tx), float(ty))
    XF[f'{g}_{d}'] = {'s': best[1], 'tx': best[2], 'ty': best[3], 'iou': round(best[0], 3), 'rig': rn}
    print(g, d, 'IoU', round(best[0], 3), 's', round(best[1], 3))
    ov = Image.alpha_composite(Image.new('RGBA', rig.size, (255, 0, 255, 255)), rig)
    ov = Image.blend(ov, Image.alpha_composite(Image.new('RGBA', rig.size, (255, 0, 255, 255)), place(body, best[1], best[2], best[3])), 0.5)
    tiles.append(ov.resize((224, 300)))
json.dump(XF, open('raw/rig_xf_nunam.json', 'w'), indent=1)
cv = Image.new('RGB', (224 * 6, 300)); [cv.paste(t.convert('RGB'), (i * 224, 0)) for i, t in enumerate(tiles)]; cv.save('raw/_reg2.png')
