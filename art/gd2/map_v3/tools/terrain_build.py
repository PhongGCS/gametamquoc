"""terrain_build.py <seamless_nopal.png> <out.png> <#base> <seed> [cracks] [slabs]
Nền = màu base + mảng loang 2 tông (bóng/sáng theo §5) vẽ quấn vòng; chi tiết (sỏi, cỏ, than) lấy từ ảnh AI đã liền mép
(điểm lệch xa màu trung vị); tuỳ chọn vết nứt / phiến đá vẽ quấn vòng; ép bảng §6. Liền mép tuyệt đối vì mọi hình quấn vòng."""
import sys, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from process_sprite import palette_from_style_guide, snap_to_palette
from proc_terrain import shade, light, hexrgb, wrap_draw
N, SS = 512, 2
src, out, base, seed, pa, pb, pc = sys.argv[1:8]
opts = sys.argv[8:]
rnd = random.Random(int(seed))
B = hexrgb(base); S = N * SS
im = Image.new("RGB", (S, S), B); d = ImageDraw.Draw(im)
for i in range(16):
    cx, cy = rnd.randrange(S), rnd.randrange(S)
    col = hexrgb(pa) if i % 2 else hexrgb(pb)
    blobs = [(cx + rnd.randint(-50, 50) * SS, cy + rnd.randint(-25, 25) * SS, rnd.randint(14, 30) * SS) for _ in range(5)]
    def patch(dx, dy, blobs=blobs, col=col):
        for bx, by, r in blobs:
            d.ellipse([bx + dx - r, by + dy - r * 0.6, bx + dx + r, by + dy + r * 0.6], fill=col)
    wrap_draw(patch, S)
crack = hexrgb(pc)
if "slabs" in opts:   # phiến đá phẳng: đa giác viền nứt mảnh, mặt sáng hơn chút
    for _ in range(6):
        cx, cy = rnd.randrange(S), rnd.randrange(S); r = rnd.randint(45, 80) * SS
        pts = [(cx + np.cos(t) * r * rnd.uniform(.75, 1), cy + np.sin(t) * r * .6 * rnd.uniform(.75, 1)) for t in np.linspace(0, 2 * np.pi, 10)[:-1] + rnd.uniform(0, .5)]
        def slab(dx, dy, pts=pts):
            p = [(x + dx, y + dy) for x, y in pts]
            d.polygon(p, fill=hexrgb(pa), outline=crack, width=2 * SS)
            d.line(p[4:8], fill=hexrgb(pb), width=4 * SS)
        wrap_draw(slab, S)
if "cracks" in opts or "slabs" in opts:
    for _ in range(5):
        x, y = rnd.randrange(S), rnd.randrange(S); pts = [(x, y)]
        for _ in range(rnd.randint(3, 6)):
            x += rnd.randint(-22, 22) * SS; y += rnd.randint(-10, 10) * SS; pts.append((x, y))
        def cr(dx, dy, pts=pts):
            d.line([(px + dx, py + dy) for px, py in pts], fill=crack, width=2 * SS)
        wrap_draw(cr, S)
im = np.asarray(im.resize((N, N), Image.LANCZOS)).astype(float)
det = np.asarray(Image.open(src).convert("RGB").resize((N, N), Image.LANCZOS)).astype(float)
med = np.median(det.reshape(-1, 3), 0)
dist = np.sqrt(((det - med) ** 2).sum(-1))
m = np.clip((dist - 22) / 25, 0, 1)
m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(1))).astype(float)[..., None] / 255
o = im * (1 - m) + det * m
_, pal = palette_from_style_guide()
o = snap_to_palette(o.clip(0, 255).astype(np.uint8), np.full((N, N), 255), pal)
Image.fromarray(o).save(out)
Image.fromarray(np.tile(o, (2, 2, 1))).save(out.replace(".png", "_2x2.png"))
a = o.astype(float)
print(out, "nối ngang %.2f dọc %.2f" % (np.abs(a[:, 0] - a[:, -1]).mean() / np.abs(np.diff(a, axis=1)).mean(), np.abs(a[0] - a[-1]).mean() / np.abs(np.diff(a, axis=0)).mean()))
