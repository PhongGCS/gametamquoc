"""mon_truong_luong — Trương Lương, Nhân Công Tướng Quân (tinh anh cận chiến, vùng 2). Rig = mon_luc_si_khan_vang
(cùng đa giác) + ĐỔI MÀU quần nâu -> đỏ sẫm + cờ lưng 人 + đại đao. Hàng 6 'skill' 8 frame: nhảy đập đất."""
import copy
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from h_common import RGBA, add_flag, anim_list, finalize, skill_smash8, W  # noqa: E402

CODE = "mon_truong_luong"
H = 94
WP, ATK, DIE = W("w_big_dao_v1", 0.52, 0.7, "chop")
INP = lambda poly: {"poly": poly, "inpaint": True}  # noqa: E731
ARM_L = [(40, 560), (150, 500), (240, 590), (240, 650), (192, 740), (192, 860), (40, 860)]
ARM_R = [(884 - x, y) for x, y in ARM_L]
HEAD = [(190, 20), (780, 20), (780, 320), (640, 330), (600, 400), (540, 440), (442, 448), (340, 440), (285, 400), (250, 330), (190, 330)]


def front(src, hold, wbone, wp, d):
    other = "arm_r" if hold == "arm_l" else "arm_l"
    return {
        "src": str(RGBA / src), "feet_x": 420, "height_px": H,
        "bones": {"root": (None, (420, 1157)), "body": ("root", (442, 820)), "head": ("body", (442, 440)),
                  "arm_l": ("body", (195, 545)), "arm_r": ("body", (689, 545)), "weapon": (hold, wbone),
                  "leg_l": ("root", (290, 860)), "leg_r": ("root", (520, 860))},
        "parts": [
            {"name": "head", "bone": "head", "z": 7, "poly": HEAD},
            {"name": "arm_l", "bone": "arm_l", "z": 3, "poly": ARM_L, "cut_outline": False,
             "fills": [INP([(200, 520), (260, 520), (260, 700), (220, 700)])]},
            {"name": "arm_r", "bone": "arm_r", "z": 3, "poly": ARM_R, "cut_outline": False,
             "fills": [INP([(624, 520), (684, 520), (664, 700), (624, 700)])]},
            {"name": "leg_l", "bone": "leg_l", "z": 1, "cut_outline": False, "poly": [(170, 885), (408, 885), (408, 1100), (170, 1100)],
             "fills": [INP([(220, 840), (400, 840), (400, 890), (220, 890)])]},
            {"name": "leg_r", "bone": "leg_r", "z": 1, "cut_outline": False, "poly": [(410, 885), (690, 885), (690, 1165), (410, 1165)],
             "fills": [INP([(420, 840), (640, 840), (640, 890), (420, 890)])]},
            {"name": "torso", "bone": "body", "z": 5, "poly": None,
             "fills": [INP([(280, 400), (600, 400), (600, 480), (280, 480)])]},
            {"name": "weapon", "bone": "weapon", "z": 2, **wp},
        ],
        "role": {"dir": d, "hold": hold, "other": other, "out": 1 if hold == "arm_l" else -1,
                 "legs": ("leg_l", "leg_r") if d == "down" else ("leg_r", "leg_l")},
    }


SIDE = {
    "src": str(RGBA / "truong_luong_side.png"), "feet_x": 425, "height_px": H,
    "bones": {"root": (None, (425, 1157)), "body": ("root", (430, 900)), "head": ("body", (450, 470)),
              "arm_f": ("body", (600, 600)), "arm_n": ("body", (250, 560)), "weapon": ("arm_n", (265, 880)),
              "leg_b": ("root", (350, 935)), "leg_f": ("root", (500, 935))},
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(120, 40), (700, 40), (700, 520), (560, 530), (470, 505), (400, 470), (330, 425), (260, 435),
                  (120, 445)]},
        {"name": "arm_n", "bone": "arm_n", "z": 6,
         "poly": [(110, 560), (200, 470), (290, 480), (305, 600), (305, 790), (345, 825), (345, 945), (185, 950),
                  (110, 800)]},
        {"name": "leg_b", "bone": "leg_b", "z": 2, "cut_outline": False, "poly": [(250, 955), (432, 955), (432, 1165), (250, 1165)],
         "fills": [INP([(300, 905), (430, 905), (430, 960), (300, 960)])]},
        {"name": "leg_f", "bone": "leg_f", "z": 1, "cut_outline": False, "poly": [(434, 955), (640, 955), (640, 1110), (434, 1110)],
         "fills": [INP([(434, 905), (580, 905), (580, 960), (434, 960)])]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [INP([(300, 420), (560, 420), (560, 540), (300, 540)]),
                   INP([(250, 500), (330, 500), (330, 830), (250, 830)])]},
        {"name": "weapon", "bone": "weapon", "z": 7, **WP["side"]},
    ],
    "role": {"dir": "side", "hold": "arm_n", "other": "arm_f", "out": 1, "legs": ("leg_f", "leg_b"),
             "tilt": -30, "die_lift": 30},
}

DIRS = finalize({
    "down": front("truong_luong_down.png", "arm_l", (135, 800), WP["down"], "down"),
    "up": front("truong_luong_up.png", "arm_r", (749, 800), WP["up"], "up"),
    "side": SIDE,
})


def attack(f, n, role):
    fr = ATK(f, n, role)
    if role["dir"] == "side":   # chùy dài giơ sau lưng chạm mép trái -> dịch cả người sang phải lúc lấy đà
        fr["bones"]["root"] = {"x": [0, 9, 13, 7, 0, 0][f]}
    return fr


add_flag(DIRS["down"], "w_flag_nhan_v1", (640, 560), 0)
add_flag(DIRS["up"], "w_flag_nhan_v1", (250, 560), 9)
add_flag(DIRS["side"], "w_flag_nhan_v1", (300, 600), 0, rot=-8)
_SK = skill_smash8(attack)


def skill(f, n, role):
    fr = _SK(f, n, role)
    if role["dir"] == "side":   # đại đao giơ cao sau lưng: dịch người sang phải thêm cho khỏi chạm mép trái
        r = fr["bones"].setdefault("root", {})
        r["x"] = r.get("x", 0) + [0, 2, 5, 7, 4, 2, 1, 0][f]
    return fr


def die_(f, n, role):
    fr = copy.deepcopy(DIE(f, n, role))
    if role["dir"] == "side":   # đao dài chĩa xuống chạm đáy ô ở frame đầu -> nghiêng đao ra sau
        w = fr["bones"].setdefault("weapon", {})
        w["r"] = w.get("r", 0) + DIE_W * [0, 1, 1, 0.6, 0.3, 0.3][f]
    if role["dir"] in ("up", "down"):   # cờ 人 chạm mép khi ngã (die#3): up lệch trái, down lệch phải -> kéo vào giữa
        r = fr["bones"].setdefault("root", {})
        r["x"] = r.get("x", 0) + (1 if role["dir"] == "up" else -1) * [0, 0, 3, 6, 6, 6][f]
    return fr


DIE_W = -40
ANIM_LIST = anim_list(attack, die_, skill=skill)
ANIMS = {d: ANIM_LIST for d in DIRS}
