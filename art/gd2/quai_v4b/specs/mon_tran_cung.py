"""
Spec rig — mon_tran_cung (Trần Cung, TINH ANH vùng 4 cấp 83, mưu sĩ của Lữ Bố). Rig = mon_hoan_quan (áo văn quan,
nhánh quai_v3, chỉ đọc) + ảnh nano sửa (mũ nho sĩ đen búi tóc, áo xanh lam đậm viền vàng, ria + râu dê) đã căn:
work/rgba/tran_cung_<dir>_a.png. Vũ khí: quạt lông vũ (w_quat, tools/acc4.py). Đòn: phẩy quạt (chop);
skill: phép (giơ quạt lên trời rồi phẩy xuống, 8f, frame 6 = trúng).
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[1] / "quai_v3/specs"))
from elite_common import RGBA, anim_list, chop, derive, skill_cast  # noqa: E402
import mon_hoan_quan as B  # noqa: E402

CODE = "mon_tran_cung"
DIRS = derive(B.DIRS, "tran_cung", str(RGBA / "w_quat.png"), 0.44, 0.84, {})
ANIM_LIST = anim_list(chop, skill_cast)
ANIMS = {d: ANIM_LIST for d in DIRS}
