"""
Spec rig NGƯỜI CƯỠI của mon_o_hoan_ky (HR, kỵ binh Ô Hoàn). Rig = mon_tay_luong_binh + ảnh nano Ô Hoàn (work/rgba/o_hoan_<dir>_a.png:
mũ lông cáo, áo da du mục), vũ khí cung (w_bow_v1, quai_v1b) dựng đứng, đòn = bắn cung trên ngựa (như hero_cung_nam.attack; đạn fx_mon_mui_ten). Mọi hàng: chân đứng ẩn, hiện cặp chân ngồi vẽ sẵn (RIDE_COLORS, như hero ride_*), gắn vào xương chân
(không xoay chân) -> hông cố định, ghép đúng điểm yên ngựa (tools/hr_compose.py).
Hàng: idle 4 (nhún nhẹ) · walk 6 (nhún theo nước kiệu) · attack 6 (bắn cung, frame 4 = thả dây) · hurt 2 · die 6 (gục xuống cổ ngựa).
"""
import copy
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import hurt, idle  # noqa: E402
from anims_common import _arms  # noqa: E402
import mon_tay_luong_binh as B  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "hr_oh_nguoi"
RIDE_COLORS = {"pants": "#5A4632", "boot": "#6B3A22"}   # quần nâu sẫm, ủng da nâu (theo ảnh gốc)
DIRS = copy.deepcopy(B.DIRS)
from elite_common import lock_size  # noqa: E402
for _d, D in DIRS.items():
    # quai_v5b: ảnh nano Ô Hoàn (mũ lông cáo chóp nỉ, áo da viền lông, bím tóc) đã căn cùng khung rig gốc
    lock_size(D, D["src"])
    D["fig_h"], D["feet_y"] = D.pop("_fig_h"), D.pop("_feet_y")
    D["src"] = str(RGBA / f"o_hoan_{_d}_a.png")
    for p in D["parts"]:
        if p.get("image"):
            p["image"], p["height_frac"], p["grip_frac"] = str(RGBA / "w_bow_v1.png"), 0.78, 0.5
            p.pop("bake_rot", None)
            if _d != "down":
                p["flip"] = True
    D["role"]["dtilt"] = 0
    D["role"]["tilt"] = 0


def seat(fr, role, sway=0.0):
    l1, l2 = role["legs"]
    fr.setdefault("vis", {}).update({l1: False, l2: False, "r" + l1: True, "r" + l2: True})
    b = fr["bones"]
    if role["dir"] == "side":
        b[l1] = {"r": 0.5 * sway}
        b[l2] = {"r": 0.5 * sway}
    else:
        b[l1] = {"r": 0.4 * sway}
        b[l2] = {"r": -0.4 * sway}
    b.pop("root", None)
    return fr


def r_idle(f, n, role):
    fr = idle(f, n, role)
    return seat(fr, role, [0, 1, 2, 1][f])


def r_walk(f, n, role):
    bob = [0, -2.5, -4, -1, -2.5, -4][f]
    fr = {"bones": {"body": {"y": bob}, "head": {"y": 0.3 * bob}}}
    if role["dir"] != "side":
        fr["bones"].update(_arms(role, 2 + [0, 2, 3, 0, 2, 3][f], 2 + [0, 2, 3, 0, 2, 3][f]))
    else:
        fr["bones"]["arm_f"] = {"r": [0, 4, 6, 0, 4, 6][f]}
    return seat(fr, role, [0, 3, 5, 0, 3, 5][f])


def bow(f, n, role):
    """Bắn cung (theo art/rig/specs/hero_cung_nam.attack): nâng cung (1) -> kéo dây (2-3) -> THẢ (4) -> thu (5). Cung luôn đứng."""
    if role["dir"] == "side":
        arm = [0, -60, -88, -90, -88, -50][f]
        draw = [0, -80, -55, -35, 15, -20][f]
        push = [0, 4, 6, 6, 6, 3][f]          # quai_v5b: đẩy tay cầm cung ra trước ngực (cung không đè lên thân)
        b = {"arm_n": {"r": arm, "x": push}, "weapon": {"r": -arm}, "arm_f": {"r": draw, "x": push * 0.5},
             "body": {"r": [0, -2, -3, -3, 2, 0][f], "x": [0, 0, -1, -1, -2, 0][f]},
             "head": {"r": [0, -2, -2, -2, 0, 0][f]}}
        return {"bones": b, "z": {"weapon": [7, 9, 9, 9, 9, 9][f], "arm_n": [6, 10, 10, 10, 10, 10][f],
                                  "arm_f": [0, 6, 6, 6, 6, 0][f]}}
    o = role["out"]
    # quai_v5b: down/up giương cung chếch RA NGOÀI ngang vai (đầu ngựa che ngực người ở down) -> cung lộ cạnh đầu ngựa
    arm = [0, 45, 70, 75, 70, 30][f]
    draw = [0, -35, -55, -60, 15, -10][f]
    b = {role["hold"]: {"r": arm * o}, "weapon": {"r": -arm * o}, role["other"]: {"r": -draw * o},
         "body": {"y": [0, 0, 0.5, 0.5, 1.5, 0][f], "sy": [1, 1, 0.98, 0.97, 1.02, 1][f]},
         "head": {"r": [0, 0, -1, -1, 1, 0][f] * o}}
    z = {"weapon": [4, 8, 8, 8, 8, 8][f], role["hold"]: [3, 9, 9, 9, 9, 9][f],
         role["other"]: [3, 9, 9, 9, 9, 3][f]}
    return {"bones": b, "z": z}


def r_attack(f, n, role):
    return seat(bow(f, n, role), role)


def r_hurt(f, n, role):
    return seat(hurt(f, n, role), role)


def r_die(f, n, role):
    """Trúng đòn ngửa ra (1) -> gục về trước lên cổ ngựa (2-5), tay buông, thương rơi (ẩn từ frame 4)."""
    k = [0, 0, 0.4, 0.8, 1, 1][f]
    back = [0, 1, 0, 0, 0, 0][f]
    if role["dir"] == "side":
        b = {"body": {"r": -10 * back + 55 * k, "x": 4 * k, "y": 2 * k},
             "head": {"r": -6 * back + 20 * k},
             "arm_n": {"r": 30 * back - 40 * k}, "arm_f": {"r": 20 * back - 30 * k}}
    else:
        o = role["out"]
        sgn = 1 if role["dir"] == "down" else -1
        b = {"body": {"sy": 1 - 0.05 * back - 0.22 * k, "y": -1.5 * back + 6 * k * sgn * 0 + 5 * k, "r": 8 * k * o},
             "head": {"y": 7 * k, "r": 10 * k * o, "sy": 1 - 0.05 * k}}
        b.update(_arms(role, 20 * back + 35 * k, 20 * back + 35 * k))
    fr = {"bones": b, "vis": {"weapon": f < 4}}
    return seat(fr, role)


ANIM_LIST = {
    "idle": (4, 10, True, r_idle),
    "walk": (6, 10, True, r_walk),
    "attack": (6, 12, False, r_attack),
    "hurt": (2, 10, False, r_hurt),
    "die": (6, 10, False, r_die),
}
ANIMS = {d: ANIM_LIST for d in DIRS}
