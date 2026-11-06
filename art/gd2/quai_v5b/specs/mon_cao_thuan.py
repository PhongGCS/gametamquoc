"""
Spec rig — mon_cao_thuan (Cao Thuận, TINH ANH vùng 4 cấp 80, tướng Hãm Trận Doanh của Lữ Bố). Rig = mon_thiet_ve_dong_gia
(giáp nặng, nhánh quai_v3, chỉ đọc) + ảnh nano sửa (giáp sắt đen dây đỏ sẫm, mũ sắt tua đỏ sẫm, ria + râu ngắn) đã căn:
work/rgba/cao_thuan_<dir>_a.png + khiên Hãm Trận chữ 陷 (tools/acc4.py, xương 'shield' con của tay không cầm vũ khí).
Vũ khí: thương (w_thuong). Đòn: đâm thương; skill: xung phong khiên (8f, frame 6 = húc khiên).
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[1] / "quai_v3/specs"))
from elite_common import RGBA, anim_list, derive, skill_shield, thrust  # noqa: E402
import mon_thiet_ve_dong_gia as B  # noqa: E402

CODE = "mon_cao_thuan"
POLYS = {
    "down": {"head": [(120, 0), (720, 0), (720, 495), (600, 495), (525, 522), (500, 560), (460, 580), (300, 580),
                      (255, 545), (230, 505), (120, 505)]},
    "up": {"head": [(150, 0), (780, 0), (780, 516), (150, 516)]},
    "side": {"head": [(80, 0), (820, 0), (820, 640), (640, 640), (560, 562), (500, 540), (400, 520), (320, 515),
                      (290, 562), (80, 562)]},
}
LAYERS = {
    "down": [("shield", "acc_cao_thuan_down_shield.png", 7, "shield")],
    "up": [("shield", "acc_cao_thuan_up_shield.png", 4, "shield")],
    "side": [("shield", "acc_cao_thuan_side_shield.png", 5, "shield")],
}
BONES = {
    "down": {"shield": ("arm_r", (680, 800))},
    "up": {"shield": ("arm_l", (200, 790))},
    "side": {"shield": ("arm_f", (560, 765))},
}
ROLE = {"down": {"dtilt": -25}, "up": {"dtilt": 0}, "side": {"tilt": -30}}
DIRS = derive(B.DIRS, "cao_thuan", str(RGBA / "w_thuong.png"), 0.78, 0.72, LAYERS, POLYS, ROLE, BONES)
ANIM_LIST = anim_list(thrust, skill_shield)
ANIMS = {d: ANIM_LIST for d in DIRS}
