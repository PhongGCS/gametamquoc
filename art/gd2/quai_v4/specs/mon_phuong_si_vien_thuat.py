"""
Spec rig — mon_phuong_si_vien_thuat (Phương Sĩ Viên Thuật, H phép vùng, vùng 4 cấp 85). Ảnh gốc work/rgba/phuong_si_vien_thuat_<dir>_rig.png
(nano down, pro up/side). Kiếm gỗ đào w_kiem_dao.png (nano). Đòn: vung kiếm (h_common.chop) — frame 4 = TUNG PHÉP
(fx nổ vùng do nhánh icon_vfx_b vẽ). Râu dài đi theo đầu (head_poly riêng).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, chop  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_phuong_si_vien_thuat"
H = 95
WPN = str(RGBA / "w_kiem_dao.png")
W_H, W_GRIP = 0.5, 0.78
DT, ST = -10, -20
S = lambda d: str(RGBA / f"phuong_si_vien_thuat_{d}_rig.png")  # noqa: E731

DOWN = front("down", S("down"), {
    "feet": (440, 1107), "neck": (545, 560, 300, 500),
    "head_poly": [(0, 0), (2000, 0), (2000, 545), (500, 545), (450, 580), (425, 650), (375, 724), (342, 690),
                  (308, 600), (298, 545), (0, 545)],
    "torso_fill": [[(300, 530), (455, 530), (455, 728), (300, 728)]],
    "al": (200, 305, 300, 285, 600, 720, 862), "ar": (662, 515, 545, 568, 590, 760, 895),
    "sl": (290, 615), "sr": (530, 610), "hand": (250, 830),
    "hip_y": 1030, "crotch_x": 440, "lx": (270, 572)}, H, WPN, W_H, W_GRIP, DT)

UP = front("up", S("up"), {
    "feet": (450, 1123), "neck": (548, 552, 330, 600),
    "al": (222, 332, 322, 302, 590, 720, 875), "ar": (672, 518, 540, 598, 590, 760, 905),
    "sl": (320, 615), "sr": (530, 610), "hand": (630, 870),
    "hip_y": 1038, "crotch_x": 430, "lx": (295, 602)}, H, WPN, W_H, W_GRIP, DT)

SIDE = side(S("side"), {
    "feet": (450, 1143), "head": (460, 545),
    "head_poly": [(100, 20), (800, 20), (800, 712), (590, 712), (528, 640), (518, 575), (470, 560), (400, 540),
                  (300, 520), (100, 520)],
    "sh": (390, 620), "hand": (405, 885),
    "arm_poly": [(330, 575), (420, 575), (430, 700), (445, 840), (450, 938), (358, 938), (298, 922), (293, 800),
                 (318, 700)],
    "hip_y": 1028, "split_x": 425, "lb": (330, 425), "lf": (425, 560),
    "lb_poly": [(330, 1028), (425, 1028), (425, 1075), (480, 1080), (480, 1150), (330, 1150)],
    "lf_poly": [(425, 1028), (560, 1028), (560, 1088), (480, 1080), (425, 1075)],
    "torso_fill": [[(295, 580), (452, 580), (452, 935), (295, 935)], [(400, 520), (600, 520), (600, 600), (400, 600)],
                   [(515, 560), (620, 560), (620, 712), (515, 712)]],
}, H, WPN, W_H, W_GRIP, ST, wz=7)

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(chop)
ANIMS = {d: ANIM_LIST for d in DIRS}
