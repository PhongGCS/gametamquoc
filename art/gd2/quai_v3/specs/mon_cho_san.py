"""
Spec rig — mon_cho_san (Chó Săn Tây Lương, Q2, vùng 3). Dùng NGUYÊN rig + animation của mon_soi_xam
(art/rig/specs/mon_soi_xam.py): ảnh gốc = ảnh sói tô lại màu (tools/recolor_dog.py: lông vàng nâu, vòng cổ da đỏ
đinh đồng), cùng hình nên cùng đường cắt / xương. 0 credit.
"""
import importlib.util
from pathlib import Path

_A = Path(__file__).resolve().parents[3]          # art/
_sp = importlib.util.spec_from_file_location("soi", _A / "rig/specs/mon_soi_xam.py")
_m = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(_m)
RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_cho_san"
DIRS = {}
for _d, _D in _m.DIRS.items():
    _D = dict(_D)
    _D["src"] = str(RGBA / f"cho_san_{_d}_v1.png")
    DIRS[_d] = _D
ANIM_LIST = _m.ANIM_LIST
ANIMS = _m.ANIMS
