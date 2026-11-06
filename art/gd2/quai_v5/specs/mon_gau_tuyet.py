"""
Spec rig — mon_gau_tuyet (Gấu Tuyết Bắc địa, Q2, vùng 5 cấp 114). Dùng NGUYÊN rig + animation của mon_gau_nau
(art/gd2/quai_v1b/specs/mon_gau_nau.py): ảnh gốc = ảnh gấu nâu tô lại màu (tools/recolor_bear.py: lông trắng ngà,
bóng xám bạc #8C8579), cùng hình nên cùng đường cắt / xương. To hơn gấu nâu một chút (H 70 vs 66). 0 credit.
"""
import importlib.util
import sys
from pathlib import Path

_G = Path(__file__).resolve().parents[2] / "quai_v1b/specs"
sys.path.insert(0, str(_G))
_sp = importlib.util.spec_from_file_location("gau_nau", _G / "mon_gau_nau.py")
_m = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(_m)
RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_gau_tuyet"
DIRS = {}
for _d, _D in _m.DIRS.items():
    _D = dict(_D)
    _D["src"] = str(RGBA / f"gau_tuyet_{_d}_v1.png")
    _D["height_px"] = 70
    DIRS[_d] = _D
ANIM_LIST = _m.ANIM_LIST
ANIMS = _m.ANIMS
