"""Spec rig — mount_ngua_o (Ngựa Ô — lông đen ánh xanh, yên viền bạc; tô lại màu từ Ngựa Nâu bằng tools/recolor.py). Dùng rig chung mount_common.py, ảnh gốc work/rgba/ngua_o_*."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mount_common import ANIM_LIST, FG, dirs  # noqa: E402,F401

CODE = "mount_ngua_o"
DIRS = dirs("ngua_o")
ANIMS = {d: ANIM_LIST for d in DIRS}
