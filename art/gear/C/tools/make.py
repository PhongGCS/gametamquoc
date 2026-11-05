"""
gear/C/tools/make.py — dựng icon trang bị P1–P4 (64×64, không khung độ hiếm) từ các tờ AI.

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/C/tools/make.py

MAP: tên icon -> (tờ, hàng, cột, đổi màu) — hàng/cột theo gear/C/tools/objects.py (ảnh <tờ>_objs.png).
Đổi màu (0 credit): điểm nhấn đỏ do AI vẽ nhầm -> màu nhận diện hệ (muu lam, cung xanh lá).
Xử lý như art/icons/make_icons.py: vừa 112 px trong ô @2x 128, viền ngoài 2 px, mép sắc, ép màu §6, thu về 64.
Ra: gear/C/out/<tên>.png (1x) + <tên>@2x.png.
"""
import colorsys
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ART = HERE.parents[2]
sys.path.insert(0, str(ART / "tools"))
sys.path.insert(0, str(ART / "icons"))
sys.path.insert(0, str(HERE))
from make_icons import finish, place  # noqa: E402
from objects import crop  # noqa: E402
from process_sprite import add_outer_outline  # noqa: E402

RAW = HERE.parent / "source" / "raw"
OUT = HERE.parent / "out"
S1, S6 = RAW / "g1_boots_v1.png", RAW / "g6_belt4_neck_v1.png"
S2, S3, S4, S5, S7, S8 = (RAW / f"{g}_v1.png" for g in ("g2_ring", "g3_glove", "g4_belt", "g5_p4", "g7_fix",
                                                           "g8_fix"))
HUE = {"muu": 212, "cung": 128}

MAP = {
    # giày: hàng 0 chien (hàng 1 trùng, dự phòng), 2 muu, 3 cung; cột = P1..P3
    "icon_boots_chien_p1": (S1, 0, 0, None), "icon_boots_chien_p2": (S1, 0, 1, None),
    "icon_boots_chien_p3": (S1, 0, 2, None),
    "icon_boots_muu_p1": (S1, 2, 0, None), "icon_boots_muu_p2": (S1, 2, 1, None),
    "icon_boots_muu_p3": (S1, 2, 2, "muu"),
    "icon_boots_cung_p1": (S1, 3, 0, None), "icon_boots_cung_p2": (S1, 3, 1, None),
    "icon_boots_cung_p3": (S1, 3, 2, "cung"),
    # tờ 6 (4×4): dây chuyền, ngọc bội P1–P2, đai lưng P4
    "icon_neck_p1": (S6, 1, 0, None), "icon_neck_p2": (S6, 1, 1, None), "icon_neck_p3": (S6, 2, 3, None),
    "icon_neck_p4": (S6, 2, 1, None),
    "icon_jade_p1": (S6, 3, 1, None), "icon_jade_p2": (S6, 3, 2, None),
    "icon_jade_p3": (S7, 3, 1, None), "icon_jade_p4": (S7, 3, 2, None),
    # nhẫn (4×4): hàng 0 chien, 1 muu, 3 cung; P3 cung lấy (2,3) (ô (3,3) quấn dây rối hơn)
    "icon_ring_chien_p1": (S2, 0, 0, None), "icon_ring_chien_p2": (S2, 0, 1, None),
    "icon_ring_chien_p3": (S2, 0, 3, None),
    "icon_ring_muu_p1": (S2, 1, 0, None), "icon_ring_muu_p2": (S2, 1, 1, None), "icon_ring_muu_p3": (S2, 1, 3, None),
    "icon_ring_cung_p1": (S2, 3, 0, None), "icon_ring_cung_p2": (S2, 3, 1, None),
    "icon_ring_cung_p3": (S2, 2, 3, None),
    # bao tay (4×3): hàng 0 chien, 2 muu, 3 cung (hàng 1 trùng chien, dự phòng)
    "icon_glove_chien_p1": (S3, 0, 0, None), "icon_glove_chien_p2": (S3, 0, 1, None),
    "icon_glove_chien_p3": (S3, 0, 2, None),
    "icon_glove_muu_p1": (S3, 2, 0, None), "icon_glove_muu_p2": (S3, 2, 1, None),
    "icon_glove_muu_p3": (S3, 2, 2, "muu"),
    "icon_glove_cung_p1": (S3, 3, 0, None), "icon_glove_cung_p2": (S3, 3, 1, None),
    "icon_glove_cung_p3": (S3, 3, 2, None),
    # đai lưng P1, P2 (tờ 4, 4×4): hàng 0 chien, 2 muu, 3 cung
    "icon_belt_chien_p1": (S4, 0, 0, None), "icon_belt_chien_p2": (S4, 0, 1, None),
    "icon_belt_muu_p1": (S4, 2, 0, None), "icon_belt_muu_p2": (S8, 1, 1, None),
    "icon_belt_cung_p1": (S4, 3, 0, None), "icon_belt_cung_p2": (S4, 3, 1, None),
    # đai lưng P3 = tờ 7 hàng 1 (sắt sẫm + sọc màu hệ); P4 = tờ 7 hàng 0 (thép sáng, khoá đồng), chien P4 lấy tờ 6
    "icon_belt_chien_p3": (S7, 1, 0, None), "icon_belt_muu_p3": (S7, 1, 1, None), "icon_belt_cung_p3": (S7, 1, 2, None),
    # P4 chien/cung: tờ 8 (khoá đồng lớn, sáng hơn); muu P4 giữ tờ 7 (thép sáng sọc lam trắng); muu P2: tờ 8 (da + sọc lam)
    "icon_belt_chien_p4": (S8, 0, 0, None), "icon_belt_muu_p4": (S7, 0, 1, None), "icon_belt_cung_p4": (S8, 0, 1, None),
    # P4 (tờ 5, 3×3): hàng 1 nhẫn, hàng 2 bao tay; giày P4 + bao tay P4 chien lấy tờ 7
    "icon_ring_chien_p4": (S5, 1, 0, None), "icon_ring_muu_p4": (S5, 1, 1, None), "icon_ring_cung_p4": (S5, 1, 2, None),
    "icon_glove_chien_p4": (S7, 3, 0, None), "icon_glove_muu_p4": (S8, (2, 0), (2, 1), None),   # AI vẽ 2 chiếc rời -> ghép đôi
    "icon_glove_cung_p4": (S5, 2, 2, None),
    "icon_boots_chien_p4": (S7, 2, 0, None), "icon_boots_muu_p4": (S7, 2, 1, None),
    "icon_boots_cung_p4": (S7, 2, 2, None),
}


def despill(rgba):
    """khử ánh magenta loang từ nền, theo hue 270°–345° (tím / hồng nền) — đỏ thật (≥ 345° hoặc < 15°) không đụng:
    bão hoà thấp -> xám trung tính hơi lạnh; bão hoà cao -> nâu sẫm (hue 15°), giữ độ sáng.
    Bộ icon trang bị không có món màu tím thật."""
    out = rgba.copy()
    rgb = rgba[..., :3].astype(float) / 255
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    hsv = np.array([colorsys.rgb_to_hsv(*p) for p in rgb.reshape(-1, 3)]).reshape(rgb.shape)
    hue = hsv[..., 0] * 360
    spill = (hue >= 270) & (hue < 345) & (rgba[..., 3] > 0) & (sat > 0.04)
    grey = spill & (sat < 0.4)
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    out[grey, 0] = (lum[grey] * 0.96 * 255).clip(0, 255)
    out[grey, 1] = (lum[grey] * 255).clip(0, 255)
    out[grey, 2] = (lum[grey] * 1.06 * 255).clip(0, 255)
    strong = spill & (sat >= 0.4)
    new = np.array([colorsys.hsv_to_rgb(15 / 360, min(ss, 0.7), vv) for ss, vv in zip(sat[strong], mx[strong])])
    if len(new):
        out[strong, :3] = (new * 255).round().astype(np.uint8)
    return out


def recolor(rgba, klass):
    """đỏ (hue 335..20, bão hoà > .3, trừ nét viền tối v < .25) -> hue màu hệ, giữ độ sáng."""
    out = rgba.copy()
    rgb = rgba[..., :3].astype(float) / 255
    flat = rgb.reshape(-1, 3)
    hsv = np.array([colorsys.rgb_to_hsv(*p) for p in flat]).reshape(rgb.shape)
    h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    m = ((h > 335) | (h < 20)) & (s > 0.3) & (v > 0.25) & (rgba[..., 3] > 0)
    nh = HUE[klass] / 360
    new = np.array([colorsys.hsv_to_rgb(nh, ss * 0.85, min(1, vv * 1.1)) for ss, vv in zip(s[m], v[m])])
    out[m, :3] = (new * 255).round().astype(np.uint8)
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[1:])
    for name, (sheet, r, c, rc) in MAP.items():
        if only and name not in only:
            continue
        if isinstance(r, tuple):              # cặp món rời (2 chiếc găng) -> ghép cạnh nhau, chiếc phải lệch xuống
            a, b = crop(str(sheet), *r), crop(str(sheet), *c)
            h = max(a.shape[0], b.shape[0] + a.shape[0] // 8)
            pair = np.zeros((h, a.shape[1] + b.shape[1] - a.shape[1] // 6, 4), np.uint8)
            pair[:a.shape[0], :a.shape[1]] = a
            x0, y0 = a.shape[1] - a.shape[1] // 6, a.shape[0] // 8
            m = b[..., 3] > 0
            pair[y0:y0 + b.shape[0], x0:x0 + b.shape[1]][m] = b[m]
            obj = despill(pair)
        else:
            obj = despill(crop(str(sheet), r, c))
        if rc:
            obj = recolor(obj, rc)
        cell = add_outer_outline(place(obj, 128, 112), 2)
        c2, c1 = finish(cell, 64)
        Image.fromarray(c2, "RGBA").save(OUT / f"{name}@2x.png")
        Image.fromarray(c1, "RGBA").save(OUT / f"{name}.png")
    print(len(MAP), "icon trong MAP")


if __name__ == "__main__":
    main()
