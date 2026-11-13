"""extract_fig.py base_strip.png out_strip.png out_layer.png
Dải 1024x384 có 3 hình (trước/ngang/sau). Với mỗi hình: tìm tỉ lệ + dời để thân gốc khớp nhất với hình trong ảnh kết quả
(chỉ so phần thân: da, áo lót, quần), rồi lấy phần khác làm lớp đồ, đưa ngược về toạ độ thân gốc. Lớp ra cùng khung dải gốc."""
import sys, numpy as np
from PIL import Image, ImageFilter
bp, op, outp, *clip = sys.argv[1:]
clip = clip[0] if clip else None  # helmet|armor: chỉ giữ vùng đầu / thân trên
B = np.asarray(Image.open(bp).convert('RGB')).astype(np.int16); O_img = Image.open(op).convert('RGB')
H, W, _ = B.shape
mag = lambda a: (a[..., 0] > 170) & (a[..., 2] > 170) & (a[..., 1] < 120)
bfg = ~mag(B)
cols = np.where(bfg.any(0))[0]
# tách 3 hình theo khoảng trống cột
groups, cur = [], [cols[0]]
for c in cols[1:]:
    if c - cur[-1] > 20: groups.append(cur); cur = [c]
    else: cur.append(c)
groups.append(cur)
layer = np.zeros((H, W, 4), np.uint8); M = 40
P = 220; _pad = Image.new('RGB', (O_img.width + 2 * P, O_img.height + 2 * P), (255, 0, 255)); _pad.paste(O_img, (P, P)); O_img = _pad
O = np.asarray(O_img).astype(np.int16); ofg = ~mag(O)
ocols = np.where(ofg.any(0))[0]; og, cur = [], [ocols[0]]
for c in ocols[1:]:
    if c - cur[-1] > 12: og.append(cur); cur = [c]
    else: cur.append(c)
og.append(cur); og = [g for g in og if len(g) > 25]; og.sort(key=lambda g: g[0])
if len(og) >= 5: og = [og[0], og[2], og[3]]  # Meshy đôi khi vẽ 5 hình/hàng: trước, trước, ngang, sau, sau
elif len(og) > 3: og = sorted(sorted(og, key=len, reverse=True)[:3], key=lambda g: g[0])
def search(gi, gcols, scales, rng):
    oc = og[gi]; orow = np.where(ofg[:, oc[0]:oc[-1] + 1].any(1))[0]; ocx = (oc[0] + oc[-1]) / 2; obot = orow[-1]
    x0, x1 = max(gcols[0] - M, 0), min(gcols[-1] + M, W - 1)
    rows = np.where(bfg[:, gcols[0]:gcols[-1] + 1].any(1))[0]; y0, y1 = max(rows[0] - M, 0), min(rows[-1] + M, H - 1)
    bw, bh = x1 - x0, y1 - y0; bcrop = Image.fromarray(B[y0:y1, x0:x1].astype(np.uint8)); best = None
    for sc in scales:
        tw, th = int(bw * sc), int(bh * sc)
        bs = np.asarray(bcrop.resize((tw, th), Image.BILINEAR)).astype(np.int16); bm = ~mag(bs)
        for dy in range(-rng, rng + 1, 2):
            for dx in range(-rng, rng + 1, 2):
                ox = int(ocx - tw / 2 + dx); oy = int(obot + M * sc - th + dy)
                if ox < 0 or oy < 0 or ox + tw > O_img.width or oy + th > O_img.height: continue
                reg = np.asarray(O_img.crop((ox, oy, ox + tw, oy + th))).astype(np.int16)
                v = np.median(np.abs(reg - bs).sum(2)[bm])
                if best is None or v < best[0]: best = (v, sc, ox, oy, tw, th, bs, reg)
    return best, (x0, y0, x1, y1, bw, bh)
import os
if os.environ.get('SCALE'):
    SC = float(os.environ['SCALE']); print('  scale cố định', SC)
else:
    p1 = [search(gi, g, np.arange(0.8, 1.75, 0.03), 9)[0][1] for gi, g in enumerate(groups)]
    SC = float(np.median(p1)); print('  scale hàng', round(SC, 3), [round(x, 2) for x in p1])
for gi, gcols in enumerate(groups):
    best, (x0, y0, x1, y1, bw, bh) = search(gi, gcols, np.arange(SC - 0.02, SC + 0.021, 0.01), 18)
    v, sc, ox, oy, tw, th, bs, reg = best
    d = np.abs(reg - bs).sum(2) > 110
    m = d & ~mag(reg)
    fy0 = int(M * sc); fy1 = th - int(M * sc); fh = fy1 - fy0
    if clip != 'helmet':  # món không phải mũ: không lấy gì ở vùng đầu
        m[:fy0 + int(fh * 0.40)] = False
    else:  # mũ: bỏ pixel màu da (mặt vẽ lại hơi lệch)
        r_, g_, b_ = reg[..., 0], reg[..., 1], reg[..., 2]
        skin = (r_ > 200) & (g_ > 150) & (b_ > 110) & (r_ - b_ > 40) & (r_ - b_ < 110)
        skin[:fy0 + int(fh * 0.20)] = False  # chỉ vùng mặt, không đụng chóp mũ
        m &= ~skin
    # bỏ đốm vụn: thành phần liên thông nhỏ
    from collections import deque
    hh, ww = m.shape; seen = np.zeros_like(m)
    for yy, xx in zip(*np.nonzero(m)):
        if seen[yy, xx]: continue
        q = deque([(yy, xx)]); seen[yy, xx] = True; comp = []
        while q:
            cy, cx = q.popleft(); comp.append((cy, cx))
            for ny, nx in ((cy+1,cx),(cy-1,cx),(cy,cx+1),(cy,cx-1)):
                if 0 <= ny < hh and 0 <= nx < ww and m[ny, nx] and not seen[ny, nx]: seen[ny, nx] = True; q.append((ny, nx))
        if len(comp) < 120:
            for cy, cx in comp: m[cy, cx] = False
    if clip == 'helmet':  # lấp lỗ kín trong mũ (phản sáng giống màu da đầu bên dưới)
        outside = np.zeros_like(m); q = deque()
        for yy in range(hh):
            for xx in (0, ww - 1): q.append((yy, xx))
        for xx in range(ww):
            for yy in (0, hh - 1): q.append((yy, xx))
        while q:
            cy, cx = q.popleft()
            if outside[cy, cx] or m[cy, cx]: continue
            outside[cy, cx] = True
            for ny, nx in ((cy+1,cx),(cy-1,cx),(cy,cx+1),(cy,cx-1)):
                if 0 <= ny < hh and 0 <= nx < ww and not outside[ny, nx] and not m[ny, nx]: q.append((ny, nx))
        m |= ~outside & ~mag(reg)
    if clip in ('helmet', 'armor'):  # cắt theo vùng thân (tỉ lệ theo chiều cao hình thân gốc)
        fy0 = int(M * sc); fy1 = th - int(M * sc); fh = fy1 - fy0
        lim = fy0 + int(fh * (0.43 if clip == 'helmet' else 0.74))
        m[lim:] = False
    mi = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    rgba = Image.fromarray(reg.astype(np.uint8)).convert('RGBA'); rgba.putalpha(mi)
    rgba = rgba.resize((bw, bh), Image.LANCZOS)
    layer[y0:y1, x0:x1] = np.maximum(layer[y0:y1, x0:x1], np.asarray(rgba)) if False else np.where(np.asarray(rgba)[..., 3:4] > 0, np.asarray(rgba), layer[y0:y1, x0:x1])
    print(f'  hình x{x0}: scale {sc:.2f} dời ({ox},{oy}) median {v:.0f}')
Image.fromarray(layer).save(outp)
