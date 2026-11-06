"""
Spec rig — mon_ha_hau_don (Hạ Hầu Đôn, TINH ANH vùng 6 cấp 127, tướng Tào một mắt). Rig = mon_thiet_ve_dong_gia
(nhánh quai_v3, chỉ đọc) + ảnh nano sửa (mũ thép xám chì chùm lông đen, giáp lá xám thép dây đen, áo lót lam đen,
BĂNG ĐEN BỊT MẮT PHẢI của nhân vật: down = mắt bên TRÁI ảnh; side quay phải = mắt nhìn thấy; up = dây buộc sau gáy)
đã căn: work/rgba/ha_hau_<dir>_a.png. Vũ khí: thương cán đen (w_thuong_den = w_thuong đổi cán đỏ -> đen, tools/recolor_wpn.py). Đòn: đâm (thrust); skill: xung phong (skill_charge, 8f, frame 6 trúng).
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[1] / "quai_v3/specs"))
from elite_common import RGBA, anim_list, derive, skill_charge, thrust  # noqa: E402
import mon_thiet_ve_dong_gia as B  # noqa: E402

CODE = "mon_ha_hau_don"
POLYS = {
    "down": {"head": [(120, 0), (720, 0), (720, 495), (600, 495), (525, 522), (500, 560), (460, 580), (300, 580),
                      (255, 545), (230, 505), (120, 505)]},
    "up": {"head": [(150, 0), (780, 0), (780, 516), (150, 516)]},
    "side": {"head": [(80, 0), (820, 0), (820, 640), (640, 640), (560, 562), (500, 540), (400, 520), (320, 515),
                      (290, 562), (80, 562)]},
}
ROLE = {"down": {"dtilt": -25}, "up": {"dtilt": 0}, "side": {"tilt": -30}}
DIRS = derive(B.DIRS, "ha_hau", str(RGBA / "w_thuong_den.png"), 0.84, 0.72, {}, POLYS, ROLE)
ANIM_LIST = anim_list(thrust, skill_charge)
ANIMS = {d: ANIM_LIST for d in DIRS}
