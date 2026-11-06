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
CLASS_TRIM = {"chien": {"hue": (345, 12), "sat_k": 1.35, "val_k": 1.18},
              # muu: lam (#3A6EA5 / #4A5A78); trắng giữ nguyên (mn > 215 đã được bảo vệ)
              "muu": {"hue": (195, 235), "sat_k": 1.25, "val_k": 1.12}}


def _hex(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def ramp(t, stops):
    t = np.clip(t, 0, 1)
    xs = np.array([s[0] for s in stops])
    cols = np.stack([_hex(s[1]) for s in stops])
    return np.stack([np.interp(t, xs, cols[:, i]) for i in range(3)], -1)


def tone(rgba, klass="chien", steel=True, lo=55, hi=235, protect=None, gamma=0.45):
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
        t = ((lum[m] - lo) / (hi - lo)) ** gamma          # nâng tông (AD: sáng hơn, chọn 0.45 sau khi so 0.8 / 0.6 / 0.45)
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


# ---- P5 Long Văn (đợt 2, chỉ đạo AD 2026-11-06): ĐEN TUYỀN. ~58 % giáp #2B2A30, #4A5A78 chỉ làm mặt sáng (~35 %),
# highlight #9AA3AD rất ít (~5 %); vàng / ngọc giữ; viền lam hệ (sat ≥ 0,45) tách khỏi giáp (sat < 0,45) và đẩy về #3A6EA5.
# FIX56 (BRIEF_FIX56 mục 1, 2026-11-06): ĐEN TRUNG TÍNH, không ánh lam. Giáp / vải / mũ (cả vòm): ~68 % #2B2A30, mặt sáng xám đen
# trung tính (sơn mài #5E6670, vải #6E6A62) ~28 %, highlight rất ít (sơn mài #9AA3AD, vải #8C8579). BỎ #4A5A78 / #1F4E5F / #374C5A.
# Viền hệ muu (cổ tay, viền vạt, cổ, đai — lam sat ≥ 0,45) -> CHỈ #3A6EA5 (cả phần tối, không còn #1F4E5F).
P5_STOPS = ((0.68, "#2B2A30"), (0.97, "#5E6670"), (1.01, "#9AA3AD"))
P5_CLOTH = ("#2B2A30", "#6E6A62", "#8C8579")


def tone_p5(rgba, protect=None, cuts=(0.68, 0.97)):
    out = rgba.copy()
    rgb = rgba[..., :3].astype(float) / 255
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    hue = np.vectorize(lambda a, b_, c: colorsys.rgb_to_hsv(a, b_, c)[0] * 360, otypes=[float])(r, g, b)
    op = rgba[..., 3] > 0
    skin = (r * 255 > 165) & (g * 255 > 95) & (b * 255 > 85) & (r - b > 40 / 255) & (sat > 0.18)
    white = (mn > 200 / 255) & (sat < 0.15)
    lum = (0.299 * r + 0.587 * g + 0.114 * b) * 255
    keep = ~op | skin | white
    if protect is not None:
        keep |= protect
    cool = (hue >= 180) & (hue <= 265)
    armor = ~keep & (sat < 0.45) & (cool | (sat < 0.12)) & (lum > 42) & (lum < 215)
    trim = ~keep & cool & (sat >= 0.45) & (mx > 0.25)
    # vải áo lam (sat ≥ 0,25) và giáp sơn mài (sat < 0,25): mỗi nhóm xếp theo độ sáng, cuts[0] tối nhất -> đen,
    # tới cuts[1] -> mặt sáng xám trung tính, phần còn lại -> highlight.
    cloth = armor & (sat >= 0.25)
    lac = armor & ~cloth
    # FIX56 lượt 2: xếp theo độ sáng TƯƠNG ĐỐI (lum trừ 0,75 × trung bình cục bộ σ 18 px trên vùng giáp) để mặt sáng nằm ở
    # chỗ sáng trong từng mảng (gờ, nếp) chứ không biến cả mảng sáng (vòm mũ nữ, tay áo, vạt sau) thành xám phẳng.
    from scipy import ndimage as _nd
    am = armor.astype(float)
    loc = _nd.gaussian_filter(lum * am, 18) / np.maximum(_nd.gaussian_filter(am, 18), 1e-3)
    score = lum - 0.75 * loc
    a = np.zeros(lum.shape, int)
    ts = []
    for grp in (lac, cloth):
        if not grp.any():
            continue
        t1, t2 = np.quantile(score[grp], cuts[0]), np.quantile(score[grp], cuts[1])
        a[grp & (score >= t1)] = 1
        a[grp & (score >= t2)] = 2
        ts.append((round(float(t1)), round(float(t2))))
    for k in range(3):
        out[lac & (a == k), :3] = _hex(P5_STOPS[k][1]).astype(np.uint8)
        out[cloth & (a == k), :3] = _hex(P5_CLOTH[k]).astype(np.uint8)
    out[trim, :3] = _hex("#3A6EA5").astype(np.uint8)
    deep = ~keep & ~armor & ~trim & cool & (sat > 0.2) & (lum <= 60)      # lam rất tối (khe) -> đen trung tính
    out[deep, :3] = _hex("#2B2A30").astype(np.uint8)
    fr = tuple(round(float((armor & (a == k)).sum()) / max(armor.sum(), 1), 2) for k in range(3))
    return out, int(armor.sum()), int(trim.sum()), (ts, fr)
