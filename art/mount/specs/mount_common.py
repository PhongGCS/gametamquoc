"""
Rig chung cho 3 thú cưỡi (mount_ngua_nau / mount_ngua_o / mount_xich_tho): cùng 1 dáng ngựa (ảnh gốc Ngựa Nâu,
2 con kia tô lại màu trên đúng hình đó) -> cùng đường cắt, cùng xương, cùng ĐIỂM YÊN.
Ảnh đã tách nền: art/mount/work/rgba/<tên>_{side,down,up}.png. Ô 160×128, ngựa cao 100 px (STYLE_GUIDE §3).
Hàng (MOUNT_ROWS): idle 4 · walk 6 (nước kiệu).

ĐIỂM YÊN: xương "body" đặt đúng điểm yên; thân chỉ xoay / co giãn quanh điểm đó, root không dịch -> điểm yên đứng
yên tuyệt đối mọi frame. Chân / đầu / đuôi cử động quanh thân.
Lớp phủ (FG): hướng xuống vẽ ĐẦU ngựa đè lên người cưỡi, hướng lên vẽ MÔNG + ĐUÔI đè lên chân người cưỡi.
"""

import math
from pathlib import Path

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
H = 100
_INP = lambda poly: {"poly": poly, "inpaint": True}  # noqa: E731


TAIL_UP = [(513, 548), (535, 565), (555, 610), (565, 680), (563, 760), (548, 800), (518, 842), (508, 842),
           (478, 800), (462, 760), (460, 680), (470, 610), (490, 565)]


def dirs(name):
    side = {
        "src": str(RGBA / f"{name}_side.png"), "feet_x": 440, "height_px": H, "saddle": (440, 475.6),
        "bones": {
            "root": (None, (440, 900)), "body": ("root", (440, 475.6)),
            "head": ("body", (640, 560)), "tail": ("body", (245, 530)),
            "hind_n": ("root", (258, 760)), "hind_f": ("root", (392, 742)),
            "front_n": ("root", (565, 748)), "front_f": ("root", (660, 735)),
        },
        "parts": [
            {"name": "head", "bone": "head", "z": 6, "cut_outline": False,
             "poly": [(528, 482), (535, 420), (570, 330), (640, 205), (945, 205), (945, 585), (730, 590), (640, 540)]},
            {"name": "tail", "bone": "tail", "z": 4,
             "poly": [(120, 495), (262, 495), (252, 540), (244, 600), (240, 660), (236, 720), (232, 745), (212, 765),
                      (170, 800), (120, 800)]},
            {"name": "hind_n", "bone": "hind_n", "z": 2, "poly": [(210, 748), (312, 748), (312, 905), (210, 905)]},
            {"name": "hind_f", "bone": "hind_f", "z": 1, "poly": [(338, 728), (452, 728), (452, 895), (338, 895)]},
            {"name": "front_n", "bone": "front_n", "z": 2, "poly": [(512, 735), (616, 735), (616, 905), (512, 905)]},
            {"name": "front_f", "bone": "front_f", "z": 1, "poly": [(616, 718), (712, 718), (712, 895), (616, 895)]},
            {"name": "body", "bone": "body", "z": 3, "poly": None,
             "fills": [_INP([(520, 420), (770, 420), (770, 640), (520, 640)]),
                       _INP([(240, 700), (715, 700), (715, 762), (240, 762)])]},
        ],
        "role": {"dir": "side", "legs": ()},
    }
    down = {
        "src": str(RGBA / f"{name}_down.png"), "feet_x": 512, "height_px": H, "saddle": (512, 433.63),
        "bones": {
            "root": (None, (512, 883)), "body": ("root", (512, 433.63)),
            "head": ("body", (512, 470)),
            "front_l": ("root", (436, 700)), "front_r": ("root", (588, 700)),
        },
        "parts": [
            {"name": "head", "bone": "head", "z": 6, "cut_outline": False,
             "poly": [(385, 140), (645, 140), (645, 470), (592, 502), (560, 522), (468, 522), (432, 502), (385, 470)]},
            {"name": "front_l", "bone": "front_l", "z": 2,
             "poly": [(388, 688), (479, 688), (479, 772), (469, 772), (469, 892), (388, 892)]},
            {"name": "front_r", "bone": "front_r", "z": 2,
             "poly": [(540, 688), (636, 688), (636, 892), (557, 892), (557, 772), (540, 772)]},
            {"name": "body", "bone": "body", "z": 3, "poly": None,
             "fills": [_INP([(415, 380), (610, 380), (610, 545), (415, 545)]),
                       _INP([(388, 670), (636, 670), (636, 712), (388, 712)])]},
        ],
        "role": {"dir": "down", "legs": ()},
    }
    up = {
        "src": str(RGBA / f"{name}_up.png"), "feet_x": 514, "feet_dy": 2, "height_px": H, "saddle": (514, 440.15),
        "bones": {
            "root": (None, (514, 885)), "body": ("root", (514, 440.15)),
            "head": ("body", (514, 432)), "tail": ("body", (513, 560)),
            "hind_l": ("root", (444, 790)), "hind_r": ("root", (584, 790)),
        },
        "parts": [
            {"name": "head", "bone": "head", "z": 4, "cut_outline": False,
             "poly": [(400, 150), (630, 150), (630, 432), (400, 432)]},
            {"name": "tail", "bone": "tail", "z": 5, "poly": TAIL_UP},
            {"name": "hind_l", "bone": "hind_l", "z": 1, "poly": [(400, 785), (484, 785), (484, 892), (400, 892)]},
            {"name": "hind_r", "bone": "hind_r", "z": 1, "poly": [(544, 785), (628, 785), (628, 892), (544, 892)]},
            {"name": "rump", "bone": "body", "z": 3, "no_cut_with": ["body"],
             "poly": [(370, 515), (660, 515), (660, 900), (370, 900)],
             "fills": [_INP(TAIL_UP), _INP([(400, 770), (628, 770), (628, 800), (400, 800)])]},
            {"name": "body", "bone": "body", "z": 3, "poly": None, "no_cut_with": ["rump"],
             "fills": [_INP([(420, 380), (608, 380), (608, 470), (420, 470)])]},
        ],
        "role": {"dir": "up", "legs": ()},
    }
    return {"down": down, "up": up, "side": side}


FG = {"down": ["head"], "up": ["rump", "tail"]}


# ---------------- animation (px ở 1x, độ; góc dương = chiều kim đồng hồ) ----------------
LEG = 18.0   # chiều dài chân ở 1x (hông -> móng)
HOOF = 5.0   # nửa bề ngang móng ở 1x


def idle(f, n, role):
    d = role["dir"]
    k = [0, 1, 2, 1][f]
    b = {"body": {"sy": 1 - 0.006 * k, "sx": 1 + 0.004 * k},
         "head": {"r": [0, 1, 2, 1][f] if d == "side" else 0, "y": 0.3 * k if d == "down" else 0},
         }
    if d != "down":
        b["tail"] = {"r": [0, 4, 7, 4][f] * (1 if d == "side" else 0.5)}
    return {"bones": b}


def walk(f, n, role):
    # Nước kiệu: chân chéo đi cặp. Thân KHÔNG dịch (điểm yên cố định), chỉ chúi / lắc ≤1° quanh điểm yên;
    # người cưỡi tự nhún theo hàng ride_walk.
    d = role["dir"]
    ph = 2 * math.pi * f / n
    s, c = math.sin(ph), math.cos(ph)
    b = {"head": {"r": 3 * math.sin(2 * ph) if d == "side" else 0,
                  "y": 0.8 * math.sin(2 * ph) if d == "down" else 0}}
    if d != "down":
        b["tail"] = {"r": 9 * math.sin(ph + 1.2) * (1 if d == "side" else 0.6)}
    if d == "side":
        a = 22
        b["body"] = {"r": 1.0 * math.sin(2 * ph)}
        for legs, sign, lift in ((("hind_n", "front_f"), 1, max(0.0, -c)), (("hind_f", "front_n"), -1, max(0.0, c))):
            r = sign * a * s
            rr = math.radians(abs(r))
            drop = LEG * (1 - math.cos(rr)) - HOOF * math.sin(rr)   # móng rộng: khi xoay, góc móng tụt xuống -> bù để đáy giữ y 119
            for lg in legs:
                b[lg] = {"r": r, "y": drop * (1 - lift) - 2.5 * lift, "sy": 1 - 0.06 * lift}
    else:
        legs = ("front_l", "front_r") if d == "down" else ("hind_l", "hind_r")
        fl, fr = max(0.0, s), max(0.0, -s)
        b[legs[0]] = {"y": -4 * fl, "sy": 1 - 0.1 * fl}
        b[legs[1]] = {"y": -4 * fr, "sy": 1 - 0.1 * fr}
        b["body"] = {"r": 1.0 * s}
    return {"bones": b}


ANIM_LIST = {
    "idle": (4, 10, True, idle),
    "walk": (6, 10, True, walk),
}
