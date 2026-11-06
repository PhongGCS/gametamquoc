"""mon_khan_vang_phu_thuy — Phù Thủy Khăn Vàng (H, phép vùng). Ánh xạ rig khan_vang (h_common), vũ khí w_bell_staff_v1."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from h_common import remap, anim_list, finalize, W  # noqa: E402

S = lambda n, poly: {"name": n, "bone": "head", "z": 2, "poly": poly}  # noqa: E731
def _nocut(D):
    for p in D["parts"]:
        if p["name"] in ("head", "scarf", "scarf_l", "scarf_r"):
            p["cut_outline"] = False
    return D


CODE = "mon_khan_vang_phu_thuy"
WP, ATK, DIE = W("w_bell_staff_v1", 0.72, 0.65, "staff")
DIRS = finalize({k: _nocut(v) for k, v in {
    "down": remap("down", "phu_thuy_down_v1.png", {"x": [196, 268, 415, 584, 650], "y": [90, 510, 900, 1112]}, weapon=WP["down"], extra_parts=[S("scarf_l", [(60, 470), (200, 470), (185, 640), (175, 830), (60, 830)]), S("scarf_r", [(660, 470), (840, 470), (840, 840), (680, 840), (665, 640)])]),
    "up": remap("up", "phu_thuy_up_v1.png", {"x": [200, 260, 425, 589, 665], "y": [90, 520, 905, 1125]}, weapon=WP["up"], extra_parts=[S("scarf_l", [(30, 450), (192, 450), (192, 890), (30, 890)]), S("scarf_r", [(640, 450), (830, 450), (830, 890), (668, 890), (668, 700), (655, 600)])]),
    "side": remap("side", "phu_thuy_side_v1.png", {"x": [330, 451, 580], "y": [142, 545, 960, 1131]}, weapon=WP["side"], extra_parts=[S("scarf", [(40, 470), (285, 470), (262, 930), (40, 930)])]),
}.items()})
for _d in ("down", "up"):
    DIRS[_d]["role"]["die_lift"] = 32      # khăn dài thò xuống khi nằm: nhấc cao hơn để không chạm đáy ô
ANIM_LIST = anim_list(ATK, DIE)
ANIMS = {d: ANIM_LIST for d in DIRS}
