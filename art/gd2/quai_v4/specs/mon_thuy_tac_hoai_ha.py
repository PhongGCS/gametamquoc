"""
Spec rig — mon_thuy_tac_hoai_ha (Thủy Tặc Hoài Hà, H đánh xa, vùng 4 cấp 60). Ảnh gốc work/rgba/thuy_tac_hoai_ha_<dir>_rig.png
(nano down, pro up/side). Lao móc w_lao_moc.png (nano). Đòn: ném lao qua vai (h_common.chop) — frame 4 = THẢ LAO:
lao trong tay ẩn ở frame 4–5 (scale ~0), đạn bay do nhánh icon_vfx_b vẽ (fx_mon_lao_moc).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, chop  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_thuy_tac_hoai_ha"
H = 94
WPN = str(RGBA / "w_lao_moc.png")
W_H, W_GRIP = 0.78, 0.7
DT, ST = -10, -25
S = lambda d: str(RGBA / f"thuy_tac_hoai_ha_{d}_rig.png")  # noqa: E731

DOWN = front("down", S("down"), {
    "feet": (435, 1115), "neck": (545, 553, 300, 530),
    "al": (198, 312, 296, 270, 600, 730, 868), "ar": (672, 525, 568, 594, 595, 740, 905),
    "sl": (305, 615), "sr": (540, 608), "hand": (235, 830),
    "hip_y": 890, "crotch_x": 432, "lx": (272, 592)}, H, WPN, W_H, W_GRIP, DT)

UP = front("up", S("up"), {
    "feet": (455, 1115), "neck": (545, 548, 330, 570),
    "al": (212, 328, 302, 292, 595, 740, 878), "ar": (698, 545, 600, 640, 595, 760, 912),
    "sl": (320, 612), "sr": (560, 610), "hand": (662, 870),
    "hip_y": 900, "crotch_x": 445, "lx": (282, 612)}, H, WPN, W_H, W_GRIP, DT)

SIDE = side(S("side"), {
    "feet": (440, 1143), "head": (450, 545),
    "head_poly": [(100, 20), (800, 20), (800, 600), (620, 600), (520, 580), (470, 545), (360, 540), (100, 540)],
    "sh": (370, 620), "hand": (405, 880),
    "arm_poly": [(308, 585), (440, 585), (445, 700), (420, 780), (448, 840), (448, 938), (355, 938), (338, 840),
                 (316, 760)],
    "hip_y": 950, "split_x": 445, "lb": (300, 445), "lf": (445, 560),
    "lb_poly": [(300, 950), (445, 950), (445, 1030), (482, 1082), (482, 1152), (300, 1152)],
    "lf_poly": [(445, 950), (560, 950), (560, 1088), (482, 1082), (445, 1030)],
    "torso_fill": [[(310, 590), (445, 590), (445, 945), (310, 945)], [(360, 520), (620, 520), (620, 600), (360, 600)]],
}, H, WPN, W_H, W_GRIP, ST, wz=7)


def throw(f, n, role):
    fr = chop(f, n, role)
    if role["dir"] == "side" and f in (1, 2, 3):  # giơ lao qua vai, mũi hướng tới trước -> phóng ngang (lao dài)
        arm, world = [None, 100, 140, 60][f], [None, 0, 12, 92][f]
        fr["bones"]["arm_n"]["r"] = arm
        fr["bones"]["weapon"]["r"] = (world - arm - role.get("tilt", 0) + 180) % 360 - 180
    if role["dir"] != "side" and f in (1, 2):    # lao giơ qua đầu: rút ngắn phối cảnh (không chạm mép trên)
        fr["bones"]["weapon"]["sy"] = 0.75
    if f >= 4:                                   # đã thả lao
        fr["bones"].setdefault("weapon", {}).update({"sx": 0.02, "sy": 0.02})
    return fr


DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(throw)
ANIMS = {d: ANIM_LIST for d in DIRS}
