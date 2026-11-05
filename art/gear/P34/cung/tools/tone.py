"""
gear/tools/tone.py — chỉnh tông giáp trên ảnh nguồn (trước khi tách lớp / rig), để sau khi ép màu §6 ở 1x
giáp vẫn nổi trên nền cỏ và giữ màu nhận diện hệ.

QUY TẮC MÀU GIÁP (mọi phẩm, xem gear/notes.md):
  - Chất liệu chính theo phẩm (P3 thép, P4 thép sáng, ...) xếp lại theo độ sáng lên một dải màu §6 cho trước.
  - Màu NHẬN DIỆN HỆ ở viền / dây buộc / vạt / tua mũ: tăng bão hoà + sáng để không chìm khi ép màu:
      chien = đỏ (#8E3B32 / #B8322A), muu = lam / trắng, cung = xanh lá / nâu.
  - Da, mắt, đồng (khoá, vành mũ) giữ nguyên.
"""
import colorsys

import numpy as np

# dải thép lạnh (§6): bóng sâu -> highlight
STEEL_RAMP = [(0.00, "#465054"), (0.30, "#5E6670"), (0.55, "#949BA5"), (0.75, "#9AA3AD"), (0.90, "#BDC3CA"),
              (1.00, "#DCE3EA")]
CLASS_TRIM = {"chien": {"hue": (345, 12), "sat_k": 1.35, "val_k": 1.18}}


def _hex(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def ramp(t, stops):
    t = np.clip(t, 0, 1)
    xs = np.array([s[0] for s in stops])
    cols = np.stack([_hex(s[1]) for s in stops])
    return np.stack([np.interp(t, xs, cols[:, i]) for i in range(3)], -1)


def tone(rgba, klass="chien", steel=True, lo=55, hi=235, protect=None):
    """rgba uint8; protect: mask không đụng tới (mặt...). Trả ảnh mới + số px đã đổi (thép, viền)."""
    out = rgba.copy()
    rgb = rgba[..., :3].astype(float) / 255
    mx, mn = rgb.max(-1), rgb.min(-1)
    v = mx
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hue = np.vectorize(lambda a, b_, c: colorsys.rgb_to_hsv(a, b_, c)[0] * 360, otypes=[float])(r, g, b)
    op = rgba[..., 3] > 0
    skin = (r * 255 > 165) & (g * 255 > 95) & (b * 255 > 85) & (r - b > 40 / 255) & (sat > 0.18)
    keep = ~op | skin | (mn > 215 / 255)
    if protect is not None:
        keep |= protect
    lum = (0.299 * r + 0.587 * g + 0.114 * b) * 255
    n_steel = n_trim = 0
    if steel:
        m = ~keep & (sat < 0.30) & (lum > lo) & (lum < hi)
        t = ((lum[m] - lo) / (hi - lo)) ** 0.45          # nâng tông (AD: sáng hơn, chọn 0.45 sau khi so 0.8 / 0.6 / 0.45)
        out[m, :3] = ramp(t, STEEL_RAMP).round().astype(np.uint8)
        n_steel = int(m.sum())
    tr = CLASS_TRIM[klass]
    h0, h1 = tr["hue"]
    red = (hue >= h0) | (hue <= h1) if h0 > h1 else (hue >= h0) & (hue <= h1)
    m = ~keep & red & (sat > 0.35) & (v > 0.2) & (v < 0.86)
    hsv = np.stack([hue[m] / 360, np.clip(sat[m] * tr["sat_k"], 0, 1), np.clip(v[m] * tr["val_k"], 0, 1)], -1)
    out[m, :3] = (np.array([colorsys.hsv_to_rgb(*p) for p in hsv]) * 255).round().astype(np.uint8)
    n_trim = int(m.sum())
    return out, n_steel, n_trim

# --- B-cung (P1): viền nhận diện hệ cung = XANH LÁ (§6 #3E8E4E / #2E8B57 / #5E8F45 / #6AA04B)
CLASS_TRIM["cung"] = {"hue": (85, 170), "sat_k": 1.25, "val_k": 1.12}

# --- P34-cung: dải chất liệu theo phẩm (AD 2026-11-06)
# P3: thép lạnh sáng như chien_nam P3 (mũ 0.45). P4 Tinh Cương: thép BÓNG sáng hơn một nấc (dải dời lên, mũ 0.38).
STEEL_RAMP_P4 = [(0.00, "#5E6670"), (0.25, "#949BA5"), (0.50, "#9AA3AD"), (0.72, "#BDC3CA"), (0.88, "#DCE3EA"),
                 (1.00, "#E8EDF1")]
TIER_STEEL = {"p3": (STEEL_RAMP, 0.45), "p4": (STEEL_RAMP_P4, 0.38)}


def tone_tier(rgba, tier, klass="cung", lo=55, hi=235):
    """Như tone() nhưng dải thép + số mũ theo phẩm."""
    global STEEL_RAMP
    ramp_t, ex = TIER_STEEL[tier]
    out = rgba.copy()
    rgb = rgba[..., :3].astype(float) / 255
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    op = rgba[..., 3] > 0
    skin = (r * 255 > 165) & (g * 255 > 95) & (b * 255 > 85) & (r - b > 40 / 255) & (sat > 0.18)
    keep = ~op | skin | (mn > 215 / 255)
    lum = (0.299 * r + 0.587 * g + 0.114 * b) * 255
    m = ~keep & (sat < 0.30) & (lum > lo) & (lum < hi)
    t = ((lum[m] - lo) / (hi - lo)) ** ex
    out[m, :3] = ramp(t, ramp_t).round().astype(np.uint8)
    n_steel = int(m.sum())
    t2, _, n_trim = tone(out, klass, steel=False)       # viền xanh lá hệ cung
    return t2, n_steel, n_trim
