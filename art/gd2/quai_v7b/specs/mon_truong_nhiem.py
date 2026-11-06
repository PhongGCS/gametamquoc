"""
Spec rig — mon_truong_nhiem (Trương Nhiệm, TINH ANH vùng 7 cấp 156, tướng Ích Châu phục tên ở Lạc Phượng Pha).
Rig = mon_cung_thu_chien_thuyen (quai_v6) + ảnh nano sửa (mũ đồng tua lục, giáp lục viền đồng, ống tên sau lưng), căn bằng tools/align.py
-> work/rgba/truong_nhiem_<dir>_a.png; cỡ người + gốc chân khoá theo ảnh rig gốc (lock_size). Cung w_bow (0 credit).
Skill (8f) = mưa tên: giương cung chếch lên trời, BẮN loạt 1 frame 4, kéo nhanh, BẮN loạt 2 frame 6 (trúng), hạ cung frame 7.
Đòn: bắn cung (bow_shoot, mới): 0 thủ · 1 nâng cung · 2 kéo dây · 3 ngắm (căng nhất) · 4 BẮN (frame 4, client sinh fx_mon_mui_ten) · 5 hạ.
Cung luôn dựng đứng; side lật ảnh để lưng cung hướng tới trước.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import _n, _slide, anim_list  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_truong_nhiem"
H = 96
WPN = str(RGBA / "w_bow.png")
W_H, W_GRIP = 0.46, 0.55
DT, ST = 0, -15
S = lambda d: str(RGBA / f"cung_thu_chien_thuyen_{d}_rig.png")  # noqa: E731  (ảnh gốc: đường cắt + khoá cỡ)

DOWN = front("down", S("down"), {
    "feet": (430, 1110), "neck": (545, 560, 300, 520),
    "al": (205, 300, 270, 262, 640, 770, 865), "ar": (655, 545, 590, 595, 640, 770, 900),
    "sl": (285, 650), "sr": (575, 650), "hand": (232, 835),
    "hip_y": 905, "crotch_x": 430, "lx": (280, 590)}, H, WPN, W_H, W_GRIP, DT, wflip=False)

SIDE = side(S("side"), {
    "feet": (460, 1115), "head": (430, 560),
    "head_poly": [(100, 20), (760, 20), (760, 575), (470, 575), (420, 560), (350, 555), (350, 465), (240, 465),
                  (205, 520), (100, 520)],
    "sh": (395, 625), "hand": (405, 885),
    "arm_poly": [(325, 580), (465, 580), (465, 690), (430, 760), (450, 850), (450, 935), (355, 935), (345, 850),
                 (340, 760), (325, 700)],
    "hip_y": 905, "split_x": 440, "lb": (270, 440), "lf": (440, 660),
    "torso_fill": [[(330, 600), (460, 600), (460, 910), (330, 910)], [(350, 515), (560, 515), (560, 600), (350, 600)]],
}, H, WPN, W_H, W_GRIP, ST, wz=7)
for _p in SIDE["parts"]:
    if _p["name"] == "weapon":
        _p["flip"] = True


def bow_shoot(f, n, role):
    T, DT_ = role.get("tilt", 0), role.get("dtilt", 0)
    if role["dir"] == "side":
        arm = [0, -60, -80, -82, -80, -35][f]          # tay cầm cung đưa thẳng ra trước
        world = [T, -5, 0, 0, 0, T / 2][f]             # cung dựng đứng
        loc = _n(world - arm - T)
        b = {"body": {"r": [0, 1, 2, 2, -2, 0][f], "x": [0, 0, 0.5, 0.5, -1.5, 0][f]},
             "head": {"r": [0, 1, 2, 2, 0, 0][f]},
             "arm_n": {"r": arm}, "weapon": {"r": loc, **_slide([0, 4, 6, 6, 6, 2][f], loc)},
             "arm_f": {"r": [0, -50, -35, -25, -75, -20][f]},   # tay kéo dây: 2–3 kéo về ngực, 4 buông
             role["legs"][0]: {"r": [0, -4, -6, -6, -3, 0][f]},
             role["legs"][1]: {"r": [0, 4, 6, 6, 3, 0][f]}}
        z = {"weapon": [7, 9, 9, 9, 9, 9][f], "arm_n": [6, 10, 10, 10, 10, 10][f]}
        return {"bones": b, "z": z}
    o = role["out"]
    if role["dir"] == "down":
        arm = [0, -30, -42, -44, -42, -10][f]       # tay cầm cung kéo vào giữa ngực, cung dựng trước người
        asy = [1, 0.92, 0.88, 0.88, 0.9, 0.97][f]
        z = {"weapon": [2, 8, 8, 8, 8, 8][f], role["hold"]: [3, 9, 9, 9, 9, 9][f]}
    else:
        arm = [0, -30, -42, -44, -42, -10][f]
        asy = [1, 0.92, 0.88, 0.88, 0.9, 0.97][f]
        z = {"weapon": [2, 2, 2, 2, 2, 2][f]}
    loc = _n(DT_ - arm - DT_)
    b = {"body": {"y": [0, -0.5, -1, -1, 0.5, 0][f], "sy": [1, 1.01, 1.01, 1.01, 0.98, 1][f]},
         role["hold"]: {"r": arm * o, "sy": asy}, "weapon": {"r": loc * o, "sy": [1, 0.95, 0.92, 0.92, 0.94, 0.98][f]},
         role["other"]: {"r": [0, -25, -40, -35, -50, -10][f] * -o, "sy": asy},
         "head": {"r": [0, 0, 1, 1, -2, 0][f] * o}}
    return {"bones": b, "z": z}


UP = front("up", S("up"), {
    "feet": (450, 1105), "neck": (545, 560, 330, 560),
    "head_poly": [(220, 20), (700, 20), (700, 550), (560, 560), (400, 560), (350, 530), (340, 420), (300, 400),
                  (240, 380), (220, 380)],
    "al": (226, 320, 312, 300, 650, 770, 880), "ar": (684, 590, 625, 632, 650, 780, 900),
    "sl": (300, 660), "sr": (600, 660), "hand": (650, 870),
    "hip_y": 915, "crotch_x": 444, "lx": (290, 600)}, H, WPN, W_H, W_GRIP, DT, wflip=False)



def sky_volley(f, n, role):
    """Mưa tên 8f: 0 thủ · 1 nâng cung chếch trời · 2 kéo · 3 căng · 4 BẮN loạt 1 · 5 kéo nhanh · 6 BẮN loạt 2 (trúng) · 7 hạ."""
    m = [0, 1, 2, 3, 4, 2, 4, 5][f]
    fr = bow_shoot(m, 6, role)
    b = fr["bones"]
    up = [0, 0.6, 1, 1, 1, 1, 1, 0.3][f]
    kick = [0, 0, 0, 0, 1, 0, 1, 0][f]
    if role["dir"] == "side":
        T = role.get("tilt", 0)
        arm = -80 * (1 - up) - 102 * up                      # tay cầm cung chếch lên trời trước mặt
        world = -32 * up
        lean = -9 * up - 2 * kick
        loc = _n(world - arm - T - lean)
        b["arm_n"]["r"] = arm
        b["weapon"] = {"r": loc, **_slide(-6 * up, loc)}
        b["arm_f"]["r"] = [0, -60, -95, -100, -140, -95, -140, -30][f]
        b["body"]["r"] = lean
        b["head"]["r"] = -12 * up
        fr["z"] = {"weapon": 9, "arm_n": 10}
        return fr
    o = role["out"]
    hold, oth = role["hold"], role["other"]
    arm = 130 * up                                          # tay cầm cung giơ chếch ra ngoài, lên trời
    world = 35 * up
    b[hold] = {"r": arm * o, "sy": 1}
    b["weapon"] = {"r": _n((world - arm) * o), "sy": 1}
    b[oth] = {"r": ([0, 60, 105, 112, 80, 105, 80, 20][f]) * o, "sy": 0.95}
    b["body"] = {"y": -1 * up + 1 * kick, "sy": 1 + 0.02 * up - 0.03 * kick}
    b["head"] = {"y": 0, "r": 0}
    fr["z"] = {"weapon": 9 if role["dir"] == "down" else 2, hold: 8 if role["dir"] == "down" else 3}
    return fr


DIRS = {"down": DOWN, "up": UP, "side": SIDE}
from elite_common import lock_size  # noqa: E402
for _d, _D in DIRS.items():
    lock_size(_D, _D["src"])
    _D["fig_h"], _D["feet_y"] = _D.pop("_fig_h"), _D.pop("_feet_y")
    _D["src"] = str(RGBA / f"truong_nhiem_{_d}_a.png")
ANIM_LIST = {**anim_list(bow_shoot), "skill": (8, 12, False, sky_volley)}
ANIMS = {d: ANIM_LIST for d in DIRS}
