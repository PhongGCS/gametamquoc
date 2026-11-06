"""
Spec rig giáp P5 / P6 cho cung_nam, cung_nu (nhánh P56-cung; copy P34-cung) — như gear/specs/gear_common.py, ảnh nguồn ở
gear/P56/cung/work/rgba. Đa giác / xương / animation NGUYÊN của art/rig/specs/hero_<hero>.py; chỉ thay ảnh gốc +
khoá cỡ người / gốc chân (fig_h / feet_y đo trên ảnh rig gốc) + crop_full (lưới lấy mẫu cố định giữa các biến thể).
Biến thể: face (sheet giáp) · full (+mũ) · bow (xem trước: +mũ, cầm cung cùng phẩm của nhánh A) ·
maska / maskb (vũ khí = khối vuông màu A / B) · maskonly (chỉ khối A) -> lớp fg.
hair (giáp + đầu gốc không mũ) -> lớp tóc riêng theo giáp hair_<hero>_<p>_<dir>.
"""
import copy
import importlib.util
from pathlib import Path

A = Path(__file__).resolve().parents[4]          # art/
HERE = Path(__file__).resolve().parents[1]
REF = {"cung_nam": {"down": (1038, 1127), "side": (1022, 1111), "up": (1028, 1117)},
       "cung_nu": {"down": (982, 1127), "side": (970, 1117), "up": (952, 1094)}}
BOW = {"p5": A / "gear/P56/weapon/work/rgba/weapon_cung_p5.png", "p6": A / "gear/P56/weapon/work/rgba/weapon_cung_p6.png"}


def make(hero, tier, variant):
    s = importlib.util.spec_from_file_location(f"hero_{hero}", A / f"rig/specs/hero_{hero}.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    src_var = "face" if variant.startswith("mask") else ("full" if variant == "bow" else variant)
    weapon = {"maska": HERE / "work/rgba/mask_a.png", "maskb": HERE / "work/rgba/mask_b.png",
              "maskonly": HERE / "work/rgba/mask_a.png", "bow": BOW[tier]}.get(variant)
    dirs = {}
    for d, D in m.DIRS.items():
        D = copy.deepcopy(D)
        D["src"] = str(HERE / f"work/rgba/{hero}_{tier}_{d}_{src_var}.png")
        D["fig_h"], D["feet_y"] = REF[hero][d]
        D["crop_full"] = True
        for p in D["parts"]:
            if p["name"] == "weapon":
                if weapon:
                    p["image"] = str(weapon)
                    if variant == "bow":            # bộ cung mới (nhánh A): cầm ở giữa thân
                        p["grip_frac"] = 0.50
                else:
                    p["visible"] = False
            elif variant == "maskonly":
                p["visible"] = False
        dirs[d] = D
    return m, dirs
