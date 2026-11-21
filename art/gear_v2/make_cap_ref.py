"""make_cap_ref.py → raw/ref_cap_muu.png: ảnh tham chiếu dáng Mũ Nho cho Muse image-to-image (muse_helmets_v2.txt cột 3).
Ba bóng đen (trước / nghiêng quay phải / lưng) = vùng tóc mọc trên đầu trọc nam (out/norm/body_nam_*):
trước = trên chân tóc trán, hai bên dừng TRÊN tai; nghiêng = trán → ngang trên tai → sau tai xuống gáy; lưng = cả gáy tới cổ.
Muse vẽ mũ đúng bóng này thì mũ lộ trán / má / tai mà vẫn kín gáy (chỉ dùng chữ thì Muse luôn vẽ mũ trùm tai như mũ trùm đầu)."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd


def geo(d):
    b = np.asarray(Image.open(f'out/norm/body_nam_{d}.png'))[..., 3] > 0
    ys = np.nonzero(b.any(1))[0]; t = ys[0]; H = ys[-1] - t; w = b.sum(1)
    lo, hi = t + int(H * .25), t + int(H * .55)
    hh = lo + int(np.argmin(w[lo:hi])) - t
    cols = np.nonzero(b[t + int(hh * .15):t + int(hh * .40)].any(0))[0]
    return b, t, hh, cols[0], cols[-1]


panels = []
for d in ('down', 'side', 'up'):
    b, t, hh, x0, x1 = geo(d)
    head = b.copy(); head[t + hh:] = False; head = nd.binary_fill_holes(head)
    Y, X = np.mgrid[:b.shape[0], :b.shape[1]]; sw = x1 - x0; cx = (x0 + x1) / 2
    if d == 'down':
        u = np.clip(np.abs(X - cx) / (sw / 2), 0, 1)
        m = head & (Y < t + hh * (0.36 + 0.16 * u ** 2)) & (X >= x0) & (X <= x1)
    elif d == 'side':
        u = (X - x0) / sw
        edge = np.where(u > 0.55, t + hh * (0.36 + 0.10 * (1 - (u - 0.55) / 0.45)),
                        np.where(u > 0.30, t + hh * 0.46, t + hh * (0.46 + 0.54 * np.clip((0.30 - u) / 0.30, 0, 1) ** 0.7)))
        m = head & (Y < edge)
    else:
        m = head & (X >= x0) & (X <= x1)
    m = nd.binary_dilation(nd.binary_opening(m, iterations=4), iterations=int(sw * 0.06))
    ys, xs = np.nonzero(m)
    panels.append(m[t - int(sw * 0.06):ys.max() + 1, xs.min():xs.max() + 1])
H = max(p.shape[0] for p in panels); pad = 60
cv = Image.new('RGB', (sum(p.shape[1] for p in panels) + pad * 4, H + 2 * pad), (255, 0, 255)); x = pad
for p in panels:
    al = Image.fromarray((p * 255).astype(np.uint8)); inner = Image.fromarray((nd.binary_erosion(p, iterations=5) * 255).astype(np.uint8))
    cv.paste(Image.new('RGB', al.size, (70, 40, 30)), (x, pad), al); cv.paste(Image.new('RGB', al.size, (30, 30, 30)), (x, pad), inner)
    x += p.shape[1] + pad
cv = cv.resize((1400, int(1400 * cv.height / cv.width)))
out = Image.new('RGB', (1536, 1024), (255, 0, 255)); out.paste(cv, (68, (1024 - cv.height) // 2))
out.save('raw/ref_cap_muu.png')
print('raw/ref_cap_muu.png')
