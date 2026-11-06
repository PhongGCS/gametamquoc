"""
h_common — dựng spec quái người (rig H) GĐ2 bằng cách ÁNH XẠ toạ độ rig mon_khan_vang (art/rig/specs/mon_khan_vang.py)
sang ảnh gốc mới vẽ cùng khung / cùng tư thế rig (ảnh Meshy dùng ảnh khan_vang làm ref tư thế).

Ánh xạ tuyến tính từng khúc, tách trục:
  y: [đỉnh, cằm, hông(gốc chân), đáy chân]
  x (down/up): [mép ngoài tay trái, khe tay trái, giữa, khe tay phải, mép ngoài tay phải] đo ở hàng ngang bàn tay
  x (side): [lưng, giữa (chân), ngực]
Đa giác / xương / vùng tô bù của khan_vang được ánh xạ hết; vũ khí đổi ảnh. Sau đó kiểm bằng ảnh overlay.
"""
import copy
import importlib.util
import sys
from pathlib import Path

import numpy as np

ART = Path(__file__).resolve().parents[3]          # art/
Q = ART / "gd2/quai_v1b"
RGBA = Q / "work/rgba"
sys.path.insert(0, str(ART / "rig"))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


KV = _load("tpl_khan_vang", ART / "rig/specs/mon_khan_vang.py")
ST = _load("tpl_son_tac", ART / "rig/specs/mon_son_tac.py")
HC = _load("tpl_hero_cung", ART / "rig/specs/hero_cung_nam.py")

TPL_KEYS = {
    "down": {"x": [208, 285, 440, 581, 661], "y": [110, 548, 880, 1116]},
    "up": {"x": [205, 286, 430, 584, 659], "y": [115, 555, 880, 1115]},
    "side": {"x": [320, 430, 548], "y": [138, 560, 960, 1127]},
}
TPL = {"down": KV.DOWN, "up": KV.UP, "side": KV.SIDE}


def _interp(v, a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if v <= a[0]:
        return b[0] + (v - a[0]) * (b[1] - b[0]) / (a[1] - a[0])
    if v >= a[-1]:
        return b[-1] + (v - a[-1]) * (b[-1] - b[-2]) / (a[-1] - a[-2])
    return float(np.interp(v, a, b))


def remap(d, src, keys, weapon=None, extra_parts=(), drop_parts=(), tweak=None):
    """d: 'down'|'up'|'side'. keys: {'x': [...], 'y': [...]} của ảnh mới. weapon: dict ghi đè phần weapon
    (image, height_frac, grip_frac, bake_rot, flip...) hoặc None = bỏ vũ khí. extra_parts: thêm bộ phận
    (toạ độ ảnh MỚI, chèn ĐẦU danh sách để giành điểm ảnh trước)."""
    T, K = TPL_KEYS[d], keys
    fx = lambda x: round(_interp(x, T["x"], K["x"]), 1)       # noqa: E731
    fy = lambda y: round(_interp(y, T["y"], K["y"]), 1)       # noqa: E731
    fp = lambda p: (fx(p[0]), fy(p[1]))                        # noqa: E731
    D = copy.deepcopy(TPL[d])
    D["src"] = str(RGBA / src)
    D["feet_x"] = K["x"][len(K["x"]) // 2]
    D["bones"] = {b: (par, fp(p)) for b, (par, p) in D["bones"].items()}
    parts = []
    for p in D["parts"]:
        if p["name"] in drop_parts:
            continue
        if p["name"] == "weapon":
            if weapon is None:
                continue
            p = {k: v for k, v in p.items() if k not in ("image", "height_frac", "grip_frac", "bake_rot", "flip")}
            p.update(weapon)
        if p.get("poly"):
            p["poly"] = [fp(q) for q in p["poly"]]
        if p.get("fills"):
            p["fills"] = [{**f, "poly": [fp(q) for q in f["poly"]]} for f in p["fills"]]
        parts.append(p)
    D["parts"] = list(extra_parts) + parts
    if tweak:
        tweak(D)
    return D


def weapon_img(name):
    return str(RGBA / f"{name}.png")


# ---------- animation dùng chung ----------
from anims_common import die, hurt, idle, walk  # noqa: E402,F401


def cast_hands(f, n, role):
    """Phép (không vũ khí / gậy phép): giơ tay lấy đà (1-2) -> đẩy 2 tay về trước (3), frame 4 = TRÚNG (phóng phép)."""
    if role["dir"] == "side":
        b = {"arm_n": {"r": [0, 40, 60, -70, -95, -40][f]},
             "arm_f": {"r": [0, 30, 50, -60, -85, -30][f]},
             "body": {"r": [0, -4, -6, 4, 7, 2][f], "x": [0, -1, -2, 1, 2, 0.5][f]},
             "head": {"r": [0, -3, -4, 2, 4, 1][f]}}
        if role.get("has_weapon"):
            b["weapon"] = {"r": [0, -20, -30, 40, 55, 20][f]}
        return {"bones": b, "z": {"arm_n": [6, 6, 6, 10, 10, 10][f], "weapon": [7, 7, 7, 9, 9, 9][f]}}
    o = role["out"]
    up = role["dir"] == "up"
    raise_ = [0, 40, 70, 95, 110, 50][f]
    b = {role["hold"]: {"r": raise_ * o}, role["other"]: {"r": -raise_ * o},
         "body": {"y": [0, -0.5, -1, 0.5, 1.5, 0][f], "sy": [1, 1.02, 1.04, 0.99, 0.96, 1][f]},
         "head": {"y": [0, -0.5, -1, 0, 0.5, 0][f] * (-1 if up else 1)}}
    if role.get("has_weapon"):
        b["weapon"] = {"r": -[0, 30, 55, 75, 85, 35][f] * o}
    z = {} if up else {"weapon": [2, 2, 8, 8, 8, 2][f]}
    return {"bones": b, "z": z}


def make_die(tilt):
    """die của khan_vang/son_tac (tay buông, vũ khí dọc thân) với góc nghiêng vũ khí riêng."""
    def die_(f, n, role):
        fr = die(f, n, role)
        if not role.get("has_weapon"):
            return fr
        if role["dir"] == "side":
            arm = [0, 20, 30, 25, 10, 10][f]
            drop = [0, 0.3, 0.6, 0.9, 1, 1][f]
            fr["bones"]["arm_n"] = {"r": arm}
            fr["bones"]["weapon"] = {"r": drop * (-arm - tilt)}
        else:
            o = role["out"]
            k = [0, 0.3, 0.6, 0.9, 1, 1][f]
            fr["bones"][role["hold"]] = {"r": (1 - k) * fr["bones"][role["hold"]]["r"] + k * 6 * o}
            fr["bones"]["weapon"] = {"r": -k * 6 * o}
        return fr
    return die_


def anim_list(attack, die_fn=die, skill=None):
    L = {"idle": (4, 10, True, idle), "walk": (6, 10, True, walk), "attack": (6, 12, False, attack),
         "hurt": (2, 10, False, hurt), "die": (6, 10, False, die_fn)}
    if skill:
        L["skill"] = (8, 12, False, skill)
    return L


def with_bones(fn, dirs):
    """Cho hàm anim biết hướng có xương weapon không (role['bones'])."""
    def w(f, n, role):
        return fn(f, n, role)
    return w


def finalize(DIRS):
    for d, D in DIRS.items():
        D["role"] = dict(D["role"])
        D["role"]["has_weapon"] = any(p["name"] == "weapon" for p in D["parts"])
    return DIRS


# ---------- bộ vũ khí: trả (weapon dict theo hướng, attack, die) ----------
def W(name, h, grip, kind):
    img = weapon_img(name)
    if kind == "chop":      # bổ (rìu sơn tặc): side nghiêng -30
        w = {"down": {"image": img, "height_frac": h, "grip_frac": grip},
             "up": {"image": img, "height_frac": h, "grip_frac": grip, "flip": True},
             "side": {"image": img, "height_frac": h, "grip_frac": grip, "bake_rot": ST.SIDE_TILT}}
        return w, ST.attack, make_die(ST.SIDE_TILT)
    if kind == "thrust":    # đâm (giáo khăn vàng)
        w = {"down": {"image": img, "height_frac": h, "grip_frac": grip, "bake_rot": KV.DOWN_TILT},
             "up": {"image": img, "height_frac": h, "grip_frac": grip, "flip": True, "bake_rot": KV.DOWN_TILT},
             "side": {"image": img, "height_frac": h, "grip_frac": grip, "bake_rot": KV.SIDE_TILT}}
        return w, KV.attack, make_die(KV.SIDE_TILT)
    if kind == "staff":     # gậy / kiếm phép: phóng phép
        w = {"down": {"image": img, "height_frac": h, "grip_frac": grip, "bake_rot": KV.DOWN_TILT},
             "up": {"image": img, "height_frac": h, "grip_frac": grip, "flip": True, "bake_rot": KV.DOWN_TILT},
             "side": {"image": img, "height_frac": h, "grip_frac": grip, "bake_rot": KV.SIDE_TILT}}
        return w, cast_hands, make_die(KV.SIDE_TILT)
    if kind == "bow":       # cung (hero cung): luôn dựng đứng
        w = {"down": {"image": img, "height_frac": h, "grip_frac": grip},
             "up": {"image": img, "height_frac": h, "grip_frac": grip, "flip": True},
             "side": {"image": img, "height_frac": h, "grip_frac": grip, "flip": True}}
        return w, HC.attack, make_die(0)
    raise ValueError(kind)
