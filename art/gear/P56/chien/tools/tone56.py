"""P56/chien/tools/tone56.py — chỉnh tông giáp P5 Long Văn / P6 Thiên Tướng (trước tách lớp / rig).

P5 (AD qua luồng chính 2026-11-06): ĐEN TUYỀN — xếp hạng độ sáng các điểm giáp (xanh đen / xám tối) trong ảnh:
  67% tối nhất -> #2B2A30 (đen), 67–95% -> #4A5A78 (mặt sáng / ánh xanh), 95–99% -> #6E6A62, 1% sáng nhất -> #9AA3AD.
  (ở nguồn đen 67% để sau khi thu 1x + ép §6, đen chiếm ~55–60% diện tích giáp: mép đen giáp nét viền bị nuốt vào viền)
  Vàng kim (rồng, viền), ngọc (khoá), da, mắt giữ nguyên; viền hệ đỏ tăng bão hoà ×1,35 / sáng ×1,18 như M0.
P6: thân TRẮNG NGÀ — điểm trắng/kem ít bão hoà xếp theo độ sáng lên dải #B7AFA0 -> #D8D2C4 -> #EFE8D8 (sáng nhất #EFE8D8);
  vàng giữ; đỏ son viền hệ như trên.
"""
import colorsys
import numpy as np
from scipy import ndimage


def _hex(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def ramp(t, stops):
    t = np.clip(t, 0, 1)
    xs = np.array([s[0] for s in stops])
    cols = np.stack([_hex(s[1]) for s in stops])
    return np.stack([np.interp(t, xs, cols[:, i]) for i in range(3)], -1)


# bậc thang (hạng độ sáng -> màu), có dốc ngắn giữa các bậc để khử răng cưa
# FIX56 (2026-11-06): P5 = ĐEN TRUNG TÍNH — bỏ #4A5A78 (ánh lam); mặt sáng xám đen #5E6670 / #6E6A62, highlight rất ít
BLACK = [(0.00, "#2B2A30"), (0.695, "#2B2A30"), (0.705, "#5E6670"), (0.85, "#5E6670"), (0.855, "#6E6A62"),
         (0.965, "#6E6A62"), (0.97, "#8C8579"), (0.99, "#8C8579"), (0.993, "#9AA3AD"), (1.00, "#9AA3AD")]
# FIX56 (luồng chính): vùng MŨ P5 xếp theo độ sáng TƯƠNG ĐỐI (lum − 0,75 × TB cục bộ σ18) -> mặt sáng chỉ là gờ / ánh
# mảnh trong mảng đen (không thành mảng xám rời trên vòm); đen chiếm nhiều hơn thân
HELM_BLACK = [(0.00, "#2B2A30"), (0.795, "#2B2A30"), (0.805, "#5E6670"), (0.92, "#5E6670"), (0.925, "#6E6A62"),
              (0.975, "#6E6A62"), (0.98, "#8C8579"), (0.995, "#8C8579"), (0.997, "#9AA3AD"), (1.00, "#9AA3AD")]
IVORY = [(0.00, "#B7AFA0"), (0.18, "#B7AFA0"), (0.24, "#D8D2C4"), (0.50, "#D8D2C4"), (0.58, "#EFE8D8"), (1.00, "#EFE8D8")]
TRIM = {"hue": (345, 12), "sat_k": 1.35, "val_k": 1.18}


def rank(x):
    o = np.argsort(np.argsort(x, kind="stable"), kind="stable")
    return o / max(len(x) - 1, 1)


def tone(rgba, tier, protect=None, helm_y=None, skin_ref=None):
    """helm_y: trên đường này (mũ) lọc độ sáng mạnh hơn (σ 16) -> mũ bóng thành 1 mảng sáng liền, không lốm đốm phản chiếu."""
    out = rgba.copy()
    rgb = rgba[..., :3].astype(float) / 255
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hue = np.vectorize(lambda a, b_, c: colorsys.rgb_to_hsv(a, b_, c)[0] * 360, otypes=[float])(r, g, b)
    op = rgba[..., 3] > 0
    skin = (r * 255 > 165) & (g * 255 > 95) & (b * 255 > 85) & (r - b > 40 / 255) & (sat > 0.18)
    if skin_ref is not None:
        # P6: kem/ngà bóng (vd 219,193,160) trùng điều kiện màu da -> chỉ nhận da ở gần chỗ da của ảnh rig gốc (tư thế khoá)
        o = skin_ref[..., :3].astype(float)
        osat = (o.max(-1) - o.min(-1)) / np.maximum(o.max(-1), 1)
        oskin = (skin_ref[..., 3] > 0) & (o[..., 0] > 165) & (o[..., 1] > 95) & (o[..., 2] > 85) & (o[..., 0] - o[..., 2] > 40) & (osat > 0.18)
        skin &= ndimage.binary_dilation(oskin, iterations=10)
    keep = ~op | skin
    if protect is not None:
        keep |= protect
    lum = (0.299 * r + 0.587 * g + 0.114 * b) * 255
    lums = ndimage.gaussian_filter(ndimage.median_filter(lum, size=9), 6)   # xếp hạng trên độ sáng đã lọc: mảng cel liền, không lốm đốm
    if helm_y is not None:
        lums[:helm_y] = ndimage.gaussian_filter(ndimage.median_filter(lum, size=15), 16)[:helm_y]
    if tier == "p5":
        keep |= mn > 215 / 255                                   # lòng trắng mắt
        blue = (hue > 180) & (hue < 290) & (sat < 0.85)           # FIX56: bắt cả lam bão hoà cao / sáng hơn
        grey = sat < 0.16
        m = ~keep & (blue | grey) & (lum > 38) & (lum < 150)     # < 38: nét viền #2A1A12
        m |= ~keep & blue & (lum >= 150) & (lum < 200) & (sat > 0.2)
        # lam rất tối (< 38, không phải nét viền nâu) -> đen trung tính
        dk = ~keep & blue & (lum <= 38) & (sat > 0.2)
        out[dk, :3] = (43, 42, 48)
        tq = ramp(rank(lums[m] + lum[m] * 1e-3), BLACK)
        if helm_y is not None:
            yy = np.arange(m.shape[0])[:, None] * np.ones((1, m.shape[1]))
            hm = m & (yy < helm_y)
            l0 = ndimage.median_filter(lum, size=5)
            w = ndimage.gaussian_filter(hm.astype(float), 18)
            mu = ndimage.gaussian_filter(np.where(hm, l0, 0), 18) / np.maximum(w, 1e-6)
            rel = ndimage.gaussian_filter(l0 - 0.75 * mu, 2)
            sub = hm[m]
            if sub.any():
                tq[sub] = ramp(rank(rel[hm] + lum[hm] * 1e-3), HELM_BLACK)
    else:
        warm = (hue >= 25) & (hue <= 65)
        m = ~keep & (lum > 150) & ((sat < 0.16) | (warm & (sat < 0.30)))   # trắng ngà / kem; vàng (sat cao) giữ
        tq = ramp(rank(lums[m] + lum[m] * 1e-3), IVORY)
    out[m, :3] = tq.round().astype(np.uint8)
    n_mat = int(m.sum())
    h0, h1 = TRIM["hue"]
    red = (hue >= h0) | (hue <= h1)
    mt = ~keep & ~m & red & (sat > 0.35) & (mx > 0.2) & (mx < 0.86)
    hsv = np.stack([hue[mt] / 360, np.clip(sat[mt] * TRIM["sat_k"], 0, 1), np.clip(mx[mt] * TRIM["val_k"], 0, 1)], -1)
    out[mt, :3] = (np.array([colorsys.hsv_to_rgb(*p) for p in hsv]) * 255).round().astype(np.uint8)
    return out, n_mat, int(mt.sum())
