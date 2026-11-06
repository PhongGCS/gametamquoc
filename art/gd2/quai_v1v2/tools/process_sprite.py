"""
art/tools/process_sprite.py — hậu kỳ ảnh AI (nền magenta) thành sprite game.

Chạy (cần pillow, numpy, scipy):
  uv run --python 3.12 --with pillow --with numpy --with scipy \
    python art/tools/process_sprite.py <raw.png> <out_1x.png> \
      --cell 128x128 --fit 0x96 [--pivot-bottom 8] [--outline 3] [--no-palette]

Các bước:
  1. Ước lượng màu nền = trung vị viền ảnh (Meshy không trả đúng #FF00FF tuyệt đối).
  2. Nền = vùng loang từ mép có màu gần nền + mọi vùng kín rất gần màu nền
     (khe giữa tay và cán vũ khí, giữa chân...). Không xoá hồng nhạt (hoa đào).
  3. Khử viền hồng: điểm ảnh sát nền còn ám magenta -> đổi về viền #2A1A12.
  4. Cắt sát, thu nhỏ (Lanczos, alpha premultiplied) về bản @2x.
  5. Thêm viền ngoài #2A1A12 để viền đạt 3 px ở 1x (6 px ở @2x) — STYLE_GUIDE §4.
  6. Ép màu về bảng STYLE_GUIDE §6 (+ tông bóng và highlight theo §5).
  7. Đặt vào ô: pivot = giữa chân (trọng tâm 4% hàng dưới cùng), cách đáy N px.
  8. Bản 1x = thu nhỏ bản @2x một nửa (Lanczos).

--fit WxH: giới hạn kích thước vật thể ở 1x (0 = không giới hạn chiều đó).
"""

import argparse
import colorsys
import re
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

OUTLINE = (0x2A, 0x1A, 0x12)
STYLE_GUIDE = Path(__file__).resolve().parents[2] / "docs" / "STYLE_GUIDE.md"


# ---------- bảng màu ----------

def palette_from_style_guide():
    """Mọi mã hex trong §6 STYLE_GUIDE, cộng tông bóng và highlight suy ra theo §5."""
    text = STYLE_GUIDE.read_text(encoding="utf-8")
    sec = text.split("## 6.")[1].split("## 7.")[0]
    base = sorted({h.upper() for h in re.findall(r"#([0-9A-Fa-f]{6})", sec)})
    cols = []
    for h in base:
        rgb = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
        cols.append(rgb)
        r, g, b = (c / 255 for c in rgb)
        hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
        # Bóng: xoay hue ~15° về phía đỏ/tím (giảm hue, vòng qua 360 -> tím), giảm sáng 25%.
        sh = colorsys.hls_to_rgb((hh - 15 / 360) % 1, ll * 0.75, ss)
        cols.append(tuple(round(c * 255) for c in sh))
        # Highlight nhỏ: sáng hơn 18%.
        hl = colorsys.hls_to_rgb(hh, min(1, ll + (1 - ll) * 0.35), ss)
        cols.append(tuple(round(c * 255) for c in hl))
    return base, np.array(sorted(set(cols)), dtype=np.float64)


def srgb_to_lab(rgb):
    c = rgb / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def snap_to_palette(rgb, alpha, pal):
    out = rgb.copy()
    m = alpha > 0
    px = rgb[m].astype(np.float64)
    lab_px, lab_pal = srgb_to_lab(px), srgb_to_lab(pal)
    idx = np.empty(len(px), dtype=int)
    for s in range(0, len(px), 20000):
        d = ((lab_px[s:s + 20000, None, :] - lab_pal[None]) ** 2).sum(-1)
        idx[s:s + 20000] = d.argmin(1)
    out[m] = pal[idx].astype(np.uint8)
    return out


# ---------- xoá nền ----------

def remove_background(img):
    a = np.asarray(img.convert("RGB")).astype(np.int32)
    h, w, _ = a.shape
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bg = np.median(border, axis=0)
    dist = np.sqrt(((a - bg) ** 2).sum(-1))
    # magenta-ness: R và B cao hơn G nhiều
    mag = np.minimum(a[..., 0], a[..., 2]) - a[..., 1]

    near = dist < 90
    lab, _ = ndimage.label(near)
    edge_labels = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bgmask = np.isin(lab, list(edge_labels))
    bgmask |= dist < 45  # vùng kín rất gần màu nền
    fg = ~bgmask
    fg = ndimage.binary_opening(fg, iterations=1)
    lab2, n = ndimage.label(fg)
    if n > 1:  # bỏ đốm lẻ
        sizes = ndimage.sum(fg, lab2, range(1, n + 1))
        fg = np.isin(lab2, [i + 1 for i, s in enumerate(sizes) if s >= 0.002 * fg.sum()])

    rgb = a.astype(np.uint8)
    # khử viền hồng: 3 px sát nền, còn ám magenta -> màu viền
    ring = fg & ~ndimage.binary_erosion(fg, iterations=3)
    fringe = ring & (mag > 25)
    rgb[fringe] = OUTLINE
    return rgb, fg, "#%02X%02X%02X" % tuple(int(x) for x in bg)


def to_rgba(rgb, mask):
    return np.dstack([rgb, (mask * 255).astype(np.uint8)])


def resize_premult(rgba, size):
    f = rgba.astype(np.float32) / 255
    f[..., :3] *= f[..., 3:4]
    chans = [np.asarray(Image.fromarray(f[..., i]).resize(size, Image.LANCZOS)) for i in range(4)]
    f = np.clip(np.stack(chans, -1), 0, 1)
    al = f[..., 3:4]
    f[..., :3] = np.where(al > 1e-4, f[..., :3] / np.maximum(al, 1e-4), 0)
    return (np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8)


def add_outer_outline(rgba, px):
    """Viền ngoài px điểm ảnh màu #2A1A12, phủ ra ngoài silhouette."""
    if px <= 0:
        return rgba
    al = rgba[..., 3].astype(np.float32) / 255
    # Nới từ silhouette cứng (alpha>=0.5) bằng khoảng cách Euclid, mép chống răng cưa 1 px.
    dist = ndimage.distance_transform_edt(al < 0.5)
    grown = np.clip(px + 0.5 - dist, 0, 1)
    grown = np.maximum(grown, al)
    out = rgba.astype(np.float32)
    add = np.clip(grown - al, 0, 1)
    new_a = al + add
    for i, c in enumerate(OUTLINE):
        out[..., i] = np.where(new_a > 0, (out[..., i] * al + c * add) / np.maximum(new_a, 1e-4), 0)
    out[..., 3] = new_a * 255
    return out.clip(0, 255).astype(np.uint8)


def sharpen_alpha(rgba, gain=2.5, floor=0.10):
    """Mép sắc: alpha dốc quanh 0.5 (chỉ còn ~1 px chống răng cưa), bỏ điểm gần như trong suốt."""
    a = rgba[..., 3].astype(np.float32) / 255
    a = np.clip((a - 0.5) * gain + 0.5, 0, 1)
    a[a < floor] = 0
    out = rgba.copy()
    out[..., 3] = (a * 255 + 0.5).astype(np.uint8)
    out[out[..., 3] == 0, :3] = 0
    return out


_PAL = None


def finish_cell(cell2x, size1x, palette=True):
    """@2x (đã có viền) -> (bản @2x hoàn thiện, bản 1x): mép sắc + ép màu bảng §6."""
    global _PAL
    if palette and _PAL is None:
        _PAL = palette_from_style_guide()[1]
    cell2x = sharpen_alpha(cell2x)
    if palette:
        cell2x = np.dstack([snap_to_palette(cell2x[..., :3], cell2x[..., 3], _PAL), cell2x[..., 3]])
    one = sharpen_alpha(resize_premult(cell2x, size1x), gain=1.6)
    if palette:
        one = np.dstack([snap_to_palette(one[..., :3], one[..., 3], _PAL), one[..., 3]])
    return cell2x, one


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw")
    ap.add_argument("out")
    ap.add_argument("--cell", default="128x128")
    ap.add_argument("--fit", default="0x96", help="WxH tối đa của vật thể ở 1x")
    ap.add_argument("--pivot-bottom", type=int, default=8)
    ap.add_argument("--outline", type=float, default=3, help="độ dày viền ngoài ở 1x")
    ap.add_argument("--no-palette", action="store_true")
    ap.add_argument("--pivot-x", choices=["feet", "center"], default="feet")
    args = ap.parse_args()

    cw, ch = map(int, args.cell.split("x"))
    fw, fh = map(int, args.fit.split("x"))

    rgb, fg, bg_hex = remove_background(Image.open(args.raw))
    ys, xs = np.nonzero(fg)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    rgba = to_rgba(rgb, fg)[y0:y1, x0:x1]
    fgc = fg[y0:y1, x0:x1]
    oh, ow = fgc.shape

    # pivot x (theo ảnh gốc đã cắt)
    if args.pivot_x == "feet":
        band = fgc[int(oh * 0.96):]
        px_src = np.nonzero(band)[1].mean()
    else:
        px_src = ow / 2

    # Kích thước vật thể ở @2x (đã chừa chỗ viền ngoài)
    o2 = args.outline * 2
    stroke = max(0, round(o2) - 2)  # phần viền nới thêm ở @2x
    scales = []
    if fh:
        scales.append((fh * 2 - 2 * stroke) / oh)
    if fw:
        scales.append((fw * 2 - 2 * stroke) / ow)
    s = min(scales)
    nw, nh = max(1, round(ow * s)), max(1, round(oh * s))
    small = resize_premult(rgba, (nw, nh))

    # dán vào ô @2x
    C2w, C2h = cw * 2, ch * 2
    cell = np.zeros((C2h, C2w, 4), np.uint8)
    feet_y = C2h - args.pivot_bottom * 2           # đáy chân (gồm cả viền ngoài) ở đây
    left = round(C2w / 2 - px_src * s)
    top = feet_y - stroke - nh
    sx0, sy0 = max(0, -left), max(0, -top)
    dx0, dy0 = max(0, left), max(0, top)
    wcp = min(nw - sx0, C2w - dx0)
    hcp = min(nh - sy0, C2h - dy0)
    cell[dy0:dy0 + hcp, dx0:dx0 + wcp] = small[sy0:sy0 + hcp, sx0:sx0 + wcp]
    clipped = (sx0, sy0) != (0, 0) or wcp < nw or hcp < nh

    # Ảnh AI đã có sẵn viền ~1.5 px ở @2x, nên chỉ nới thêm phần còn thiếu.
    cell = add_outer_outline(cell, stroke)
    cell, one = finish_cell(cell, (cw, ch), not args.no_palette)

    out = Path(args.out)
    out2 = out.with_name(out.stem + "@2x" + out.suffix)
    Image.fromarray(cell, "RGBA").save(out2)
    Image.fromarray(one, "RGBA").save(out)

    al = one[..., 3] > 128
    yy, xx = np.nonzero(al)
    print(f"{out.name}: nền {bg_hex}, vật thể 1x {xx.max() - xx.min() + 1}x{yy.max() - yy.min() + 1}px, "
          f"đáy y={yy.max()} (ô {cw}x{ch}, pivot cách đáy {ch - 1 - yy.max()}px), "
          f"pivot x={cw / 2:.0f}{' — BỊ CẮT MÉP Ô' if clipped else ''}")


if __name__ == "__main__":
    main()
