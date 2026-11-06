"""
Spec rig — mon_hoa_hung (Hoa Hùng, TINH ANH vùng 3 cấp 37). Rig = mon_thiet_ve_dong_gia (giáp nặng, nhánh quai_v3,
chỉ đọc spec + ảnh) + ảnh nano sửa (chùm lông đỏ trên mũ, giáp sơn đỏ viền đồng, râu quai nón) đã căn:
work/rgba/hoa_hung_<dir>_a.png + áo choàng đỏ viền đồng (tools/acc.py). Vũ khí: đại đao (w_dai_dao = cắt từ
w_guandao nhánh gốc). Đòn: bổ đao (chop); skill: đại đao xoáy trảm (xoay đao 1 vòng rồi bổ).
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[1] / "quai_v3/specs"))
from elite_common import RGBA, anim_list, chop, derive, skill_spin  # noqa: E402
import mon_thiet_ve_dong_gia as B  # noqa: E402

CODE = "mon_hoa_hung"
POLYS = {
    "down": {"head": [(120, 0), (720, 0), (720, 495), (600, 495), (525, 522), (500, 560), (460, 580), (300, 580),
                      (255, 545), (230, 505), (120, 505)]},
    "up": {"head": [(150, 0), (780, 0), (780, 516), (150, 516)]},
    "side": {"head": [(80, 0), (820, 0), (820, 640), (640, 640), (560, 562), (500, 540), (400, 520), (320, 515),
                      (290, 562), (80, 562)]},
}
LAYERS = {
    "down": [("cape", "acc_hoa_hung_down_cape.png", -1)],
    "up": [("cape", "acc_hoa_hung_up_cape.png", 6)],
    "side": [("cape", "acc_hoa_hung_side_cape.png", -1)],
}
ROLE = {"down": {"dtilt": -25}, "up": {"dtilt": 0}, "side": {"tilt": -30}}
DIRS = derive(B.DIRS, "hoa_hung", str(RGBA / "w_dai_dao.png"), 0.64, 0.68, LAYERS, POLYS, ROLE)
ANIM_LIST = anim_list(chop, skill_spin)
ANIMS = {d: ANIM_LIST for d in DIRS}
