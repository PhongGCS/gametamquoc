"""
gear/icon2/tools/make2.py — đánh bóng icon (2026-11-06): đai lưng P2–P4 dáng DẸT có khoá + dây chuyền P1 (nanh hổ gỗ)
khác hẳn ngọc bội P1. Dùng lại hàm của nhánh C (cắt theo khối, khử ánh magenta, đổi màu hệ, đặt ô, ép màu).

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/icon2/tools/make2.py
"""
import sys
from pathlib import Path

from PIL import Image

ART = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ART / "gear/C/tools"))
import make as cm  # noqa: E402
from objects import crop, find  # noqa: E402
from process_sprite import add_outer_outline  # noqa: E402

R = ART / "gear/icon2/raw"
OUT = ART / "gear/icon2/out"
B, N = str(R / "belts_v1.png"), str(R / "neck_p1_v1.png")
# tờ đai: AI vẽ 4 hàng × 3 cột (hàng 0 thừa) — hàng 1 chien (đỏ), 2 muu (lam/trắng), 3 cung (xanh lá); cột = P2, P3, P4
MAP = {
    "icon_belt_chien_p2": (B, 1, 0, None), "icon_belt_chien_p3": (B, 1, 1, None), "icon_belt_chien_p4": (B, 1, 2, None),
    "icon_belt_muu_p2": (B, 2, 0, None), "icon_belt_muu_p3": (B, 2, 1, None), "icon_belt_muu_p4": (B, 2, 2, "muu"),
    "icon_belt_cung_p2": (B, 3, 0, None), "icon_belt_cung_p3": (B, 3, 1, None), "icon_belt_cung_p4": (B, 3, 2, None),
    "icon_neck_p1": (N, 0, 0, None),
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for s in (B, N):
        print(s.split("/")[-1], [(r, c) for r, c, _, _ in find(s)[3]])
    for name, (sheet, r, c, rc) in MAP.items():
        obj = cm.despill(crop(sheet, r, c))
        if rc:
            obj = cm.recolor(obj, rc)
        cell = add_outer_outline(cm.place(obj, 128, 112), 2)
        c2, c1 = cm.finish(cell, 64)
        Image.fromarray(c2, "RGBA").save(OUT / f"{name}@2x.png")
        Image.fromarray(c1, "RGBA").save(OUT / f"{name}.png")
    print(len(MAP), "icon")


if __name__ == "__main__":
    main()
