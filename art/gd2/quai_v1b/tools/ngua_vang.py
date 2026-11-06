"""ngua_vang: chăn yên đỏ của Ngựa Nâu -> vàng Khăn Vàng (#E0B23A, bóng #B8862A) — tinh anh kỵ binh khăn vàng."""
import colorsys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
Q = Path(__file__).resolve().parents[1]
TAIL_UP = [(513, 548), (535, 565), (555, 610), (565, 680), (563, 760), (548, 800), (518, 842), (508, 842),
           (478, 800), (462, 760), (460, 680), (470, 610), (490, 565)]
REG = {"side": [[(280, 380), (600, 380), (600, 720), (280, 720)]],
       "down": [[(355, 430), (432, 430), (432, 670), (355, 670)], [(592, 430), (670, 430), (670, 670), (592, 670)]],
       "up": [[(370, 410), (660, 410), (660, 660), (370, 660)]]}
EXC = {"up": [TAIL_UP]}
for d in ("side", "down", "up"):
    a = np.asarray(Image.open(Q / f"work/rgba/ngua_nau_{d}.png")).copy()
    f = a[..., :3].astype(float) / 255
    mx, mn = f.max(-1), f.min(-1); sat = (mx - mn) / np.maximum(mx, 1e-6)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    hue = np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) % 360
    reg = Image.new("L", a.shape[1::-1], 0); dr = ImageDraw.Draw(reg)
    for poly in REG[d]:
        dr.polygon(poly, fill=255)
    for poly in EXC.get(d, []):
        dr.polygon(poly, fill=0)
    red = (np.asarray(reg) > 0) & (a[..., 3] > 0) & (sat > 0.55) & ((hue < 12) | (hue > 340)) & (mx > 0.35)
    # tông: giữ độ sáng tương đối
    v = mx[red]; k = np.clip((v - v.min()) / max(1e-6, v.max() - v.min()), 0, 1)
    hi, lo = np.array([0xE0, 0xB2, 0x3A]), np.array([0xA8, 0x74, 0x22])
    a[red, :3] = (lo[None] * (1 - k[:, None]) + hi[None] * k[:, None]).astype(np.uint8)
    Image.fromarray(a).save(Q / f"work/rgba/ngua_vang_{d}.png")
    print(d, "đổi", int(red.sum()), "px")
