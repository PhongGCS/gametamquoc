"""
Spec rig NGƯỜI CƯỠI của mon_ha_hau_uyen (HR TINH ANH, Hạ Hầu Uyên, quai_v7b). Rig = mon_tay_luong_binh + ảnh nano (work/rgba/ha_hau_uyen_<dir>_a.png: mũ/giáp đen viền vàng, khăn choàng vai đỏ sẫm), vũ khí đại đao
(w_dai_dao). Đòn: bổ đao (chop). Skill 8f: xung phong chém (giơ đao -> lao tới người chúi trước -> bổ frame 6 -> thu). Mọi hàng: chân đứng ẩn, hiện cặp chân ngồi vẽ sẵn (RIDE_COLORS, như hero ride_*), gắn vào xương chân
(không xoay chân) -> hông cố định, ghép đúng điểm yên ngựa (tools/hr_compose.py).
Hàng: idle 4 (nhún nhẹ) · walk 6 (nhún theo nước kiệu) · attack 6 (đâm thương) · hurt 2 · die 6 (gục xuống cổ ngựa).
"""
import copy
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import chop, hurt, idle  # noqa: E402
from anims_common import _arms  # noqa: E402
import mon_tay_luong_binh as B  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "hr_hhu_nguoi"
RIDE_COLORS = {"pants": "#2B2A30", "boot": "#2B2321"}   # quần đen, ủng đen (theo ảnh nano)
DIRS = copy.deepcopy(B.DIRS)
from elite_common import lock_size  # noqa: E402
for _d, D in DIRS.items():
    # quai_v7b: ảnh nano Hổ Báo kỵ đã căn cùng khung rig gốc
    lock_size(D, D["src"])
    D["fig_h"], D["feet_y"] = D.pop("_fig_h"), D.pop("_feet_y")
    D["src"] = str(RGBA / f"ha_hau_uyen_{_d}_a.png")
    for p in D["parts"]:
        if p.get("image"):
            p["image"], p["height_frac"], p["grip_frac"] = str(RGBA / "w_dai_dao.png"), 0.70, 0.68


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


def fwd_cut(fr, role, k):
    """Side: nhát bổ trên ngựa chém NGANG tới trước đầu ngựa (không bổ xuống thân ngựa), đao vẽ trên cùng."""
    if role["dir"] != "side":
        return fr
    T = role.get("tilt", 0)
    b = fr["bones"]
    arm, world = [(-10, 70), (-35, 100), (-20, 85)][k]
    b["arm_n"]["r"] = arm
    b["weapon"]["r"] = (world - arm - T + 180) % 360 - 180
    fr.setdefault("z", {})["weapon"] = 9
    return fr


def r_attack(f, n, role):
    fr = chop(f, n, role)
    if f >= 3:
        fr = fwd_cut(fr, role, f - 3)
    return seat(fr, role)


def r_skill(f, n, role):
    """Xung phong chém: giơ đao (0-1) -> lao tới, người chúi trước giữ đao cao (2-4) -> bổ (5-6, frame 6 trúng) -> thu (7)."""
    m = [1, 2, 2, 2, 2, 3, 4, 5][f]
    fr = chop(m, 6, role)
    b = fr["bones"]
    lean = [0, 0.3, 1, 1, 1, 0.8, 1.2, 0.3][f]
    bob = [0, 0, -2.5, -4, -1.5, 0, 1, 0][f]
    if f >= 5:
        fwd_cut(fr, role, f - 5)
    if role["dir"] == "side":
        b["body"]["r"] = b["body"].get("r", 0) + 8 * lean
        b["body"]["y"] = b["body"].get("y", 0) + bob
        b["head"]["r"] = b["head"].get("r", 0) + 3 * lean
    else:
        b["body"]["sy"] = b["body"].get("sy", 1) * (1 - 0.03 * lean)
        b["body"]["y"] = b["body"].get("y", 0) + bob + 1.2 * lean
    return seat(fr, role)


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
    "skill": (8, 12, False, r_skill),
}
ANIMS = {d: ANIM_LIST for d in DIRS}
