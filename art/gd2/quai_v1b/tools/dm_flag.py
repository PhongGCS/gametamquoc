"""dm_flag: xoá chữ AI trên cờ lưng (ảnh dau_muc_*_v1 rgba) -> tô màu nền cờ, viết 山 bằng font OFL LXGW WenKai TC -> *_v2"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
Q = Path(__file__).resolve().parents[1]; ART = Q.parents[1]
FONT = ART / "ui/fonts/lxgwwenkaitc/LXGWWenKaiTC-Medium.ttf"
CH = sys.argv[1] if len(sys.argv) > 1 else "山"
BOX = {"down": (664, 380, 760, 510), "up": (196, 425, 305, 540), "side": (80, 292, 168, 395)}
for d in ("down", "up", "side"):
    im = np.asarray(Image.open(Q / f"work/rgba/dau_muc_{d}_v1.png").convert("RGBA")).copy()
    r, g, b, a = [im[..., i].astype(int) for i in range(4)]
    yel = (a > 127) & (r > 170) & (g > 120) & (b < 110) & (r - b > 90)
    x0, y0, x1, y1 = BOX[d]
    box = np.zeros_like(yel); box[y0:y1, x0:x1] = True
    lab, n = ndimage.label(yel & box, structure=np.ones((3, 3)))
    sizes = ndimage.sum(yel & box, lab, range(1, n + 1))
    # nét chữ = mảng vàng nằm trọn trong khung (viền cờ chạm mép khung -> loại)
    edge = set(np.unique(np.concatenate([lab[y0, x0:x1], lab[y1 - 1, x0:x1], lab[y0:y1, x0], lab[y0:y1, x1 - 1]])))
    ring = np.isin(lab, [e for e in edge if e])
    glyph = np.isin(lab, [i + 1 for i, z in enumerate(sizes) if z > 30 and i + 1 not in edge])
    ys, xs = np.nonzero(glyph)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    hgt = max(ys.max() - ys.min(), xs.max() - xs.min())
    glyph = ndimage.binary_dilation(glyph, iterations=4) & box & ~ring & (a > 127)
    dark = box & ~yel & (a > 127) & (r + g + b < 200) & ~glyph
    bgc = np.median(im[dark][:, :3], axis=0).astype(np.uint8)
    im[glyph, :3] = bgc
    best = int(glyph.sum()); size = int(hgt * 1.0)
    pil = Image.fromarray(im); dr = ImageDraw.Draw(pil)
    col = tuple(int(v) for v in np.median(im[ring][:, :3], axis=0))
    f = ImageFont.truetype(str(FONT), size)
    dr.text((cx, cy), CH, font=f, fill=col + (255,), anchor="mm", stroke_width=max(1, size // 22), stroke_fill=col + (255,))
    pil.save(Q / f"work/rgba/dau_muc_{d}_v2.png")
    print(d, "cờ: lỗ", int(best), "chữ cũ px", int(glyph.sum()), "tâm", (cx, cy), "cỡ", size, "màu nền", bgc, "chữ", col)
