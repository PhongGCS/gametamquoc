"""mon_lon_rung — Lợn Rừng (Q, xung phong). Rig 4 chân khuôn sói (q_common), cỡ nhỏ ~50 px. attack = húc lao tới."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from q_common import ANIM_LIST, R, front, side  # noqa: E402

CODE = "mon_lon_rung"
H = 50
SIDE = side("lon_rung_side_v1.png", H, (585, 813), (760, 400), (300, 500),
            {"hind_n": (345, 600), "hind_f": (500, 605), "front_f": (680, 605), "front_n": (820, 610)},
            [(690, 50), (1110, 50), (1110, 570), (900, 570), (780, 525), (700, 455), (675, 300)],
            R(95, 430, 300, 610),
            {"hind_n": R(265, 610, 418, 820), "hind_f": R(425, 620, 590, 805), "front_f": R(610, 620, 738, 805),
             "front_n": R(742, 612, 905, 820)},
            [R(260, 560, 905, 650), R(630, 250, 770, 570), R(275, 430, 345, 610)])
DOWN = front("down", "lon_rung_down_v1.png", H, (505, 893), (512, 650), (256, 540), [(415, 700), (607, 700)],
             [(240, 110), (770, 110), (770, 620), (650, 705), (512, 720), (380, 705), (240, 620)],
             R(115, 480, 265, 625),
             {"front_l": R(355, 705, 472, 905), "front_r": R(548, 705, 670, 905)},
             [R(330, 600, 690, 740), R(255, 500, 300, 640)])
UP = front("up", "lon_rung_up_v1.png", H, (512, 871), (512, 380), (512, 600), [(430, 720), (590, 720)],
           R(320, 140, 710, 360), R(468, 600, 556, 745),
           {"hind_l": R(375, 725, 476, 885), "hind_r": R(549, 725, 655, 885)},
           [R(330, 330, 690, 400), R(400, 680, 640, 760), R(468, 600, 556, 745)], tail_first=True, tail_z=4, head_z=4)
DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIMS = {d: ANIM_LIST for d in DIRS}
