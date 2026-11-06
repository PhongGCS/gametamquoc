"""
art/gd2/icon_vfx/tools/make_icons_gd2.py — icon GĐ2 đợt A (64×64, không khung độ hiếm).

  cd server-hero-tam-quoc && uv run --python 3.12 --with pillow --with numpy --with scipy \
      python art/gd2/icon_vfx/tools/make_icons_gd2.py

Dùng lại pipeline art/icons/make_icons.py (cut → place 112/128 → viền ngoài 2 px → sắc mép → ép màu §6 → 64).
- quest_a_v1.png / chest_b_v1.png: tờ nano (AI xếp lệch lưới → toạ độ cắt đo tay trên ảnh 1184×864).
- the_ho_tich: xoá chữ Hán AI viết sai (giản thể / vô nghĩa), viết lại 籍 (hộ tịch) phồn thể bằng font.
- manh_than_binh: vẽ bằng script (mảnh lưỡi kiếm gãy, xám trắng trung tính để game đổi màu bằng modulate).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

HERE = Path(__file__).resolve().parent
NV = HERE.parent
ART = NV.parents[1]
sys.path.insert(0, str(ART / "icons"))
sys.path.insert(0, str(ART / "tools"))
import make_icons as MI  # noqa: E402
from process_sprite import add_outer_outline, remove_background  # noqa: E402

RAW = NV / "source" / "raw"
OUT = NV / "out"
MI.RAW = RAW
A, B = "quest_a_v1.png", "chest_b_v1.png"
FONT_CJK = str(ART / "ui" / "fonts" / "mashanzheng" / "MaShanZheng-Regular.ttf")  # OFL; quy tắc AD: không dùng font hệ thống

# id -> (tờ, vùng cắt, độ hiếm tham khảo cho ảnh duyệt)
ICONS = {
    "mat_ran": (A, (300, 20, 520, 250), "Thường"),
    "huyet_hac_ho": (A, (550, 30, 800, 255), "Thường"),
    "the_ho_tich": (A, (340, 270, 480, 510), "Thường"),
    "thuoc_giai_doc": (A, (30, 590, 250, 830), "Thường"),
    "ruong_p1": (B, (20, 30, 285, 265), "Thường"),
    "ruong_p2": (B, (290, 30, 555, 265), "Tốt"),
    "ruong_p3": (B, (575, 30, 840, 265), "Hiếm"),
    "ruong_p4": (B, (295, 600, 565, 835), "Hiếm"),
    "ruong_p5": (B, (585, 600, 850, 835), "Sử thi"),
    "ruong_p6": (B, (895, 600, 1165, 835), "Huyền thoại"),
    "manh_than_binh": (None, "script", "Hiếm"),
}


def cut_any(sheet, box):
    im = Image.open(RAW / sheet).convert("RGB").crop(box)
    rgb, fg, _ = remove_background(im)
    lab, n = ndimage.label(fg)
    if n > 1:  # giữ thành phần lớn nhất + thành phần không chạm mép vùng cắt
        sizes = ndimage.sum(fg, lab, range(1, n + 1))
        edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
        for k in range(1, n + 1):
            if (k in edge and sizes[k - 1] < 0.5 * sizes.max()) or sizes[k - 1] < 30:
                fg[lab == k] = False
    ys, xs = np.nonzero(fg)
    rgba = np.dstack([rgb, (fg * 255).astype(np.uint8)])
    return rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()


def fix_tag(rgba):
    """Xoá chữ AI trong lòng thẻ gỗ, tô màu gỗ, viết 籍 (phồn thể = giản thể) màu mực nâu đậm."""
    a = rgba[..., 3] > 0
    h, w = a.shape
    inner = ndimage.binary_erosion(a, iterations=7)
    lum = rgba[..., :3].astype(int).sum(-1) / 3
    ink = (lum < 150) & inner
    ink[: int(h * 0.20)] = False  # giữ lỗ xỏ dây phía trên
    ink = ndimage.binary_dilation(ink, iterations=2) & inner
    wood = inner & ~ink & (lum > 150)
    col = np.median(rgba[..., :3][wood], axis=0).astype(np.uint8)
    out = rgba.copy()
    out[ink, :3] = col
    # chữ 籍
    S = 4
    im = Image.fromarray(out, "RGBA").resize((w * S, h * S), Image.NEAREST)
    font = ImageFont.truetype(FONT_CJK, int(w * 0.80 * S))
    ImageDraw.Draw(im).text((w * S / 2, h * 0.58 * S), "籍", font=font, fill=(0x2A, 0x1A, 0x12, 255), anchor="mm")
    im = im.resize((w, h), Image.LANCZOS)
    o = np.asarray(im).copy()
    o[..., 3] = rgba[..., 3]
    return o


def shard():
    """Mảnh thần binh: mảnh lưỡi kiếm gãy chéo (dưới-trái → trên-phải), xám trắng trung tính, cel 2 tông."""
    S = 8
    Wd = 128 * S
    im = Image.new("RGBA", (Wd, Wd), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # toạ độ trong hệ 128 (trục lưỡi chéo 45°)
    outline = [(18, 100), (24, 86), (20, 80), (34, 70), (32, 62), (48, 56), (50, 46), (66, 40), (72, 28),
               (90, 22), (110, 10), (104, 32), (96, 46), (100, 52), (84, 60), (80, 72), (66, 76), (64, 86), (48, 90),
               (40, 104), (30, 98)]
    light = [(22, 96), (26, 86), (23, 81), (35, 72), (34, 64), (49, 58), (51, 48), (67, 42), (73, 30), (90, 25),
             (106, 14), (60, 62), (44, 78), (34, 90)]
    ridge = [(30, 92), (104, 16)]

    def P(pts):
        return [(x * S, y * S) for x, y in pts]

    d.polygon(P(outline), fill=(172, 174, 177, 255))           # tông tối (bạc xám)
    d.polygon(P(light), fill=(220, 227, 234, 255))             # tông sáng
    d.line(P(ridge), fill=(255, 255, 255, 255), width=int(2.2 * S))  # sống lưỡi sáng
    for (x, y) in ((86, 28), (44, 74)):                         # lấp lánh
        r = 3.2 * S
        d.polygon([(x * S, y * S - r), (x * S + r * .35, y * S), (x * S, y * S + r), (x * S - r * .35, y * S)],
                  fill=(255, 255, 255, 255))
        d.polygon([(x * S - r, y * S), (x * S, y * S - r * .35), (x * S + r, y * S), (x * S, y * S + r * .35)],
                  fill=(255, 255, 255, 255))
    # vết nứt (đường gãy) tối
    d.line(P([(66, 40), (70, 52), (78, 56)]), fill=(0x2A, 0x1A, 0x12, 255), width=int(1.6 * S))
    d.line(P([(34, 70), (42, 78), (48, 76)]), fill=(0x2A, 0x1A, 0x12, 255), width=int(1.4 * S))
    d.line(P(outline + [outline[0]]), fill=(0x2A, 0x1A, 0x12, 255), width=int(3 * S), joint="curve")
    sm = np.asarray(im.resize((128, 128), Image.LANCZOS)).copy()
    ys, xs = np.nonzero(sm[..., 3] > 0)
    return sm[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for iid, (sh, box, _) in ICONS.items():
        if box == "script":
            obj = shard()
        else:
            obj = cut_any(sh, box)
            if iid == "the_ho_tich":
                obj = fix_tag(obj)
        cell = MI.place(obj, 128, 112)
        cell = add_outer_outline(cell, 2)
        c2, c1 = MI.finish(cell, 64)
        Image.fromarray(c2, "RGBA").save(OUT / f"icon_{iid}@2x.png")
        Image.fromarray(c1, "RGBA").save(OUT / f"icon_{iid}.png")
        print(iid, obj.shape[:2])


if __name__ == "__main__":
    main()
