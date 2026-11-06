"""
Spec rig S — mon_tran_gam_thuc_son (Trăn Gấm Thục Sơn, vùng 7 Rừng Ba Thục, cấp 161). DÙNG LẠI rig S + toạ độ của
mon_ran_dam_lay; ảnh gốc = ảnh rắn tô lại hoa văn gấm (tools/recolor_tran.py, 0 credit), phóng K (rắn 0,13).
Gốc rắn: Ảnh gốc: 1 tấm pro 3 hướng
(source/raw/ran_sheet3_v1.png) tách nền -> work/rgba/ran_<dir>.png. Rig chung: specs/rig_s_common.py.
Hàng (MON_ROWS): idle 4 · walk 6 (trườn lượn sóng) · attack 6 (ngóc đầu mổ, 12 fps, frame 4 trúng) · hurt 2 · die 6.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rig_s_common as C  # noqa: E402
from rig_s_common import make_dir  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_tran_gam_thuc_son"
K = 0.16

# side: chóp đuôi bên trái -> thân nằm ngang -> khúc ngoặt -> cổ dựng -> khớp đầu
SIDE = make_dir(
    str(RGBA / "tran_side.png"),
    pts=[(62, 308), (150, 320), (240, 323), (325, 327), (400, 340), (462, 352), (507, 312), (512, 250), (500, 192)],
    root_seg=3, feet_x=405, bbox_h=339, dname="side", k=K,
    head_poly=[(420, 30), (700, 30), (700, 178), (612, 178), (560, 192), (545, 200), (520, 195), (470, 186), (420, 186)],
    tongue_poly=[(614, 181), (670, 179), (670, 230), (605, 230)], tongue_root=(628, 176))

DOWN = make_dir(
    str(RGBA / "tran_down.png"),
    pts=[(58, 64), (135, 100), (215, 112), (290, 128), (300, 165), (215, 195), (130, 225), (78, 290),
         (95, 360), (170, 400), (245, 440), (300, 470), (305, 390), (303, 320), (300, 285)],
    root_seg=10, feet_x=250, bbox_h=466, dname="down", k=K, neck_z=8,
    head_poly=[(228, 172), (385, 172), (395, 300), (330, 300), (318, 318), (282, 318), (270, 300), (208, 290), (208, 235), (220, 195)])

UP = make_dir(
    str(RGBA / "tran_up.png"),
    pts=[(505, 480), (420, 500), (330, 505), (240, 500), (150, 480), (140, 452), (230, 445), (300, 425),
         (260, 385), (175, 380), (150, 300), (150, 230), (150, 165)],
    root_seg=8, feet_x=230, bbox_h=491, dname="up", k=K,
    head_poly=[(50, 30), (260, 30), (260, 175), (200, 160), (150, 168), (100, 160), (50, 175)])



def attack_(f, n, role):
    """Mổ quấn của rắn, thân dài nên side lao tới ít hơn (không chạm mép phải)."""
    fr = C.attack(f, n, role)
    if role["dir"] == "side":
        fr["bones"]["root"]["x"] *= 0.3
        fr["bones"]["body"]["sx"] = 1 + (fr["bones"]["body"]["sx"] - 1) * 0.4
    return fr


def hurt_(f, n, role):
    fr = C.hurt(f, n, role)
    if "x" in fr["bones"].get("root", {}):
        fr["bones"]["root"]["x"] *= 0.4          # thân dài: giật lùi ít hơn để đuôi không chạm mép trái
    return fr


ANIM_LIST = dict(C.ANIM_LIST)
ANIM_LIST["attack"] = ANIM_LIST["attack"][:3] + (attack_,)
ANIM_LIST["hurt"] = ANIM_LIST["hurt"][:3] + (hurt_,)
DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIMS = {d: ANIM_LIST for d in DIRS}
