"""
gear/P56/icon/tools/make_p56.py — icon 64×64 P5 Long Văn + P6 Thiên Tướng: giày/nhẫn/bao tay/đai (3 hệ), dây chuyền, ngọc bội.
Dùng lại hàm nhánh C (cắt theo khối, khử ánh magenta, đặt ô 128/112, viền 2 px, ép §6, thu 64).

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/P56/icon/tools/make_p56.py

MAP: tên -> (tờ, hàng, cột, xử lý) — hàng/cột theo objects.py (ảnh raw/*_objs.png).
Xử lý (0 credit):
  ("band", hue)    : 1/3 dưới thân đai (ngoài khoá giữa) -> màu hệ (sọc AI vẽ quá mảnh, mất ở 1x)
  ("cuff", hue)    : thân cổ găng P5 giữa 2 dải vàng -> màu hệ (AI vẽ 3 găng giống nhau, không có màu hệ)
  ("ivory", y)     : P6 — ngà ngả hồng -> ngà §6; y > 0: thân đồng của nhẫn (dưới y·h) -> ngà
  "lift"           : P5 — mặt đen xám ánh tím -> ánh lam #4A5A78 (brief: đen chỉ ở khe/bóng)
"""
import colorsys
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ART = HERE.parents[3]
sys.path.insert(0, str(ART / "gear/C/tools"))
import make as cm  # noqa: E402
from objects import crop  # noqa: E402
from process_sprite import add_outer_outline  # noqa: E402

R = HERE.parent / "raw"
OUT = HERE.parent / "out"
S1, S2, S3, S4, S5 = (str(R / f"{n}.png") for n in ("s1_p5_v2", "s2_p6_v2", "s3_belt_neck_v1", "s4_fix_v1", "s5_belt_v1"))
RED, BLUE, GREEN = 2, 212, 128
K = ("chien", "muu", "cung")
HUEK = {"chien": RED, "muu": BLUE, "cung": GREEN}

MAP = {}
for i, k in enumerate(K):
    # P5 (tờ s1_p5_v2, 3×3): hàng 0 giày, 1 nhẫn, 2 găng; cột = chien, muu, cung
    MAP[f"icon_boots_{k}_p5"] = (S1, 0, i, ["lift"])
    MAP[f"icon_ring_{k}_p5"] = (S1, 1, i, [])
    MAP[f"icon_glove_{k}_p5"] = (S1, 2, i, [("cuff", HUEK[k]), "lift"])
    # đai: tờ s5_belt_v1 (AI vẽ 4×2) — P5 = (0,0) đen-lam khoá vàng ngọc; P6 = (3,0) ngà khoá đầu sư tử.
    # sọc màu hệ AI vẽ quá mảnh (mất ở 1x) -> tô 1/3 dưới thân đai màu hệ (band), dùng 1 dáng cho cả 3 hệ.
    MAP[f"icon_belt_{k}_p5"] = (S5, 0, 0, [("band", HUEK[k]), "lift"])
    MAP[f"icon_belt_{k}_p6"] = (S5, 3, 0, [("band", HUEK[k]), ("ivory", 0)])
# P6 (tờ s2_p6_v2, AI vẽ 4×4): giày hàng 0 (cột 0 đỏ, 2 lam-trắng, 3 xanh); nhẫn hàng 1 (0 đỏ, 1 lam+ngọc trai, 2 xanh); găng hàng 2
# ivory: ngà ngả hồng -> ngà §6; nhẫn: vòng đồng (y > 45%) -> ngà để khác nhẫn đồng P4
MAP.update({
    "icon_boots_chien_p6": (S2, 0, 0, [("ivory", 0)]), "icon_boots_muu_p6": (S2, 0, 2, [("ivory", 0)]),
    "icon_boots_cung_p6": (S2, 0, 3, [("ivory", 0)]),
    "icon_ring_chien_p6": (S2, 1, 0, [("ivory", 0.45)]), "icon_ring_muu_p6": (S2, 1, 1, [("ivory", 0.45)]),
    "icon_ring_cung_p6": (S2, 1, 2, [("ivory", 0.45)]),
    "icon_glove_chien_p6": (S2, 2, 0, [("ivory", 0)]), "icon_glove_muu_p6": (S2, 2, 1, [("ivory", 0)]),
    "icon_glove_cung_p6": (S2, 2, 3, [("ivory", 0)]),
    # dây chuyền: tờ s3 hàng 2; ngọc bội: tờ s4 hàng 3
    "icon_neck_p5": (S3, 2, 0, []), "icon_neck_p6": (S3, 2, 1, []),
    "icon_jade_p5": (S4, 3, 0, []), "icon_jade_p6": (S4, 3, 1, []),
})


def hsv(rgba):
    rgb = rgba[..., :3].astype(float) / 255
    return np.array([colorsys.rgb_to_hsv(*p) for p in rgb.reshape(-1, 3)]).reshape(rgb.shape)


def put(out, m, hue, sat_k=1.0, v_k=1.0, h=None, s=None, v=None):
    new = np.array([colorsys.hsv_to_rgb(hue / 360, min(1, ss * sat_k), min(1, vv * v_k)) for ss, vv in zip(s[m], v[m])])
    if len(new):
        out[m, :3] = (new * 255).round().astype(np.uint8)


def stripe(rgba, hue):
    out = rgba.copy()
    H = hsv(rgba)
    h, s, v = H[..., 0] * 360, H[..., 1], H[..., 2]
    W = rgba.shape[1]
    xs = np.arange(W)[None, :].repeat(rgba.shape[0], 0)
    m = ((h > 335) | (h < 20)) & (s > 0.45) & (v > 0.4) & (rgba[..., 3] > 0) & ((xs < W * 0.36) | (xs > W * 0.64))
    put(out, m, hue, 0.85, 1.1 if hue != BLUE else 1.0, h, s, v)
    return out


def body_mask(rgba, H):
    h, s, v = H[..., 0] * 360, H[..., 1], H[..., 2]
    gold = (h > 28) & (h < 62) & (s > 0.35) & (v > 0.35)
    return (rgba[..., 3] > 0) & ~gold & (v > 0.2)


def tint(out, m, hue, v):
    sat = 0.72 if hue != BLUE else 0.62
    new = np.array([colorsys.hsv_to_rgb(hue / 360, sat, min(0.95, 0.3 + vv * 0.75)) for vv in v[m]])
    if len(new):
        out[m, :3] = (new * 255).round().astype(np.uint8)


def cuff(rgba, hue):
    """thân cổ găng P5 (giữa 2 dải vàng, y 79–92%) -> màu hệ; dải vàng giữ nguyên."""
    out = rgba.copy()
    H = hsv(rgba)
    ys = np.arange(rgba.shape[0])[:, None].repeat(rgba.shape[1], 1)
    m = body_mask(rgba, H) & (ys > rgba.shape[0] * 0.79) & (ys < rgba.shape[0] * 0.915)
    tint(out, m, hue, H[..., 2])
    return out


def band(rgba, hue):
    """đai: 1/3 dưới thân đai (theo từng cột, ngoài khoá giữa) -> dải màu hệ, đọc được ở 1x như đai P4."""
    out = rgba.copy()
    H = hsv(rgba)
    a = rgba[..., 3] > 0
    W = rgba.shape[1]
    m = np.zeros(a.shape, bool)
    body = body_mask(rgba, H)
    for x in range(W):
        if W * 0.34 < x < W * 0.66:
            continue
        ys = np.nonzero(a[:, x])[0]
        if len(ys) < 6:
            continue
        top, bot = ys.min(), ys.max()
        m[int(top + 0.62 * (bot - top)):int(bot - 0.06 * (bot - top)), x] = True
    m &= body
    tint(out, m, hue, H[..., 2])
    return out


def ivory(rgba, lower=0.0):
    """P6: ngà ngả hồng/da (hue 10–45, bão hoà < .4, sáng) -> giảm bão hoà để ép §6 về #EFE8D8/#E6D8C1;
    lower > 0: thêm thân đồng/cam (vòng nhẫn, y > lower·h) -> ngà, để nhẫn P6 khác nhẫn đồng P4."""
    out = rgba.copy()
    H = hsv(rgba)
    h, s, v = H[..., 0] * 360, H[..., 1], H[..., 2]
    a = rgba[..., 3] > 0
    m = a & (h > 8) & (h < 48) & (s < 0.4) & (v > 0.6)
    new = np.array([colorsys.hsv_to_rgb(hh / 360, ss * 0.4, vv) for hh, ss, vv in zip(h[m], s[m], v[m])])
    if len(new):
        out[m, :3] = (new * 255).round().astype(np.uint8)
    if lower:
        ys = np.arange(rgba.shape[0])[:, None].repeat(rgba.shape[1], 1)
        m2 = a & (h > 10) & (h < 42) & (s > 0.3) & (v > 0.3) & (ys > rgba.shape[0] * lower)
        new = np.array([colorsys.hsv_to_rgb(40 / 360, 0.14, min(0.95, 0.25 + vv * 0.75)) for vv in v[m2]])
        if len(new):
            out[m2, :3] = (new * 255).round().astype(np.uint8)
    return out


def lift(rgba):
    """mặt đen ánh tím/xám (v .18–.55, bão hoà < .35) -> hue 220 (lam thép), sáng hơn ~25%: snap §6 về #4A5A78 / #374C5A."""
    out = rgba.copy()
    H = hsv(rgba)
    h, s, v = H[..., 0] * 360, H[..., 1], H[..., 2]
    m = (s < 0.38) & (v > 0.17) & (v < 0.6) & (rgba[..., 3] > 0) & ~((h > 15) & (h < 70) & (s > 0.2))
    new = np.array([colorsys.hsv_to_rgb(220 / 360, 0.38, min(0.62, vv * 1.28)) for vv in v[m]])
    if len(new):
        out[m, :3] = (new * 255).round().astype(np.uint8)
    return out


def build(name):
    sheet, r, c, ops = MAP[name]
    obj = cm.despill(crop(sheet, r, c))
    for op in ops:
        if op == "lift":
            obj = lift(obj)
        elif op[0] == "stripe":
            obj = stripe(obj, op[1])
        elif op[0] == "cuff":
            obj = cuff(obj, op[1])
        elif op[0] == "band":
            obj = band(obj, op[1])
        elif op[0] == "ivory":
            obj = ivory(obj, op[1])
    cell = add_outer_outline(cm.place(obj, 128, 112), 2)
    return cm.finish(cell, 64)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[1:])
    for name in MAP:
        if only and name not in only:
            continue
        c2, c1 = build(name)
        Image.fromarray(c2, "RGBA").save(OUT / f"{name}@2x.png")
        Image.fromarray(c1, "RGBA").save(OUT / f"{name}.png")
    print(len(MAP), "icon trong MAP")


if __name__ == "__main__":
    main()
