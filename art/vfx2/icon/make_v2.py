"""art/vfx2/icon/make_v2.py — icon kỹ năng v2 (12 chiêu + m_basic, k_basic) từ tờ Meshy 3×2 nền magenta.
Dùng lại hàm của art/icons/make_icons.py (đĩa nguyên tố, viền ngoài, ép bảng màu), thêm màu hệ mới vào bảng.
  uv run -q --python 3.12 --with pillow --with numpy --with scipy python art/vfx2/icon/make_v2.py
"""
import colorsys, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "icons"))
import make_icons as M  # noqa: E402
from process_sprite import add_outer_outline, remove_background  # noqa: E402

M.EL["Băng"] = ("#FFFFFF", "#8FD3FF", "#3A6EA5")
M.EL["Lục"] = ("#F0FFE0", "#7EE07E", "#3E8E4E")
NEW = ["#FFF1B0", "#FF7A2A", "#B8321A", "#FFFFFF", "#8FD3FF", "#3A6EA5", "#F0FFE0", "#7EE07E", "#3E8E4E", "#E8C547"]
extra = []
for h in NEW:
    rgb = M.hexrgb(h); extra.append(rgb)
    r, g, b = (c / 255 for c in rgb)
    hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
    extra.append(tuple(round(c * 255) for c in colorsys.hls_to_rgb(hh, min(1, ll + (1 - ll) * 0.35), ss)))
    extra.append(tuple(round(c * 255) for c in colorsys.hls_to_rgb(hh, ll * 0.75, ss)))
# bỏ tím/hồng khỏi bảng để không lẫn #5A2E8F / #B36BFF
pal = [tuple(p) for p in M.PAL]
def purple(p):
    h, l, s = colorsys.rgb_to_hls(*(c / 255 for c in p))
    return 0.70 < h < 0.95 and s > 0.25 and 0.1 < l < 0.9
M.PAL = np.array(sorted({p for p in pal if not purple(p)} | set(extra)), dtype=np.float64)

RAW = HERE / "raw"
def cell(sheet, c, r):
    im = Image.open(RAW / sheet).convert("RGB")
    W, H = im.size
    return im.crop((c * W // 3, r * H // 2, (c + 1) * W // 3, (r + 1) * H // 2))

def cut(im):
    rgb, fg, _ = remove_background(im)
    lab, n = ndimage.label(fg)
    if n > 1:
        sizes = ndimage.sum(fg, lab, range(1, n + 1))
        edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
        for k in edge:
            if sizes[k - 1] < 0.2 * sizes.max():
                fg[lab == k] = False
        # bỏ vụn rất nhỏ (hạt lửa lẻ) — mờ ở 48 px
        for k in range(1, n + 1):
            if sizes[k - 1] < 40:
                fg[lab == k] = False
    ys, xs = np.nonzero(fg)
    rgba = np.dstack([rgb, (fg * 255).astype(np.uint8)])
    return rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

# id -> (tờ, cột, hàng, hệ)
SK = {
    "c_1": ("chien_v1.png", 1, 1, "Lửa"), "c_2": ("chien_v1.png", 1, 0, "Lửa"),
    "c_3": ("chien_v1.png", 2, 1, "Lửa"), "c_4": ("chien_v1.png", 0, 1, "Lửa"),
    "m_basic": ("muu_v1.png", 1, 1, "Băng"), "m_1": ("muu_v1.png", 0, 0, "Băng"), "m_2": ("muu_v1.png", 1, 0, "Băng"),
    "m_3": ("muu_v1.png", 2, 0, "Băng"), "m_4": ("muu_v1.png", 0, 1, "Băng"),
    "k_basic": ("cung_v1.png", 1, 1, "Lục"), "k_1": ("cung_v1.png", 0, 0, "Lục"), "k_2": ("cung_v2.png", 1, 0, "Lục"),
    "k_3": ("cung_v2.png", 1, 1, "Lục"), "k_4": ("cung_v1.png", 0, 1, "Lục"),
}
OVR = {}  # id -> (tờ, c, r) ghi đè khi vẽ lại
if len(sys.argv) > 1:
    for a in sys.argv[1:]:
        k, v = a.split("=")
        s, c, r = v.split(",")
        OVR[k] = (s, int(c), int(r))

def place_round(obj, size2x=192, rfit=76, boxfit=136):
    """thu vừa theo BÁN KÍNH (điểm đặc xa tâm nhất) để hình chéo không đè vành đĩa."""
    h, w = obj.shape[:2]
    ys, xs = np.nonzero(obj[..., 3] > 128)
    rmax = np.sqrt((ys - h / 2) ** 2 + (xs - w / 2) ** 2).max()
    s = min(rfit / rmax, boxfit / h, boxfit / w)
    return M.place(obj, size2x, max(h, w) * s)

def main():
    out = HERE / "out"; out.mkdir(exist_ok=True)
    for sid, (sh, c, r, el) in SK.items():
        if sid in OVR:
            sh, c, r = OVR[sid]
        obj = cut(cell(sh, c, r))
        sym = add_outer_outline(place_round(obj), 3)
        c2, c1 = M.finish(M.over(M.disc(192, el), sym), 96)
        Image.fromarray(c2, "RGBA").save(out / f"skill_{sid}@2x.png")
        Image.fromarray(c1, "RGBA").save(out / f"skill_{sid}.png")
    print(len(SK), "icons")

if __name__ == "__main__":
    main()
