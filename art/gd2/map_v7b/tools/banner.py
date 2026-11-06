"""banner.py (chép từ map_v3, đổi bảng V + đường dẫn) — 1 rig cờ chư hầu (từ prop_banner@2x vải trắng) -> 5 màu + chữ phồn thể + dải 4 frame vải bay.
Xuất sprites/prop_banner_<họ>.png (frame 0, ô 256) và prop_banner_<họ>_anim.png (1024×256)."""
import sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from process_sprite import resize_premult, sharpen_alpha, snap_to_palette, palette_from_style_guide
from proc_terrain import hexrgb, shade
FONT = str(Path(__file__).resolve().parents[3] / "ui/fonts/lxgwwenkaitc/LXGWWenKaiTC-Medium.ttf")
V = {  # mã: (vải, viền vải, mực, chữ) — cờ Ngụy vùng 7: vải ĐEN / lam đen, KHÔNG tím
    "dingjun_banner_wei": ("#2B2A30", "#1F4E5F", "#EFE8D8", "魏"),
    "dingjun_banner_xiahou": ("#2B2A30", "#1F4E5F", "#E8C547", "夏侯"),
    "hanzhong_banner_wei": ("#1F4E5F", "#2B2A30", "#E8C547", "魏"),
}
src = np.asarray(Image.open(str(Path(__file__).resolve().parents[2] / "map_v3/work/prop_banner_blank@2x.png")).convert("RGBA")).copy()
rgb = src[..., :3]
def eq(h): return np.all(rgb == np.array(hexrgb(h)), -1)
cloth = eq("#FFECCC"); cloth_sh = eq("#F7EAC6")
trim = eq("#D9433A") | eq("#B8322A") | eq("#992B34")
lab, n = ndimage.label(cloth); big = np.argmax(ndimage.sum(cloth, lab, range(1, n + 1))) + 1
ys, xs = np.nonzero(lab == big); cx0, cx1, cy0, cy1 = xs.min(), xs.max(), ys.min(), ys.max()
ty, tx = np.nonzero(trim); wave_y0, wave_y1 = cy0 - 6, ty.max() + 2      # vùng vải + đuôi
wx0, wx1 = tx.min() - 6, tx.max() + 6
_, pal = palette_from_style_guide()
for code, (c, t, ink, txt) in V.items():
    a = src.copy()
    a[cloth, :3] = hexrgb(c); a[cloth_sh, :3] = shade(hexrgb(c), 0.88, 0); a[trim, :3] = hexrgb(t)
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    w, h = cx1 - cx0, cy1 - cy0
    k = len(txt); fs = int(min(w * 0.78, h * 0.8 / k))
    f = ImageFont.truetype(FONT, fs)
    tot = k * fs * 1.05; y = cy0 + (h - tot) / 2
    for ch in txt:
        bb = d.textbbox((0, 0), ch, font=f)
        d.text((cx0 + (w - (bb[2] - bb[0])) / 2 - bb[0], y - bb[1] + (fs - (bb[3] - bb[1])) / 2), ch, font=f, fill=hexrgb(ink))
        y += fs * 1.05
    base = np.asarray(im)
    frames = []
    for fi in range(4):
        fr = base.copy()
        blk = base[wave_y0:wave_y1, wx0:wx1]
        out = np.zeros_like(blk)
        H = blk.shape[0]
        for yy in range(H):
            amp = 7 * (yy / H) ** 1.3
            s = amp * math.sin(2 * math.pi * fi / 4 + yy / H * 2.4 * math.pi)
            sh = int(round(s)); out[yy] = np.roll(blk[yy], sh, 0)
            if sh > 0: out[yy, :sh] = 0
            elif sh < 0: out[yy, sh:] = 0
        fr[wave_y0:wave_y1, wx0:wx1] = out
        one = sharpen_alpha(resize_premult(fr, (256, 256)), gain=1.6)
        one = np.dstack([snap_to_palette(one[..., :3], one[..., 3], pal), one[..., 3]])
        frames.append(one)
    Image.fromarray(frames[0]).save(f"sprites/prop_{code}.png")
    Image.fromarray(np.concatenate(frames, 1)).save(f"sprites/prop_{code}_anim.png")
    print(code, txt, "vải", (cx0, cy0, cx1, cy1))
