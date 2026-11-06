"""mon_gau_nau — Gấu Nâu (Q2, cận chiến, máu trâu). Rig 4 chân khuôn sói, to ~72 px."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import math  # noqa: E402
from q_common import ANIM_LIST, SOI, R, front, side  # noqa: E402

CODE = "mon_gau_nau"
H = 66
SIDE = side("gau_nau_side_v1.png", H, (565, 820), (760, 380), (180, 400),
            {"hind_n": (290, 625), "hind_f": (480, 640), "front_f": (640, 640), "front_n": (820, 625)},
            [(705, 90), (1110, 90), (1110, 570), (920, 570), (800, 545), (722, 470), (700, 300)],
            R(95, 330, 182, 470),
            {"hind_n": R(175, 645, 398, 830), "hind_f": R(400, 662, 565, 810), "front_f": R(575, 662, 702, 810),
             "front_n": R(705, 625, 945, 830)},
            [R(175, 590, 945, 680), R(660, 200, 780, 560), R(160, 330, 210, 470)],
            nocut=("hind_n", "hind_f", "front_f", "front_n"))
DOWN = front("down", "gau_nau_down_v1.png", H, (512, 909), (512, 700), (512, 400), [(385, 750), (630, 750)],
             [(230, 40), (800, 40), (800, 700), (630, 752), (512, 762), (395, 752), (250, 700)], None,
             {"front_l": R(288, 762, 472, 915), "front_r": R(548, 762, 722, 915)},
             [R(280, 640, 740, 800)], nocut_legs=True)
UP = front("up", "gau_nau_up_v3.png", H, (512, 885), (512, 260), (512, 590), [(395, 740), (640, 740)],
           R(280, 90, 760, 250), R(448, 578, 578, 692),
           {"hind_l": R(288, 762, 497, 895), "hind_r": R(538, 762, 738, 895)},
           [R(300, 200, 720, 300), R(448, 578, 578, 692), R(300, 700, 720, 800)],
           tail_first=True, nocut_legs=True, tail_z=4, head_z=4)
for _D in (SIDE, DOWN, UP):
    for _p in _D["parts"]:
        if _p["name"] in ("body", "tail"):
            _p["cut_outline"] = False   # gấu lông dày: không vạch viền ngang gốc chân / khung quanh đuôi
DIRS = {"down": DOWN, "up": UP, "side": SIDE}


def _attack(f, n, role):
    fr = SOI.attack(f, n, role)
    if role["dir"] == "side":
        fr["bones"]["root"]["x"] = [0, -3, -5, 7, 5, 1][f]    # gấu dài: vồ ngắn hơn sói, không chạm mép
    return fr


def _die(f, n, role):
    fr = SOI.die(f, n, role)
    if role["dir"] != "side":
        a = math.radians([0, 12, 40, 75, 90, 90][f])
        fr["bones"]["root"]["x"] = -33 * math.sin(a)
        fr["bones"]["root"]["y"] = -33 * (1 - math.cos(a)) + [0, 0, 1, 2, 3, 3][f]
    return fr


ANIM_LIST = {**ANIM_LIST, "attack": (6, 12, False, _attack), "die": (6, 10, False, _die)}
ANIMS = {d: ANIM_LIST for d in DIRS}
