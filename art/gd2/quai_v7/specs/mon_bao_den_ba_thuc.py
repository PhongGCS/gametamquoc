"""
Spec rig — mon_bao_den_ba_thuc (Báo Đen Ba Thục, Q2, vùng 7 cấp 158). Dùng rig + animation của mon_soi_xam
(art/rig/specs/mon_soi_xam.py). Ảnh gốc: 1 nano sửa ảnh 3 hướng sói -> báo đen (giữ bố cục), tách ra
work/rgba/bao_den_<dir>_v1.png cùng toạ độ với ảnh sói. Side giữ nguyên xương sói; down/up chỉnh chân / đuôi (đuôi mèo dài).
"""
import importlib.util
from pathlib import Path

_A = Path(__file__).resolve().parents[3]          # art/
_sp = importlib.util.spec_from_file_location("soi", _A / "rig/specs/mon_soi_xam.py")
_m = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(_m)
_INP = _m._INP
RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_bao_den_ba_thuc"
H = 60

SIDE = dict(_m.SIDE, src=str(RGBA / "bao_den_side_v1.png"))

DOWN = {
    "src": str(RGBA / "bao_den_down_v1.png"), "feet_x": 510, "height_px": H,
    "bones": {
        "root": (None, (510, 888)), "body": ("root", (510, 888)),
        "head": ("body", (510, 535)), "tail": ("body", (338, 700)),
        "front_l": ("root", (405, 715)), "front_r": ("root", (610, 715)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 6, "cut_outline": False,
         "poly": [(285, 110), (735, 110), (735, 470), (640, 515), (580, 560), (440, 560), (380, 515), (285, 470)]},
        {"name": "tail", "bone": "tail", "z": 1, "poly": [(190, 620), (334, 620), (334, 800), (190, 800)]},
        {"name": "front_l", "bone": "front_l", "z": 2, "poly": [(334, 700), (478, 700), (478, 900), (334, 900)]},
        {"name": "front_r", "bone": "front_r", "z": 2, "poly": [(535, 700), (700, 700), (700, 900), (535, 900)]},
        {"name": "body", "bone": "body", "z": 3, "poly": None,
         "fills": [_INP([(330, 440), (700, 440), (700, 610), (330, 610)]),
                   _INP([(334, 685), (700, 685), (700, 765), (334, 765)]),
                   _INP([(320, 620), (350, 620), (350, 800), (320, 800)])]},
    ],
    "role": {"dir": "down", "legs": ()},
}

UP = {
    "src": str(RGBA / "bao_den_up_v1.png"), "feet_x": 530, "height_px": H,
    "bones": {
        "root": (None, (530, 883)), "body": ("root", (530, 883)),
        "head": ("body", (522, 430)), "tail": ("body", (690, 790)),
        "hind_l": ("root", (430, 750)), "hind_r": ("root", (635, 750)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 4, "cut_outline": False,
         "poly": [(320, 120), (730, 120), (730, 455), (630, 430), (522, 420), (414, 430), (320, 455)]},
        {"name": "tail", "bone": "tail", "z": 5, "poly": [(698, 600), (860, 600), (860, 840), (698, 840)]},
        {"name": "hind_l", "bone": "hind_l", "z": 1, "poly": [(362, 735), (498, 735), (498, 895), (362, 895)]},
        {"name": "hind_r", "bone": "hind_r", "z": 1, "poly": [(572, 735), (698, 735), (698, 895), (572, 895)]},
        {"name": "body", "bone": "body", "z": 3, "poly": None,
         "fills": [_INP([(340, 380), (710, 380), (710, 500), (340, 500)]),
                   _INP([(362, 720), (698, 720), (698, 790), (362, 790)])]},
    ],
    "role": {"dir": "up", "legs": ()},
}

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = _m.ANIM_LIST
ANIMS = {d: ANIM_LIST for d in DIRS}
