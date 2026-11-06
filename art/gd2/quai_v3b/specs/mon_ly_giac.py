"""
Spec rig — mon_ly_giac (Lý Giác, TINH ANH vùng 3 cấp 53). Rig = mon_tay_luong_binh (nhánh quai_v3, cùng khung ảnh)
+ ảnh nano sửa (mũ tướng sắt đen viền vàng + tua đỏ, giáp sơn đen viền vàng, đai xanh đậm) đã căn: work/rgba/ly_giac_<dir>_a.png
+ áo choàng xanh đậm viền vàng + cờ lưng chữ 李 (tools/acc.py). Vũ khí: thương (w_thuong, dùng lại). Đòn: đâm thương;
skill: liên hoàn thương (3 nhát, nhát cuối lao người).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from elite_common import RGBA, anim_list, derive, die_noflag, skill_thrust3, thrust  # noqa: E402
import mon_tay_luong_binh as B  # noqa: E402

CODE = "mon_ly_giac"
POLYS = {
    "down": {"head": [(150, 30), (760, 30), (760, 532), (600, 532), (560, 520), (520, 535), (470, 556), (400, 560),
                      (340, 548), (300, 532), (150, 532)]},
    "side": {"head": [(100, 10), (760, 10), (760, 592), (520, 592), (480, 562), (420, 545), (330, 530), (290, 568),
                      (100, 568)]},
}
LAYERS = {
    "down": [("cape", "acc_ly_giac_down_cape.png", -1), ("flag", "acc_ly_giac_down_flag.png", -2)],
    "up": [("cape", "acc_ly_giac_up_cape.png", 6), ("flag", "acc_ly_giac_up_flag.png", 6)],
    "side": [("cape", "acc_ly_giac_side_cape.png", -1), ("flag", "acc_ly_giac_side_flag.png", -2)],
}
DIRS = derive(B.DIRS, "ly_giac", str(RGBA / "w_thuong.png"), 0.86, 0.72, LAYERS, POLYS)
ANIM_LIST = anim_list(thrust, skill_thrust3, die_noflag)
ANIMS = {d: ANIM_LIST for d in DIRS}
