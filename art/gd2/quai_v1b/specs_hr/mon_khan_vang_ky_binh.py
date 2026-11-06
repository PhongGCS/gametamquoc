"""mon_khan_vang_ky_binh — Kỵ Binh Khăn Vàng (HR, TINH ANH, xung phong). Sheet ghép = ngựa hr_kv_ngua + người hr_kv_nguoi
(tools/hr_compose.py), ô 160×128 pivot (80,120), 6 hàng: idle 4 · walk 6 · attack 6 · hurt 2 · die 6 · skill 8.
File này chỉ cho assemble (thứ tự hàng / hướng)."""
import importlib.util
from pathlib import Path
_s = importlib.util.spec_from_file_location("hr_kv_ngua", Path(__file__).parent / "hr_kv_ngua.py")
_N = importlib.util.module_from_spec(_s); _s.loader.exec_module(_N)
CODE = "mon_khan_vang_ky_binh"
ANIM_LIST = _N.ANIM_LIST
DIRS = {"down": None, "up": None, "side": None}
S = 0.72          # thu cả cụm người + ngựa để vừa ô 160×128
