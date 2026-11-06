"""FIX56/cung/tools/greypatch.py — mảng xám (mặt sáng #5E6670/#465054/#9AA3AD...) liền lớn nhất trên giáp+mũ 1x idle#0;
tỉ lệ đen / xám.   python greypatch.py <sprites dir> [hero ...]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
S = Path(sys.argv[1]); HEROES = sys.argv[2:] or ["cung_nam", "cung_nu"]
BLK = {(0x2B, 0x2A, 0x30), (0x2B, 0x23, 0x21)}
GREY = {(0x5E, 0x66, 0x70), (0x46, 0x50, 0x54), (0x4A, 0x5A, 0x78), (0x37, 0x4C, 0x5A), (0x9A, 0xA3, 0xAD), (0x71, 0x6F, 0x7E), (0x5F, 0x63, 0x65)}
for hero in HEROES:
    helm = "helm_cung_p5" + ("_nu" if hero.endswith("_nu") else "")
    for d in ("down", "side", "up"):
        for name, ims in (("mũ", [f"{helm}_{d}.png"]), ("giáp+mũ", [f"hero_{hero}_p5_{d}.png", f"{helm}_{d}.png"])):
            c = Image.new("RGBA", (128, 128))
            for f in ims:
                c.alpha_composite(Image.open(S / f).convert("RGBA").crop((0, 0, 128, 128)))
            a = np.asarray(c); op = a[..., 3] > 0
            col = [[tuple(int(v) for v in a[y, x, :3]) for x in range(128)] for y in range(128)]
            g = np.array([[op[y, x] and col[y][x] in GREY for x in range(128)] for y in range(128)])
            b = np.array([[op[y, x] and col[y][x] in BLK for x in range(128)] for y in range(128)])
            lab, n = ndimage.label(g)
            big = int(ndimage.sum(g, lab, range(1, n + 1)).max()) if n else 0
            core = int(ndimage.binary_erosion(g).sum())   # điểm xám có đủ 4 lân cận xám = mảng phẳng
            print(f"{hero} {d} {name}: đen {b.sum()} / xám {g.sum()} ({100*g.sum()/max(b.sum()+g.sum(),1):.0f}% xám), mảng xám liền lớn nhất {big} px, lõi phẳng {core} px")
