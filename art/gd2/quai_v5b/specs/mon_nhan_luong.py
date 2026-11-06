"""
Spec rig — mon_nhan_luong (Nhan Lương, TINH ANH vùng 5 cấp 97, thượng tướng Hà Bắc của Viên Thiệu). Rig = mon_thiet_ve_dong_gia
(giáp nặng, nhánh quai_v3, chỉ đọc) + ảnh nano sửa (giáp vàng đất viền đồng, mũ đồng chùm lông vàng, râu quai nón đen) đã căn:
work/rgba/nhan_luong_<dir>_a.png. Vũ khí: đại đao (w_dai_dao, quai_v3b). Đòn: bổ đao (chop); skill: chém xoáy (skill_spin, 8f, frame 6 trúng).
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[1] / "quai_v3/specs"))
from elite_common import RGBA, anim_list, derive, chop, skill_spin  # noqa: E402
import mon_thiet_ve_dong_gia as B  # noqa: E402

CODE = "mon_nhan_luong"
POLYS = {
    "down": {"head": [(120, 0), (720, 0), (720, 495), (600, 495), (525, 522), (500, 560), (460, 580), (300, 580),
                      (255, 545), (230, 505), (120, 505)]},
    "up": {"head": [(150, 0), (780, 0), (780, 516), (150, 516)]},
    "side": {"head": [(80, 0), (820, 0), (820, 640), (640, 640), (560, 562), (500, 540), (400, 520), (320, 515),
                      (290, 562), (80, 562)]},
}
ROLE = {"down": {"dtilt": -25}, "up": {"dtilt": 0}, "side": {"tilt": -30}}
DIRS = derive(B.DIRS, "nhan_luong", str(RGBA / "w_dai_dao.png"), 0.64, 0.68, {}, POLYS, ROLE)
ANIM_LIST = anim_list(chop, skill_spin)
ANIMS = {d: ANIM_LIST for d in DIRS}
