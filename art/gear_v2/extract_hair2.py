"""extract_hair2.py grid.png outdir prefix name1..name4 → lớp tóc RGBA theo ô 341x384 của lưới đầu tham chiếu raw/ref_head_<g>.png.
Mặt nạ: xám ít màu + viền tối; lấp lỗ kín trên ảnh gốc (lỗ nhỏ <600px hoặc bóng sáng ít màu); bỏ mảnh vụn.
Căn: ảnh sinh không giữ đúng lưới → mỗi ô dò cửa sổ (tỉ lệ 0.9–1.1, dời ±80px) trên cả ảnh sao cho bóng phần không phải tóc
(mặt, tai, áo) khớp nhất với ô tham chiếu, rồi cắt tóc theo cửa sổ đó."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
src, outdir, prefix, *names = sys.argv[1:]
g = 'nam' if '_nam_' in src else 'nu'
im = np.asarray(Image.open(src).convert('RGB')).astype(int)
ref = np.asarray(Image.open(f'raw/ref_head_{g}.png').convert('RGB')).astype(int)
def magenta(a): return (a[..., 0] > 200) & (a[..., 2] > 200) & (a[..., 1] < 90)
mx, mn = im.max(2), im.min(2); sat = mx - mn; mag = magenta(im)
m = (sat < 18) & (mx > 45) & (mx < 245)
m = nd.median_filter(m.astype(np.uint8), 5).astype(bool)
m = nd.binary_closing(m, iterations=2)
m |= nd.binary_dilation(m, iterations=4) & (mx < 90)
# khuyết sát mép tóc (bóng sáng xám nhạt bị lọc sót, hở ra mảng da): lấp chỗ khuyết ít màu, sáng
m |= nd.binary_closing(m, iterations=6) & (sat < 30) & (mx > 100) & ~mag
hole = nd.binary_fill_holes(m) & ~m & ~mag; lab, k = nd.label(hole)
if k:
    sz = nd.sum(hole, lab, range(1, k + 1)); ms = nd.mean(sat, lab, range(1, k + 1))
    m |= np.isin(lab, 1 + np.nonzero((sz < 600) | (ms < 40))[0])
lab, k = nd.label(m)
if k: sz = nd.sum(m, lab, range(1, k + 1)); m = np.isin(lab, 1 + np.nonzero(sz >= 300)[0])
sil = ~mag & ~nd.binary_dilation(m, iterations=6)     # bóng không phải tóc
keep = ~nd.binary_dilation(m, iterations=6)
H, W = m.shape; cw, ch = 1024 // 3, 1536 // 4
rgba = Image.fromarray(np.dstack([im, np.where(m, 255, 0)]).astype(np.uint8))
SIL = Image.fromarray(sil.astype(np.uint8) * 255); KEEP = Image.fromarray(keep.astype(np.uint8) * 255)
def win(img, x, y, w, h, size, rs=Image.NEAREST):
    return img.crop((x, y, x + w, y + h)).resize(size, rs)
TOP = 60  # px nới thêm phía trên mỗi ô xuất ra (hair_norm.py trừ lại)
q = 4  # bước dò thô
def score(rs, sc, x, y, step=2):
    w, h = round(cw * sc), round(ch * sc)
    A = np.asarray(win(SIL, x, y, w, h, (cw // step, ch // step))) > 0
    K = np.asarray(win(KEEP, x, y, w, h, (cw // step, ch // step))) > 0
    R = rs[::step, ::step][:A.shape[0], :A.shape[1]]
    return ((A & R) & K).sum() / max(1, ((A | R) & K).sum())
def search(rs, c, r, scs, dys, dxs, step):
    best = (-1,)
    for sc in scs:
        w, h = round(cw * sc), round(ch * sc); bx, by = c * cw + (cw - w) // 2, r * ch + (ch - h) // 2
        for dy in dys:
            for dx in dxs:
                v = score(rs, sc, bx + dx, by + dy, step)
                if v > best[0]: best = (v, sc, dx, dy)
    return best
for r, n in enumerate(names):
    res = {}
    for c, d in enumerate(['down', 'side', 'up']):
        rs = ~magenta(ref[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw])
        b = search(rs, c, r, np.arange(0.90, 1.101, 0.04), range(-80, 81, q), range(-40, 41, q), 2)
        b = search(rs, c, r, np.arange(b[1] - 0.03, b[1] + 0.031, 0.01), range(b[3] - 4, b[3] + 5), range(b[2] - 4, b[2] + 5), 1)
        res[c] = (rs, b)
    good = [b for _, b in res.values() if b[0] >= 0.9] or [b for _, b in res.values()]
    msc = float(np.median([b[1] for b in good])); mdy = int(np.median([b[3] for b in good]))
    for c, d in enumerate(['down', 'side', 'up']):
        rs, b = res[c]
        if b[0] < 0.9 or abs(b[3] - mdy) > 12 or abs(b[1] - msc) > 0.04:   # khớp kém → bám độ dời/tỉ lệ của hàng
            b = search(rs, c, r, [msc], range(mdy - 8, mdy + 9), range(-40, 41, 1), 1)
        v, sc, dx, dy = b; w, h = round(cw * sc), round(ch * sc)
        x, y = c * cw + (cw - w) // 2 + dx, r * ch + (ch - h) // 2 + dy
        # nới khung lên trên TOP px (theo ô tham chiếu): búi tóc nhô cao hơn ô → không bị cắt phẳng đỉnh
        th = round(TOP * sc)
        cell = win(rgba, x, y - th, w, h + th, (cw, ch + TOP), Image.LANCZOS)
        if n.endswith('+'):   # phụ kiện khác màu (khăn): thêm pixel khác đầu tham chiếu đã căn, vùng trên vai
            A = np.array(cell); src_rgb = np.asarray(win(Image.fromarray(im.astype(np.uint8)), x, y, w, h, (cw, ch), Image.LANCZOS)).astype(int)
            R = ref[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw]; best = np.full((ch, cw), 999)
            for ddy in range(-3, 4):
                for ddx in range(-3, 4): best = np.minimum(best, np.abs(src_rgb - np.roll(R, (ddy, ddx), (0, 1))).sum(2))
            add = (best > 70) & ~magenta(src_rgb); add[int(ch * 0.62):] = False
            add = nd.binary_opening(add, iterations=2); add = nd.binary_fill_holes(add | (A[..., 3] > 127)) & ~magenta(src_rgb)
            A[..., :3][add] = src_rgb[add]; A[..., 3][add] = 255; cell = Image.fromarray(A)
        cell.save(f'{outdir}/{prefix}_{n.rstrip("+")}_{d}.png')
        print(n, d, 'iou %.3f sc %.2f off %d,%d' % (v, sc, dx, dy))
print('ok', src)
