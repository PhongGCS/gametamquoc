"""
art/icons/make_icons.py — cắt tờ icon AI (nền magenta) thành icon vật phẩm 64×64 và icon kỹ năng 96×96.

  uv run --python 3.12 --with pillow --with numpy --with scipy python art/icons/make_icons.py

Icon vật phẩm: KHÔNG vẽ khung độ hiếm (client item_slot.gd tự vẽ viền màu độ hiếm quanh icon).
Icon kỹ năng: đĩa tròn màu theo nguyên tố (STYLE §6) + biểu tượng; góc trong suốt vì nút kỹ năng
(touch_button.gd) là hình tròn.
Làm ở @2x rồi thu về 1x; ép màu bảng §6 (process_sprite.palette_from_style_guide).
"""

import colorsys
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / "tools"))
from process_sprite import (add_outer_outline, palette_from_style_guide, remove_background,  # noqa: E402
                            resize_premult, sharpen_alpha, snap_to_palette)

RAW = HERE / "source" / "raw"
OUT_I = HERE / "out" / "items"
OUT_S = HERE / "out" / "skills"
OUTLINE = (0x2A, 0x1A, 0x12)


def g(c, r, n=4, S=1024):
    """ô (cột c, hàng r) của lưới n×n."""
    w = S // n
    return (c * w, r * w, (c + 1) * w, (r + 1) * w)


A, B, C, D, SK = "items_a_v1.png", "items_b_v1.png", "items_c_v1.png", "fix_d_v1.png", "skills_v1.png"

# id -> (tờ, vùng cắt, độ hiếm)
ITEMS = {
    "binh_hp": (A, g(0, 0), "Thường"), "binh_hp2": (A, g(1, 0), "Tốt"), "binh_mp": (A, g(2, 0), "Thường"),
    "kiem_go": (A, g(3, 0), "Thường"),
    "dao_sat": (A, g(0, 1), "Thường"), "quat_long": (A, g(1, 1), "Thường"), "cung_go": (A, g(2, 1), "Thường"),
    "dao_tinh_cuong": (A, g(3, 1), "Hiếm"),
    "quat_bat_quai": (A, g(0, 2), "Hiếm"), "cung_truc": (A, g(1, 2), "Hiếm"), "thanh_long_dao": (A, g(2, 2), "Sử thi"),
    "vu_phien": (A, g(3, 2), "Sử thi"),
    "ban_vuong_cung": (A, g(0, 3), "Sử thi"), "ao_vai": (A, g(1, 3), "Thường"), "ao_giap_da": (A, g(2, 3), "Tốt"),
    "giap_sat": (A, g(3, 3), "Hiếm"),
    "mu_vai": (B, g(0, 0), "Thường"), "mu_sat": (B, g(1, 0), "Tốt"), "giay_vai": (B, g(2, 0), "Thường"),
    "giay_da": (B, g(3, 0), "Tốt"),
    "nhan_dong": (B, g(0, 1), "Tốt"), "nhan_ngoc": (B, g(1, 1), "Hiếm"), "quang_sat": (B, g(2, 1), "Thường"),
    "quang_dong": (B, g(3, 1), "Thường"),
    "go": (B, g(0, 2), "Thường"), "thao_duoc": (B, g(1, 2), "Thường"), "da_thu": (B, g(2, 2), "Thường"),
    "nanh_soi": (B, g(3, 2), "Tốt"),
    "da_cuong_hoa": (B, g(0, 3), "Hiếm"), "khan_vang": (B, g(1, 3), "Thường"), "dan_linh_chi": (B, g(2, 3), "Hiếm"),
    "go_co_thu": (C, (0, 0, 280, 240), "Hiếm"), "ngoc_bich": (C, (290, 0, 490, 240), "Hiếm"),
    "huyen_thiet": (C, (510, 0, 760, 240), "Hiếm"), "linh_chi": (C, (0, 260, 260, 490), "Hiếm"),
    "da_cuong_hoa_cao": (D, g(1, 0, 2), "Hiếm"), "huyet_ngoc": (D, g(0, 0, 2), "Sử thi"),
    "ngua_nau": (C, (0, 770, 260, 1000), "Tốt"), "ngua_o": (C, (510, 770, 770, 1000), "Hiếm"),
    "xich_tho": (C, (770, 770, 1024, 1000), "Huyền thoại"),
}
RARITY = {"Thường": "#E8E4D8", "Tốt": "#5FC95F", "Hiếm": "#4AA3FF", "Sử thi": "#B36BFF", "Huyền thoại": "#FF9A2E"}

# nguyên tố: (lõi sáng, màu chính, viền tối) — STYLE §6 "Hiệu ứng kỹ năng"
EL = {
    "Chém": ("#FFFFFF", "#FFE2B0", "#C9873A"),
    "Buff vàng": ("#FFF6C8", "#FFD34D", "#C9873A"),
    "Lửa": ("#FFF1B0", "#FF7A2A", "#B8321A"),
    "Sét": ("#FFFFFF", "#8FD3FF", "#3A6EA5"),
    "Hồi máu": ("#F0FFE0", "#7EE07E", "#2E8B57"),
    "Trận pháp": ("#F4E6FF", "#B36BFF", "#5A2E8F"),
    "Tên, gió": ("#E8FFFF", "#6FE3FF", "#2A8FA8"),
}
# id -> (tờ, vùng cắt, nguyên tố, tên)
SKILLS = {
    "c_basic": (SK, g(0, 0), "Chém", "Chém"),
    "c_1": (SK, g(1, 0), "Chém", "Hoành Tảo Thiên Quân"),
    "c_2": (SK, g(3, 0), "Chém", "Đột Kích"),
    "c_3": (D, g(1, 1, 2), "Buff vàng", "Thiết Bích"),
    "c_4": (D, g(0, 1, 2), "Chém", "Bá Vương Nộ"),
    "m_basic": (SK, g(1, 1), "Buff vàng", "Phù Chú"),
    "m_1": (SK, g(2, 1), "Lửa", "Hỏa Kế"),
    "m_2": (SK, g(3, 1), "Sét", "Lôi Kích"),
    "m_3": (SK, g(0, 2), "Hồi máu", "Hồi Xuân"),
    "m_4": (SK, g(1, 2), "Trận pháp", "Bát Trận Đồ"),
    "k_basic": (SK, "arrow", "Tên, gió", "Bắn Tên"),
    "k_1": (SK, g(3, 2), "Tên, gió", "Liên Tiễn"),
    "k_2": (SK, g(0, 3), "Tên, gió", "Tiễn Vũ"),
    "k_3": (SK, g(1, 3), "Tên, gió", "Ưng Nhãn"),
    "k_4": (SK, g(2, 3), "Tên, gió", "Xuyên Vân Tiễn"),
}

_, PAL = palette_from_style_guide()
_sheets = {}


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hl(h):
    """tông sáng theo §5 (cùng công thức palette_from_style_guide)."""
    r, gg, b = (c / 255 for c in hexrgb(h))
    hh, ll, ss = colorsys.rgb_to_hls(r, gg, b)
    return tuple(round(c * 255) for c in colorsys.hls_to_rgb(hh, min(1, ll + (1 - ll) * 0.35), ss))


def cut(sheet, box):
    """vùng cắt -> RGBA đã xoá nền, cắt sát."""
    if sheet not in _sheets:
        _sheets[sheet] = Image.open(RAW / sheet).convert("RGB")
    im = _sheets[sheet].crop(box)
    rgb, fg, _ = remove_background(im)
    # bỏ mảnh vật ô bên cạnh lọt vào vùng cắt: thành phần nhỏ chạm mép vùng cắt
    lab, n = ndimage.label(fg)
    if n > 1:
        sizes = ndimage.sum(fg, lab, range(1, n + 1))
        edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
        for k in edge:
            if sizes[k - 1] < 0.2 * sizes.max():
                fg[lab == k] = False
    ys, xs = np.nonzero(fg)
    rgba = np.dstack([rgb, (fg * 255).astype(np.uint8)])
    return rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def single_arrow():
    """k_basic: lấy mũi tên giữa của Tiễn Vũ (cắm thẳng xuống) rồi xoay hướng lên-phải."""
    rgba = cut(SK, g(0, 3))
    lab, n = ndimage.label(rgba[..., 3] > 0)
    objs = ndimage.find_objects(lab)
    cx = [((s[1].start + s[1].stop) / 2, i) for i, s in enumerate(objs) if (s[0].stop - s[0].start) > 80]
    cx.sort()
    i = cx[len(cx) // 2][1]
    sl = objs[i]
    one = rgba[sl].copy()
    one[lab[sl] != i + 1] = 0
    im = Image.fromarray(one, "RGBA").rotate(135, resample=Image.BICUBIC, expand=True)
    a = np.asarray(im).copy()
    ys, xs = np.nonzero(a[..., 3] > 0)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def plain_center(obj, r=41):
    """m_4: thay thái cực (biểu tượng đời Tống, không hợp bối cảnh Hán) ở giữa đồ hình bằng lõi sáng trơn:
    viền #2A1A12, lòng tím tối, quầng tím, lõi sáng — giữ nguyên 8 quẻ xung quanh."""
    h, w = obj.shape[:2]
    S = 4
    im = Image.fromarray(obj, "RGBA").resize((w * S, h * S), Image.NEAREST)
    d = ImageDraw.Draw(im)
    cx, cy = w * S / 2, h * S / 2
    for rr, col in ((r, OUTLINE), (r - 4, hexrgb("#5A2E8F")), (r - 13, hexrgb("#B36BFF")),
                    (r - 24, hexrgb("#F4E6FF"))):
        d.ellipse((cx - rr * S, cy - rr * S, cx + rr * S, cy + rr * S), fill=col + (255,))
    return np.asarray(im.resize((w, h), Image.LANCZOS)).copy()


def place(obj, size2x, fit2x):
    s = min(fit2x / obj.shape[0], fit2x / obj.shape[1])
    w, h = max(1, round(obj.shape[1] * s)), max(1, round(obj.shape[0] * s))
    small = resize_premult(obj, (w, h))
    cell = np.zeros((size2x, size2x, 4), np.uint8)
    y0, x0 = (size2x - h) // 2, (size2x - w) // 2
    cell[y0:y0 + h, x0:x0 + w] = small
    return cell


def snap(rgba):
    return np.dstack([snap_to_palette(rgba[..., :3], rgba[..., 3], PAL), rgba[..., 3]])


def finish(cell2x, size1x):
    cell2x = snap(sharpen_alpha(cell2x))
    one = sharpen_alpha(resize_premult(cell2x, (size1x, size1x)), gain=1.6)
    return cell2x, snap(one)


def over(dst, src):
    """alpha-over (straight alpha)."""
    da, sa = dst[..., 3:4] / 255.0, src[..., 3:4] / 255.0
    oa = sa + da * (1 - sa)
    rgb = (src[..., :3] * sa + dst[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-4)
    return np.dstack([rgb, oa * 255]).clip(0, 255).astype(np.uint8)


def disc(size2x, el):
    """đĩa nền icon kỹ năng @2x: viền #2A1A12, vành màu chính, lòng màu tối + mảng sáng trên-trái (cel 2 tông)."""
    core, main, dark = EL[el]
    S = size2x * 4  # siêu lấy mẫu cho mép tròn mịn
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S / 2
    k = S / size2x

    def circ(r, col, dx=0, dy=0):
        d.ellipse((c + dx - r * k, c + dy - r * k, c + dx + r * k, c + dy + r * k), fill=col)

    R = size2x / 2 - 1
    circ(R, OUTLINE + (255,))
    circ(R - 6, hexrgb(main) + (255,))          # vành
    circ(R - 13, OUTLINE + (255,))              # nét trong mảnh
    circ(R - 16, hexrgb(dark) + (255,))         # lòng: tông tối
    # mảng sáng trên-trái: giao của lòng với đĩa lệch lên-trái -> tông sáng của màu tối
    lit = Image.new("L", (S, S), 0)
    ImageDraw.Draw(lit).ellipse((c - (R - 16) * k, c - (R - 16) * k, c + (R - 16) * k, c + (R - 16) * k), fill=255)
    m2 = Image.new("L", (S, S), 0)
    off = 22 * k
    ImageDraw.Draw(m2).ellipse((c - off - (R - 16) * k, c - off - (R - 16) * k,
                                c - off + (R - 16) * k, c - off + (R - 16) * k), fill=255)
    lit = Image.fromarray(np.minimum(np.asarray(lit), np.asarray(m2)))
    im.paste(Image.new("RGBA", (S, S), hl(dark) + (255,)), (0, 0), lit)
    # chấm sáng nhỏ trên vành (highlight kim loại)
    d.ellipse((c - 0.62 * R * k - 5 * k, c - 0.62 * R * k - 5 * k, c - 0.62 * R * k + 5 * k, c - 0.62 * R * k + 5 * k),
              fill=hexrgb(core) + (255,))
    small = im.resize((size2x, size2x), Image.LANCZOS)
    return np.asarray(small).copy()


def main():
    OUT_I.mkdir(parents=True, exist_ok=True)
    OUT_S.mkdir(parents=True, exist_ok=True)
    for iid, (sh, box, _) in ITEMS.items():
        obj = cut(sh, box)
        cell = place(obj, 128, 112)
        cell = add_outer_outline(cell, 2)
        c2, c1 = finish(cell, 64)
        Image.fromarray(c2, "RGBA").save(OUT_I / f"icon_{iid}@2x.png")
        Image.fromarray(c1, "RGBA").save(OUT_I / f"icon_{iid}.png")
    for sid, (sh, box, el, _) in SKILLS.items():
        obj = single_arrow() if box == "arrow" else cut(sh, box)
        if sid == "m_4":
            obj = plain_center(obj)
        sym = add_outer_outline(place(obj, 192, 124), 3)
        cell = over(disc(192, el), sym)
        c2, c1 = finish(cell, 96)
        Image.fromarray(c2, "RGBA").save(OUT_S / f"skill_{sid}@2x.png")
        Image.fromarray(c1, "RGBA").save(OUT_S / f"skill_{sid}.png")
    print(len(ITEMS), "item icons,", len(SKILLS), "skill icons")


if __name__ == "__main__":
    main()
