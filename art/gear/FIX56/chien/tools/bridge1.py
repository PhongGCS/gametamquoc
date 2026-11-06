"""FIX56/chien/tools/bridge1.py <sheet.png> <hair_shared.png> [cell=128] — ghép giáp+tóc chung còn điểm lẻ (alpha>40, 8-liên thông)
-> thêm 1 điểm viền #2A1A12 vào sheet giáp, kề cả điểm lẻ lẫn thân (như đợt 2 làm tay ở nữ P5 side 175,712). In vị trí."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
sp, hp = sys.argv[1:3]; C = int(sys.argv[3]) if len(sys.argv) > 3 else 128
sh = np.asarray(Image.open(sp).convert("RGBA")).copy(); hr = Image.open(hp).convert("RGBA")
for it in range(3):
    comp = Image.fromarray(sh); comp.alpha_composite(hr); comp = np.asarray(comp)
    added = []
    for r in range(sh.shape[0] // C):
        for f in range(sh.shape[1] // C):
            sl = (slice(r * C, r * C + C), slice(f * C, f * C + C))
            a = comp[sl][..., 3] > 40
            lab, k = ndimage.label(a, structure=np.ones((3, 3)))
            if k < 2:
                continue
            sz = ndimage.sum(a, lab, range(1, k + 1)); big = lab == 1 + sz.argmax()
            for j in range(k):
                if j == sz.argmax():
                    continue
                lone = lab == j + 1
                cand = ndimage.binary_dilation(lone, np.ones((3, 3))) & ndimage.binary_dilation(big, np.ones((3, 3))) & ~a
                ys, xs = np.nonzero(cand)
                if len(ys):
                    y, x = ys[0] + r * C, xs[0] + f * C
                    sh[y, x] = (0x2A, 0x1A, 0x12, 255); added.append((x, y))
    print("thêm điểm viền:", added)
    if not added:
        break
Image.fromarray(sh).save(sp)
