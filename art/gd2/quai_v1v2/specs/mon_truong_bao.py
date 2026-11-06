"""mon_truong_bao — Trương Bảo, Địa Công Tướng Quân (tinh anh phép, vùng 2). Rig = mon_dao_si_hoang_can (khan_vang ánh xạ)
+ ĐỔI MÀU áo vàng -> đỏ sẫm (tools/recolor.py) + cờ lưng 地 + gậy chuông. Hàng 6 'skill' 8 frame: đại phép (cát bụi)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from h_common import add_flag, anim_list, finalize, remap, skill_cast8, W  # noqa: E402

CODE = "mon_truong_bao"
WP, ATK, DIE = W("w_bell_staff_v1", 0.55, 0.78, "staff")
DIRS = finalize({
    "down": add_flag(remap("down", "truong_bao_down.png", {"x": [217, 282, 425, 567, 647], "y": [57, 555, 955, 1089]},
                           weapon=WP["down"]), "w_flag_dia_v1", (560, 600), 0),
    "up": add_flag(remap("up", "truong_bao_up.png", {"x": [217, 284, 447, 611, 692], "y": [70, 560, 960, 1129]},
                         weapon=WP["up"]), "w_flag_dia_v1", (330, 610), 9),
    "side": add_flag(remap("side", "truong_bao_side.png", {"x": [309, 422, 542], "y": [53, 560, 1040, 1145]},
                           weapon=WP["side"]), "w_flag_dia_v1", (350, 640), 0, rot=-8),
})
ANIM_LIST = anim_list(ATK, DIE, skill=skill_cast8)
ANIMS = {d: ANIM_LIST for d in DIRS}
