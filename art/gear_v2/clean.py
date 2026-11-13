"""clean.py: làm sạch out/norm/<slot>_<cls>_<g>_p<P>_<dir>.png tại chỗ (bản gốc chép sang out/norm_raw/ lần đầu).
1) bỏ pixel lặp lại thân gốc (màu gần giống pixel thân cùng vị trí) — viền mờ của thân;
2) mũ: bỏ pixel màu da + nét tối nhỏ nằm trong vùng mặt của thân (dưới vành mũ);
3) bỏ mảng vụn < 1% mảng lớn nhất."""
import glob, os, re, shutil, numpy as np
from collections import deque
from PIL import Image
os.makedirs('out/norm_raw', exist_ok=True)
def comps(m):
    H, W = m.shape; seen = np.zeros_like(m); out = []
    for y, x in zip(*np.nonzero(m)):
        if seen[y, x]: continue
        q = deque([(y, x)]); seen[y, x] = True; c = []
        while q:
            cy, cx = q.popleft(); c.append((cy, cx))
            for ny, nx in ((cy+1,cx),(cy-1,cx),(cy,cx+1),(cy,cx-1)):
                if 0 <= ny < H and 0 <= nx < W and m[ny, nx] and not seen[ny, nx]: seen[ny, nx] = True; q.append((ny, nx))
        out.append(c)
    return out
for f in sorted(glob.glob('out/norm/*.png')):
    b = os.path.basename(f); m = re.match(r'(helmet|armor|pants|boots|gloves|belt|cape|neck|jade)_\w+_(nam|nu)_p\d_(down|side|up)\.png', b)
    if not m: continue
    if os.environ.get('ONLY') and not re.search(os.environ['ONLY'], b): continue  # chỉ làm lại vài món
    slot, g, d = m.groups(); raw = f'out/norm_raw/{b}'
    if not os.path.exists(raw): shutil.copy(f, raw)
    L = np.asarray(Image.open(raw).convert('RGBA')).astype(int).copy(); B = np.asarray(Image.open(f'out/norm/body_{g}_{d}.png').convert('RGBA')).astype(int)
    a = L[..., 3] > 0
    # pixel giải thích được bằng thân gốc lệch ±3px (màu gần pixel thân bất kỳ quanh đó) → nét thân, bỏ
    best = np.full(a.shape, 999)
    H, W = a.shape
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            Bs = np.zeros_like(B); ys, ye = max(dy, 0), H + min(dy, 0); xs, xe = max(dx, 0), W + min(dx, 0)
            Bs[ys:ye, xs:xe] = B[ys - dy:ye - dy, xs - dx:xe - dx]
            dd = np.abs(L[..., :3] - Bs[..., :3]).sum(2); dd[Bs[..., 3] == 0] = 999
            best = np.minimum(best, dd)
    a &= ~(best < 45)
    if slot == 'helmet' and d != 'up':
        r, gg, bl = L[..., 0], L[..., 1], L[..., 2]
        skin = (r > 195) & (gg > 145) & (bl > 105) & (r - bl > 35) & (r - bl < 115)
        a &= ~skin
    # bỏ nét mảnh đứng riêng: giữ phần dày (mở 5px) + viền dính nó (nở 4px)
    from PIL import ImageFilter
    mi = Image.fromarray((a * 255).astype(np.uint8))
    core = mi.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MaxFilter(9))
    a &= np.asarray(core) > 0
    if slot == 'helmet' and d != 'up':  # xoá nét tối giữa mặt (mắt, mày, mũi của thân)
        sk = (B[..., 0] > 195) & (B[..., 1] > 145) & (B[..., 2] > 105) & (B[..., 3] > 0)
        ys, xs = np.nonzero(sk[: B.shape[0] // 2])
        if len(ys):
            y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max(); hw = x1 - x0; hh = y1 - y0
            fy0, fy1 = y0 + int(hh * 0.45), y1; fx0, fx1 = x0 + int(hw * 0.22), x1 - int(hw * 0.22)
            lum = L[..., :3].sum(2) / 3
            box = np.zeros_like(a); box[fy0:fy1, fx0:fx1] = True
            a &= ~(box & (lum < 110))
    # vùng hợp lệ theo chiều cao thân gốc (tỉ lệ từ đỉnh đầu tới chân)
    by = np.nonzero(B[..., 3].any(1))[0]; top, bot = by.min(), by.max(); hh = bot - top
    ZONE = {'helmet': (-0.6, 0.47), 'armor': (0.30, 0.86), 'pants': (0.52, 1.02), 'boots': (0.72, 1.1), 'gloves': (0.36, 0.80), 'belt': (0.50, 0.78), 'cape': (0.25, 1.1), 'neck': (0.36, 0.62), 'jade': (0.50, 0.90)}
    z0, z1 = ZONE[slot]; a[: max(0, top + int(hh * z0))] = False; a[top + int(hh * z1):] = False
    cs = comps(a)
    if cs:
        big = max(len(c) for c in cs)
        for c in cs:
            if len(c) < max(40, 0.01 * big):
                for y, x in c: a[y, x] = False
    if slot == 'helmet':
        # rãnh / lỗ nhỏ khoét trong mũ (nét viền mũ trùng nét thân bị bước 1 bỏ) → lấp bằng pixel gốc; chỉ lỗ nhỏ
        # (<300px), không lấp ô mặt của mũ trụ (ảnh gốc ở đó là mặt cũ)
        from scipy import ndimage as nd
        hole = nd.binary_fill_holes(nd.binary_closing(a, iterations=2)) & ~a & (L[..., 3] > 0)
        lab, k = nd.label(hole)
        if k:
            sz = nd.sum(hole, lab, range(1, k + 1))
            a |= np.isin(lab, 1 + np.nonzero(sz < 300)[0])
    if slot == 'cape':
        # áo choàng phủ kín thân (nhất là hướng lưng): nét áo trùng chỗ nét thân bị bước 1 khoét thành rãnh trong suốt
        # → lấp lỗ kín / rãnh hẹp trong áo bằng chính pixel gốc (L = bản chưa làm sạch)
        from scipy import ndimage as nd
        a = (nd.binary_fill_holes(nd.binary_closing(a, iterations=3)) | a) & (L[..., 3] > 0)
    L[..., 3] = np.where(a, L[..., 3], 0)
    Image.fromarray(L.astype(np.uint8)).save(f)
print('xong')
