"""Spec rig — mount_ngua_nau (Ngựa Nâu). Dùng rig chung mount_common.py, ảnh gốc work/rgba/ngua_nau_*."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mount_common import ANIM_LIST, FG, dirs  # noqa: E402,F401

CODE = "mount_ngua_nau"
DIRS = dirs("ngua_nau")
ANIMS = {d: ANIM_LIST for d in DIRS}
