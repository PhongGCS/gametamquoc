"""
Spec rig — mon_van_su (Văn Sửu, TINH ANH vùng 5 cấp 105, thượng tướng Hà Bắc ngang tài Nhan Lương). Rig = mon_thiet_ve_dong_gia
(nhánh quai_v3, chỉ đọc) + ảnh nano sửa (giáp thép dây lam đậm, mũ thép chóp nhọn + cánh, ria rủ + râu dê) đã căn:
work/rgba/van_su_<dir>_a.png. Vũ khí: thương dài (w_thuong). Đòn: đâm thương (thrust); skill: đâm xung phong (skill_charge, 8f, frame 6 trúng).
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[1] / "quai_v3/specs"))
from elite_common import RGBA, anim_list, derive, skill_charge, thrust  # noqa: E402
import mon_thiet_ve_dong_gia as B  # noqa: E402

CODE = "mon_van_su"
POLYS = {
    "down": {"head": [(120, 0), (720, 0), (720, 495), (600, 495), (525, 522), (500, 560), (460, 580), (300, 580),
                      (255, 545), (230, 505), (120, 505)]},
    "up": {"head": [(150, 0), (780, 0), (780, 516), (150, 516)]},
    "side": {"head": [(80, 0), (820, 0), (820, 640), (640, 640), (560, 562), (500, 540), (400, 520), (320, 515),
                      (290, 562), (80, 562)]},
}
ROLE = {"down": {"dtilt": -25}, "up": {"dtilt": 0}, "side": {"tilt": -30}}
DIRS = derive(B.DIRS, "van_su", str(RGBA / "w_thuong.png"), 0.84, 0.72, {}, POLYS, ROLE)
ANIM_LIST = anim_list(thrust, skill_charge)
ANIMS = {d: ANIM_LIST for d in DIRS}
