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


def tone_tier(rgba, tier, klass="cung", lo=55, hi=235, d=None):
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

# --- P56-cung (đợt 2, AD 2026-11-06)
# P5 Long Văn: giáp ĐEN TUYỀN. Điểm giáp (lam-xám / xám trung tính, không da / vàng / xanh lá) xếp hạng theo độ sáng
# TRONG ẢNH rồi gán bậc: 58 % tối nhất #2B2A30 (đen), tới 97 % #4A5A78 (mặt sáng bản giáp), 3 % sáng nhất #9AA3AD.
P5_STEPS = [(0.58, "#2B2A30"), (0.97, "#4A5A78"), (1.01, "#9AA3AD")]
# FIX56 (AD 2026-11-06, tông P5 mới): giáp / mũ ĐEN TRUNG TÍNH, bỏ lam #4A5A78 (và #374C5A do pha #2B2A30 + #4A5A78 khi ép
# §6). Mặt sáng = xám đen trung tính #5E6670 (pha với đen ra #465054, sat 0,17 -> không lam), highlight 2 % #9AA3AD.
# Bậc đen 0,68 cho mọi vùng (mũ + thân, mọi hướng) -> ≈ 65–70 % đen ở 1x.
P5_STEPS = [(0.68, "#2B2A30"), (0.98, "#5E6670"), (1.01, "#9AA3AD")]
# P6 Thiên Tướng: ngà #EFE8D8 (bóng #C6BDAB), xếp theo độ sáng lên dải ngà.
IVORY_RAMP = [(0.00, "#8C8579"), (0.25, "#B7AFA0"), (0.45, "#C6BDAB"), (0.65, "#D8D2C4"), (0.85, "#EFE8D8"),
              (1.00, "#F5F0E6")]


def p5_mask(rgba):
    rgb = rgba[..., :3].astype(float)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1)
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    skin = (r > 165) & (g > 95) & (b > 85) & (r - b > 40) & (sat > 0.18)
    blue = (b > r + 8) & (b >= g - 4) & (sat < 0.5)
    grey = (sat < 0.12) & (lum < 140)
    return (rgba[..., 3] > 0) & ~skin & (blue | grey) & (lum > 40) & (lum < 225)


def tone_tier(rgba, tier, klass="cung", lo=55, hi=235, d=None):
    """Như tone() nhưng dải chất liệu theo phẩm (p3/p4 thép, p5 đen tuyền, p6 ngà)."""
    out = rgba.copy()
    rgb = rgba[..., :3].astype(float) / 255
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    op = rgba[..., 3] > 0
    skin = (r * 255 > 165) & (g * 255 > 95) & (b * 255 > 85) & (r - b > 40 / 255) & (sat > 0.18)
    lum = (0.299 * r + 0.587 * g + 0.114 * b) * 255
    if tier == "p5":
        from scipy import ndimage
        m = p5_mask(rgba)
        # độ sáng làm mượt (trung vị 11 px trong vùng giáp) -> mảng sáng / tối liền khối, không lấm tấm ở 1x
        lm = np.where(m, lum, np.nan)
        num = ndimage.uniform_filter(np.nan_to_num(lm), 11)
        den = ndimage.uniform_filter(m.astype(float), 11)
        sm = np.where(den > 0, num / np.maximum(den, 1e-6), lum)
        sm = 0.35 * lum + 0.65 * sm
        # FIX56 lượt 2 (luồng chính): mặt sáng #5E6670 thành mảng xám phẳng ở vòm mũ -> xếp theo độ sáng TƯƠNG ĐỐI
        # (lum − 0,75 × trung bình cục bộ Gauss σ=18 trong vùng giáp): mặt sáng chỉ còn gờ / ánh mảnh trong mảng đen.
        gn = ndimage.gaussian_filter(np.nan_to_num(lm), 18)
        gd = ndimage.gaussian_filter(m.astype(float), 18)
        loc = np.where(gd > 1e-3, gn / np.maximum(gd, 1e-3), lum)
        sm = (0.5 * lum + 0.5 * sm) - 0.75 * loc
        # xếp hạng RIÊNG vùng đầu (mũ, y < 560) và thân: mũ cũng phải ~58 % đen (AD: mũ không đọc thành lam)
        yy = np.nonzero(m)[0]
        rank = np.zeros(m.sum())
        for part in (yy < 560, yy >= 560):
            if part.any():
                rank[part] = np.argsort(np.argsort(sm[m][part])) / max(part.sum() - 1, 1)
        # AD 2026-11-06 (QUYẾT 1): bậc đen 0,66 cho vùng MŨ (mọi hướng) và thân hướng UP; thân down/side giữ 0,58
        # FIX56: bậc đen 0,68 mọi vùng / hướng (trước: mũ 0,66, thân up 0,66, thân down/side 0,58)
        blk = np.where(yy < 560, 0.72, P5_STEPS[0][0])      # FIX56 lượt 2: mũ 0,72 (vòm mũ đen hơn), thân 0,68
        cols = np.zeros((m.sum(), 3))
        cols[:] = _hex(P5_STEPS[2][1])
        cols[rank < P5_STEPS[1][0]] = _hex(P5_STEPS[1][1])
        cols[rank < blk] = _hex(P5_STEPS[0][1])
        out[m, :3] = cols.astype(np.uint8)
        # FIX56: điểm lam còn sót ngoài mặt nạ (lam bão hoà >= 0,5 ở mép / khe giáp) -> xám trung tính cùng độ sáng
        hue = np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) % 360
        left = op & ~m & ~skin & (hue >= 185) & (hue <= 255) & (sat > 0.15)
        out[left, :3] = np.clip(np.stack([lum[left]] * 3, -1), 0, 255).astype(np.uint8)
    else:
        keep = ~op | skin | ((mn > 215 / 255) if tier != "p6" else np.zeros_like(op))
        if tier == "p6":
            m = ~keep & (sat < 0.22) & (lum > 120) & (lum < 256)
            t = ((lum[m] - 120) / (250 - 120)) ** 0.8
            out[m, :3] = ramp(t, IVORY_RAMP).round().astype(np.uint8)
        else:
            ramp_t, ex = TIER_STEEL[tier]
            m = ~keep & (sat < 0.30) & (lum > lo) & (lum < hi)
            t = ((lum[m] - lo) / (hi - lo)) ** ex
            out[m, :3] = ramp(t, ramp_t).round().astype(np.uint8)
    n_steel = int(m.sum())
    t2, _, n_trim = tone(out, klass, steel=False)       # viền xanh lá hệ cung
    return t2, n_steel, n_trim
