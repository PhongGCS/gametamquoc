"""
Spec rig — mon_hua_chu (Hứa Chử "hổ si", TINH ANH vùng 6 cấp 135). Rig = mon_luc_si_khan_vang (nhánh quai_v1v2, CHỈ ĐỌC:
xương / đa giác / animation giữ nguyên) + ảnh nano sửa đã căn cùng khung: work/rgba/hua_chu_<dir>_a.png
(béo cởi trần, đầu cạo búi tó, râu đen, giáp vai đen ở vai PHẢI nhân vật, đai đen khoá thép, quần lam đen; bỏ khăn vàng).
To hơn lực sĩ thường: height_px 94 -> 99 (104 chạm mép ô khi vung chùy). Vũ khí: chùy gai (w_club_v1). Đòn: bổ chùy (chop như luc_si).
Skill 8f "vồ đập đất": nhún (0-1) -> bật lên (2-3) -> giáng chùy xuống đất (4 = TRÚNG) -> rung (5-6) -> thu (7) (h_common.skill_smash8 của quai_v1v2).
"""
import copy
import importlib.util
import sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
V1 = HERE.parents[1] / "quai_v1v2/specs"
RGBA = HERE.parent / "work/rgba"
sys.path.insert(0, str(V1))
for _m in ("h_common",):                 # tránh lấy nhầm h_common của nhánh (quai_v3)
    sys.modules.pop(_m, None)
_s = importlib.util.spec_from_file_location("v1_luc_si", V1 / "mon_luc_si_khan_vang.py")
LS = importlib.util.module_from_spec(_s)
_s.loader.exec_module(LS)
HC = sys.modules["h_common"]

CODE = "mon_hua_chu"
H = 99


def _lock(D):
    a = np.asarray(Image.open(D["src"]).convert("RGBA"))[..., 3] > 127
    ys = np.nonzero(a.any(1))[0]
    D["fig_h"], D["feet_y"] = int(ys.max() - ys.min() + 1), int(ys.max())


DIRS = {}
for d, D in LS.DIRS.items():
    D = copy.deepcopy(D)
    _lock(D)
    D["src"] = str(RGBA / f"hua_chu_{d}_a.png")
    D["height_px"] = H
    DIRS[d] = D

DIRS["up"]["feet_y"] += 10         # ảnh nano up đáy chân thấp hơn 1 px -> đáy idle 119


def skill(f, n, role):
    """Vồ đập đất 8f: nhún (0-1) -> bật lên (2-3) -> giáng chùy xuống đất (4 = TRÚNG) -> rung (5-6) -> thu (7).
    Như skill_smash8 (quai_v1v2) nhưng bật thấp hơn để chùy giơ cao không chạm mép trên ô."""
    fmap = [0, 1, 1, 2, 3, 4, 4, 5]
    jump = [0, 1.5, -2, -3, -1, 1, 0.5, 0]
    sq = [1, 0.92, 1.03, 1.04, 0.93, 0.9, 0.95, 1]
    fr = LS.attack(fmap[f], 6, role)
    b = fr["bones"]
    b["root"] = {**b.get("root", {}), "y": b.get("root", {}).get("y", 0) + jump[f]}
    b["body"] = {**b.get("body", {}), "sy": sq[f]}
    return fr


def die(f, n, role):
    fr = LS.DIE(f, n, role)
    if role["dir"] == "down" and f >= 3:   # nằm ngửa (người to) lòi đáy ô -> nhấc gốc lên
        b = fr["bones"]
        b["root"] = {**b.get("root", {}), "y": b.get("root", {}).get("y", 0) - [0, 0, 0, 3, 6, 8][f]}
    return fr


ANIM_LIST = HC.anim_list(LS.attack, die, skill)
ANIMS = {d: ANIM_LIST for d in DIRS}
sys.modules.pop("h_common", None)
