"""
Spec rig S — mon_giao_long (Giao Long, vùng 6 Giang Lăng, cấp 141). DÙNG LẠI rig S của ran_S (rig_s_common + rig_build_s),
phóng to k=0.165 (rắn 0.13). Ảnh gốc 1 tấm pro 3 hướng (source/raw/giao_long_sheet3.png, ref = ran_sheet3_v1) tách nền
-> ranS/work/rgba/gl_<dir>.png. Sừng/râu/vây cổ nằm trong head_poly nên đi theo đầu.
Đòn: phun nước — rướn cổ ngửa đầu lấy hơi (1–2) -> vươn tới phun (frame 4 = index 3, fx phép nước vùng do icon_vfx_c) -> thu.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rig_s_common as C  # noqa: E402
from rig_s_common import make_dir  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_giao_long"
K = 0.16

SIDE = make_dir(
    str(RGBA / "gl_side.png"),
    pts=[(62, 345), (125, 380), (200, 383), (275, 372), (350, 368), (425, 393), (480, 410), (525, 400),
         (545, 350), (535, 300), (518, 250), (510, 215)],
    root_seg=4, feet_x=405, bbox_h=395, dname="side", k=K, ov_r=42,
    head_poly=[(425, 45), (705, 45), (705, 252), (580, 252), (560, 262), (470, 262), (425, 262)])

DOWN = make_dir(
    str(RGBA / "gl_down.png"),
    pts=[(45, 65), (110, 130), (185, 150), (260, 160), (305, 180), (230, 230), (140, 265), (95, 335),
         (130, 405), (200, 445), (245, 495), (300, 540), (305, 470), (302, 400), (300, 330)],
    root_seg=10, feet_x=260, bbox_h=509, dname="down", neck_z=8, k=K, ov_r=42,
    head_poly=[(205, 155), (395, 155), (395, 250), (415, 300), (415, 395), (370, 395), (350, 350), (250, 350),
               (232, 395), (192, 395), (192, 300), (215, 250)])

UP = make_dir(
    str(RGBA / "gl_up.png"),
    pts=[(525, 470), (450, 520), (350, 535), (250, 535), (160, 525), (130, 495), (200, 470), (290, 460),
         (320, 430), (260, 400), (175, 390), (165, 320), (165, 250), (165, 190)],
    root_seg=8, feet_x=250, bbox_h=518, dname="up", k=K, ov_r=42,
    head_poly=[(55, 40), (270, 40), (270, 280), (212, 280), (212, 200), (175, 270), (158, 270), (118, 200),
               (118, 280), (55, 280)])


def spit(f, n, role):
    """Phun nước: side rướn cổ, ngửa đầu (1–2) -> vươn tới, đầu hơi chúi phun (3 = frame 4 trúng, giữ 4) -> thu (5)."""
    if role["dir"] != "side":
        fr = C.attack(f, n, role)
        if role["dir"] == "down":                 # thân to: lao về phía người xem ít hơn rắn (đáy <= 121)
            fr["bones"]["root"]["y"] *= 0.2
            for k in role["necks"]:
                fr["bones"][k]["y"] *= 0.6
            fr["bones"]["head"]["y"] *= 0.6
        return fr
    N = role["necks"]
    b = {}
    rots = [[0, -8, -12, 5, 4, 1], [0, -6, -10, 7, 5, 1], [0, -4, -6, 4, 3, 1]]
    for i, nb in enumerate(N):
        b[nb] = {"r": rots[i][f] if i < 3 else 0}
    b["head"] = {"r": [0, -10, -16, -4, -3, 0][f]}
    b["root"] = {"x": [0, -2, -3, 3, 2, 1][f]}
    b["body"] = {"sx": [1, 0.97, 0.95, 1.04, 1.03, 1][f]}
    for t in role["tails"]:
        b[t] = {"r": [0, 3, 5, -4, -2, 0][f]}
    return {"bones": b, "vis": {}}


def hurt_(f, n, role):
    fr = C.hurt(f, n, role)
    if "root" in fr["bones"] and "x" in fr["bones"]["root"]:
        fr["bones"]["root"]["x"] *= 0.4          # thân dài: giật lùi ít hơn rắn để đuôi không chạm mép trái
    return fr


ANIM_LIST = dict(C.ANIM_LIST)
_h = ANIM_LIST["hurt"]
ANIM_LIST["hurt"] = (_h[0], _h[1], _h[2], hurt_)
_a = ANIM_LIST["attack"]
ANIM_LIST["attack"] = (_a[0], _a[1], _a[2], spit)
SIDE["role"]["die_side"] = [4, 14, 8, 3]
DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIMS = {d: ANIM_LIST for d in DIRS}
