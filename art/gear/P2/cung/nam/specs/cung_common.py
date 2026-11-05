"""
Spec rig giáp P1 cho cung_nam (nhánh B-cung) — như gear/specs/gear_common.py nhưng ảnh nguồn ở gear/P2/cung/nam/work/rgba.
Đa giác / xương / animation NGUYÊN của art/rig/specs/hero_cung_nam.py; chỉ thay ảnh gốc + khoá cỡ người / gốc chân
(fig_h / feet_y đo trên ảnh rig gốc buoc2/work/rgba).
Biến thể: face (sheet giáp) · full (+khăn) · hair (+đầu gốc) · bow (xem trước, cầm cung gốc) ·
maska / maskb (vũ khí = khối vuông màu A / B) · maskonly (chỉ khối A, mọi bộ phận khác ẩn) -> lớp fg.
"""
import copy
import importlib.util
from pathlib import Path

A = Path(__file__).resolve().parents[5]          # art/
HERE = Path(__file__).resolve().parents[1]
REF = {"down": (1038, 1127), "side": (1022, 1111), "up": (1028, 1117)}


def make(variant, weapon=None, only_weapon=False, show_weapon=False):
    s = importlib.util.spec_from_file_location("hero_cung_nam", A / "rig/specs/hero_cung_nam.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    src_var = "face" if variant.startswith("mask") else ("full" if variant == "bow" else variant)
    dirs = {}
    for d, D in m.DIRS.items():
        D = copy.deepcopy(D)
        D["src"] = str(HERE / f"work/rgba/cung_nam_p2_{d}_{src_var}.png")
        D["fig_h"], D["feet_y"] = REF[d]
        D["crop_full"] = True      # lưới lấy mẫu cố định: thân các biến thể giống hệt nhau (khoá tuỳ chọn trong rig_build)
        for p in D["parts"]:
            if p["name"] == "weapon":
                if weapon:
                    p["image"] = str(weapon)
                if not (weapon or show_weapon):
                    p["visible"] = False
            elif only_weapon:
                p["visible"] = False
        dirs[d] = D
    return m, dirs
