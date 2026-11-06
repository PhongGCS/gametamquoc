"""mon_dao_si_hoang_can — Đạo Sĩ Hoàng Cân (H, triệu hồi). Ánh xạ rig khan_vang (h_common), vũ khí w_peach_sword_v1."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from h_common import remap, anim_list, finalize, W  # noqa: E402

CODE = "mon_dao_si_hoang_can"
WP, ATK, DIE = W("w_peach_sword_v1", 0.45, 0.88, "staff")
DIRS = finalize({
    "down": remap("down", "dao_si_down_v1.png", {"x": [217, 282, 425, 567, 647], "y": [57, 555, 955, 1089]}, weapon=WP["down"]),
    "up": remap("up", "dao_si_up_v1.png", {"x": [217, 284, 447, 611, 692], "y": [70, 560, 960, 1129]}, weapon=WP["up"]),
    "side": remap("side", "dao_si_side_v1.png", {"x": [309, 422, 542], "y": [53, 560, 1040, 1145]}, weapon=WP["side"]),
})
ANIM_LIST = anim_list(ATK, DIE)
ANIMS = {d: ANIM_LIST for d in DIRS}
