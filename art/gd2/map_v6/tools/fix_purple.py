"""fix_purple.py <file...> — đổi px tím Độc #5A2E8F (và hồng/tím lẻ do viền nền magenta) về nâu sẫm #6B3A22; in số px trước/sau."""
import sys
import numpy as np
from PIL import Image
BAD = [(0x5A, 0x2E, 0x8F), (0xB3, 0x6B, 0xFF), (0xF4, 0xE6, 0xFF), (0x6A, 0x25, 0x30), (0x8A, 0x13, 0x1F)]
for f in sys.argv[1:]:
    a = np.asarray(Image.open(f).convert("RGBA")).copy(); al = a[..., 3] > 0
    pur = lambda: int((np.all(a[..., :3] == BAD[0], -1) & al).sum())
    before = pur()
    m = np.zeros(al.shape, bool)
    for c in BAD[:3]:
        m |= np.all(a[..., :3] == c, -1)
    r, g, b = (a[..., i].astype(int) for i in range(3))
    m |= (r - g > 50) & (b - g > 50)          # hồng/tím viền magenta
    m &= al
    a[m, :3] = (0x6B, 0x3A, 0x22)
    Image.fromarray(a).save(f); print(f, "tím trước", before, "sau", pur(), "đổi", int(m.sum()))
