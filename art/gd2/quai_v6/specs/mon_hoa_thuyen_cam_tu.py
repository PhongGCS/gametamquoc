"""
Spec rig — mon_hoa_thuyen_cam_tu (Cảm tử quân hỏa thuyền của Tào, H tự nổ, vùng 6 cấp 144). Ảnh gốc work/rgba/hoa_thuyen_cam_tu_<dir>_rig.png
(nano down, pro up/side). Bình dầu đang cháy w_binh_dau (quai_v5, 0 credit).
Đòn (attack): châm lửa LAO TỚI — 1–2 khom người, giơ bình cháy trước ngực · 3–4 lao người tới, chìa bình (frame 4 trúng) · 5 thu.
Chết (die): NỔ — bình biến mất từ frame 1 (fx nổ do nhánh icon_vfx_c phủ lên), người hất ngã ra sau.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import _n, anim_list, die_  # noqa: E402
import h_common  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_hoa_thuyen_cam_tu"
H = 94
WPN = str(RGBA / "w_binh_dau.png")
W_H, W_GRIP = 0.24, 0.62
DT, ST = 0, 0
S = lambda d: str(RGBA / f"hoa_thuyen_cam_tu_{d}_rig.png")  # noqa: E731

DOWN = front("down", S("down"), {
    "feet": (430, 1110), "neck": (545, 560, 300, 520),
    "al": (200, 300, 268, 258, 640, 770, 865), "ar": (660, 548, 590, 600, 640, 770, 895),
    "sl": (285, 650), "sr": (575, 650), "hand": (232, 835),
    "hip_y": 905, "crotch_x": 430, "lx": (275, 590)}, H, WPN, W_H, W_GRIP, DT, wflip=False)

SIDE = side(S("side"), {
    "feet": (460, 1120), "head": (430, 560),
    "head_poly": [(100, 20), (760, 20), (760, 575), (470, 575), (420, 560), (340, 550), (320, 600), (100, 600)],
    "sh": (380, 620), "hand": (345, 880),
    "arm_poly": [(300, 585), (440, 585), (440, 690), (400, 760), (400, 850), (395, 925), (295, 925), (295, 850),
                 (300, 760), (300, 700)],
    "hip_y": 905, "split_x": 450, "lb": (280, 450), "lf": (450, 650),
    "torso_fill": [[(330, 600), (450, 600), (450, 910), (330, 910)], [(340, 515), (560, 515), (560, 600), (340, 600)]],
}, H, WPN, W_H, W_GRIP, ST, wz=7)


def charge(f, n, role):
    if role["dir"] == "side":
        arm = [0, -40, -60, -85, -90, -30][f]          # tay chìa bình ra trước
        b = {"root": {"x": [0, -2, -3, 6, 10, 3][f]},
             "body": {"r": [0, 6, 10, 14, 16, 4][f], "y": [0, 1.5, 2.5, 1, 0.5, 0][f],
                      "sy": [1, 0.96, 0.94, 1, 1.01, 1][f]},
             "head": {"r": [0, -4, -6, -8, -8, -2][f]},
             "arm_n": {"r": arm}, "weapon": {"r": _n(-arm * 0.6)},
             "arm_f": {"r": [0, -30, -45, 20, 35, 5][f]},
             role["legs"][0]: {"r": [0, 8, 12, -22, -30, -8][f]},
             role["legs"][1]: {"r": [0, -6, -10, 20, 26, 6][f]}}
        z = {"weapon": [7, 9, 9, 9, 9, 7][f], "arm_n": [6, 10, 10, 10, 10, 6][f]}
        return {"bones": b, "z": z}
    o = role["out"]
    near = role["dir"] == "down"                     # down: lao về phía người xem (to ra); up: ra xa
    sc = [1, 0.98, 0.97, 1.05, 1.08, 1.01][f] if near else [1, 1.01, 1.02, 0.95, 0.93, 0.99][f]
    arm = [0, -20, -35, -45, -50, -10][f]
    b = {"root": {"y": [0, -1, -1.5, 1, 1.5, 0.5][f] * (1 if near else -1), "sx": sc, "sy": sc},
         "body": {"sy": [1, 0.96, 0.94, 1, 1.01, 1][f], "y": [0, 1.5, 2.5, 0.5, 0, 0][f]},
         role["hold"]: {"r": arm * o, "sy": [1, 0.9, 0.82, 0.75, 0.72, 0.95][f]},
         "weapon": {"r": _n(-arm * 0.6) * o},
         role["other"]: {"r": [0, 12, 18, 25, 28, 5][f] * -o},
         "head": {"r": [0, -1, -2, 1, 2, 0][f] * o}}
    z = {"weapon": [2, 8, 8, 8, 8, 8][f], role["hold"]: [3, 9, 9, 9, 9, 9][f]} if near else {"weapon": 2}
    return {"bones": b, "z": z}


def boom(f, n, role):
    fr = die_(f, n, role)
    if f >= 1:                                       # bình đã nổ
        fr["bones"].setdefault("weapon", {}).update({"sx": 0.02, "sy": 0.02})
    if f == 0:                                       # chớp giật nảy người lúc nổ
        fr["bones"]["body"] = {"sx": 1.05, "sy": 0.95}
    return fr


UP = front("up", S("up"), {
    "feet": (450, 1095), "neck": (540, 555, 320, 560),
    "al": (210, 300, 275, 262, 630, 770, 880), "ar": (670, 570, 600, 610, 630, 780, 895),
    "sl": (290, 640), "sr": (585, 640), "hand": (640, 860),
    "hip_y": 905, "crotch_x": 440, "lx": (285, 600)}, H, WPN, W_H, W_GRIP, DT, wflip=False)

for _D in (DOWN, UP):
    _D["role"]["die_lift"] = 36             # nằm ngang: nhấc lên để không tràn đáy ô
DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(charge)
ANIM_LIST["die"] = (6, 10, False, boom)
ANIMS = {d: ANIM_LIST for d in DIRS}
