"""mon_cung_thu_khan_vang — Cung Thủ Khăn Vàng (H, tầm xa). Ánh xạ rig khan_vang (h_common), vũ khí w_bow_v1."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from h_common import remap, anim_list, finalize, W  # noqa: E402

CODE = "mon_cung_thu_khan_vang"
WP, ATK, DIE = W("w_bow_v1", 0.55, 0.5, "bow")
DIRS = finalize({
    "down": remap("down", "cung_thu_down_v1.png", {"x": [193, 268, 420, 573, 657], "y": [54, 530, 895, 1130]}, weapon=WP["down"]),
    "up": remap("up", "cung_thu_up_v1.png", {"x": [208, 294, 440, 593, 675], "y": [56, 530, 900, 1126]}, weapon=WP["up"]),
    "side": remap("side", "cung_thu_side_v1.png", {"x": [372, 482, 600], "y": [146, 555, 960, 1121]}, weapon=WP["side"]),
})
ANIM_LIST = anim_list(ATK, DIE)
ANIMS = {d: ANIM_LIST for d in DIRS}
