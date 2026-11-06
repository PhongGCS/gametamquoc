"""mon_quy_binh_phu_chu — Quỷ Binh Phù Chú (H, cận chiến, lính giấy). Ánh xạ rig khan_vang (h_common), vũ khí w_paper_sabre_v1."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from h_common import remap, anim_list, finalize, W  # noqa: E402

CODE = "mon_quy_binh_phu_chu"
WP, ATK, DIE = W("w_paper_sabre_v1", 0.42, 0.88, "chop")
DIRS = finalize({
    "down": remap("down", "quy_binh_down_v1.png", {"x": [210, 285, 438, 591, 668], "y": [98, 565, 950, 1119]}, weapon=WP["down"]),
    "up": remap("up", "quy_binh_up_v2.png", {"x": [220, 294, 445, 597, 674], "y": [74, 555, 950, 1133]}, weapon=WP["up"]),
    "side": remap("side", "quy_binh_side_v1.png", {"x": [336, 436, 545], "y": [142, 580, 990, 1142]}, weapon=WP["side"]),
})
ANIM_LIST = anim_list(ATK, DIE)
ANIMS = {d: ANIM_LIST for d in DIRS}
