"""mon_tin_do_thai_binh — Tín Đồ Thái Bình (H, phép yếu). Ánh xạ rig khan_vang (h_common). Không vũ khí: đánh = đẩy 2 tay phóng bùa."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from h_common import remap, anim_list, cast_hands, finalize  # noqa: E402

CODE = "mon_tin_do_thai_binh"
DIRS = finalize({
    "down": remap("down", "tin_do_down_v1.png", {"x": [210, 281, 430, 576, 654], "y": [108, 540, 895, 1101]}),
    "up": remap("up", "tin_do_up_v1.png", {"x": [226, 300, 455, 604, 678], "y": [106, 550, 900, 1112]}),
    "side": remap("side", "tin_do_side_v1.png", {"x": [326, 437, 565], "y": [133, 575, 960, 1144]}),
})
ANIM_LIST = anim_list(cast_hands)
ANIMS = {d: ANIM_LIST for d in DIRS}
