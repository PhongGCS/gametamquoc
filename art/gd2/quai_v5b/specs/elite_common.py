"""Tinh anh vùng 3 (quai_v4b): rig dùng lại spec quái thường nhánh quai_v3 + ảnh nano đã căn cùng khung (work/rgba/*_a.png)
+ lớp phụ kiện vẽ script (tools/acc.py: áo choàng, cờ lưng — part "layer", cần tools/rig_build.py bản nhánh).
Hàng skill 8 frame (12 fps): ghép từ các frame đòn đánh + động tác riêng."""
import copy
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import _n, _slide, chop, die_, hurt, idle, thrust, walk  # noqa: E402,F401

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"


def derive(base_dirs, code, wpn, w_h, w_grip, layers, polys=None, extra_role=None, add_bones=None):
    """base_dirs: DIRS của spec quái thường. layers: {dir: [(tên, file, z), ...]}. polys: {dir: {part: poly}}."""
    out = {}
    for d, D in base_dirs.items():
        D = copy.deepcopy(D)
        # giữ đúng cỡ người + gốc chân như quái thường (chùm lông / mũ cao hơn không làm người nhỏ lại)
        lock_size(D, D["src"])
        D["fig_h"], D["feet_y"] = D.pop("_fig_h"), D.pop("_feet_y")
        D["src"] = str(RGBA / f"{code}_{d}_a.png")
        for p in D["parts"]:
            if p.get("image"):
                p["image"], p["height_frac"], p["grip_frac"] = wpn, w_h, w_grip
            if polys and p["name"] in polys.get(d, {}):
                p["poly"] = polys[d][p["name"]]
        for nb, (par, pos) in (add_bones or {}).get(d, {}).items():   # quai_v4b: xương phụ (khiên)
            D["bones"][nb] = (par, pos)
        for name, f, z, *bn in layers.get(d, []):                       # quai_v4b: (tên, file, z[, xương])
            D["parts"].append({"name": name, "bone": bn[0] if bn else "body", "z": z, "layer": str(RGBA / f)})
        if extra_role:
            D["role"].update(extra_role.get(d, {}))
        out[d] = D
    return out


def lock_size(D, ref_png):
    """Ghi chiều cao người + đáy chân theo ảnh gốc quái thường (ảnh nano cùng khung)."""
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(ref_png).convert("RGBA"))[..., 3] > 127
    ys = np.nonzero(a.any(1))[0]
    D["_fig_h"], D["_feet_y"] = int(ys.max() - ys.min() + 1), int(ys.max())


def skill_thrust3(f, n, role):
    """Liên hoàn thương: 2 nhát đâm nhanh rồi 1 nhát lao người đâm mạnh (frame 6 = trúng)."""
    m = [1, 4, 2, 4, 2, 2, 4, 5][f]
    fr = thrust(m, 6, role)
    b = fr["bones"]
    lunge = [0, 0, 0, 0, 0, -1, 1, 0.3][f]
    if role["dir"] == "side":
        b["body"]["x"] = b["body"].get("x", 0) + 3 * lunge
        b["body"]["r"] = b["body"].get("r", 0) + 4 * lunge
    else:
        b["body"]["sy"] = b["body"].get("sy", 1) * (1 - 0.03 * lunge)
        b["body"]["y"] = b["body"].get("y", 0) + 1.5 * lunge
    return fr


def skill_spin(f, n, role):
    """Đại đao xoáy trảm: nâng đao (0-1) -> đao xoay 1 vòng trên đầu (2-4) -> bổ mạnh (5-6, frame 6 trúng) -> thu (7)."""
    m = [1, 2, 2, 2, 2, 4, 4, 5][f]
    fr = chop(m, 6, role)
    b = fr["bones"]
    spin = [0, 0, 90, 180, 270, 0, 0, 0][f]
    o = 1 if role["dir"] == "side" else role["out"]
    b["weapon"]["r"] = _n(b["weapon"]["r"] + spin * o)
    if f in (2, 3, 4):
        fr.setdefault("z", {})["weapon"] = 9 if role["dir"] != "up" else 1
    k = [0, 0, 0, 0, 0, 1, 1.4, 0.4][f]
    b["body"]["sy"] = b["body"].get("sy", 1) * (1 - 0.04 * k)
    b["body"]["y"] = b["body"].get("y", 0) + 1.5 * k
    return fr


def skill_shield(f, n, role):
    """quai_v4b — Xung phong khiên (Cao Thuận): thủ khiên (0-1) -> lao tới, khiên đẩy ra trước (2-5)
    -> húc khiên (6 = trúng) -> thu (7). Chân = walk nhanh; thương giữ sát thân."""
    fr = walk((f * 2) % 6, 6, role) if 2 <= f <= 5 else walk(0, 6, role)
    b = fr["bones"]
    hold, oth = role["hold"], role["other"]
    if role["dir"] == "side":
        b["body"] = {"x": [0, -2, 1, 3, 5, 6, 8, 2][f], "r": [0, -4, 6, 9, 10, 10, 13, 3][f],
                     "sy": [1, 0.97, 1, 1, 1, 1, 0.97, 1][f], "y": b["body"]["y"]}
        b[oth] = {"r": [0, -25, -50, -60, -60, -60, -75, -20][f]}
        b[hold] = {"r": [0, 10, 15, 15, 15, 15, 18, 5][f]}
        b["shield"] = {"sx": [1, 1, 1.03, 1.05, 1.05, 1.05, 1.1, 1][f], "sy": [1, 1, 1.02, 1.03, 1.03, 1.03, 1.06, 1][f]}
        b["head"] = {"r": [0, -3, 2, 4, 4, 4, 6, 1][f]}
        fr["z"] = {"shield": 9 if 2 <= f <= 6 else 5}
        return fr
    o = role["out"]
    b["body"] = {"y": [0, 1.5, -2, 0, -2, 0, 1.5, 0][f] + b["body"]["y"] * 0.5,
                 "sy": [1, 0.95, 1, 0.98, 1, 0.98, 0.93, 1][f], "r": [0, 0, 2, 3, 3, 3, 4, 1][f] * -o}
    b[oth] = {"r": [0, -10, -22, -28, -28, -28, -34, -8][f] * -o}
    b[hold] = {"r": [0, 5, 8, 8, 8, 8, 10, 3][f] * o}
    k = [1, 1.02, 1.06, 1.1, 1.1, 1.1, 1.16, 1.03][f] if role["dir"] == "down" else 1
    b["shield"] = {"sx": k, "sy": k, "x": [0, 0, -3, -5, -5, -5, -7, -2][f] * o}
    return fr


def skill_cast(f, n, role):
    """quai_v4b — Phép (Trần Cung): nâng quạt (0-1) -> giơ quạt lên trời, người nhón lên (2-4)
    -> phẩy quạt xuống tung phép (5-6, frame 6 = trúng) -> thu (7)."""
    m = [1, 1, 2, 2, 2, 3, 4, 5][f]
    fr = chop(m, 6, role)
    b = fr["bones"]
    lift = [0, 0.4, 1, 1.2, 1, 0.3, 0, 0][f]
    b["body"]["y"] = b["body"].get("y", 0) - 2.5 * lift
    b["body"]["sy"] = b["body"].get("sy", 1) * (1 + 0.02 * lift)
    b.setdefault("head", {})["r"] = b["head"].get("r", 0) + (-4 * lift if role["dir"] == "side" else 0)
    oth = role["other"]
    if role["dir"] == "side":
        b[oth] = {"r": [0, 20, 60, 70, 60, 10, -30, -10][f]}
    else:
        b[oth] = {"r": [0, 20, 45, 55, 45, 10, -10, 0][f] * -role["out"]}
    return fr


def die_noflag(f, n, role):
    """die_ + cờ lưng rơi khỏi lưng từ frame 3 (cán cờ nằm ngang sẽ tràn mép ô)."""
    fr = die_(f, n, role)
    if f >= 3:
        fr.setdefault("vis", {})["flag"] = False
    return fr


def anim_list(attack, skill, die_fn=die_):
    return {
        "idle": (4, 10, True, idle),
        "walk": (6, 10, True, walk),
        "attack": (6, 12, False, attack),
        "hurt": (2, 10, False, hurt),
        "die": (6, 10, False, die_fn),
        "skill": (8, 12, False, skill),
    }


def skill_charge(f, n, role):
    """quai_v5b — Đâm xung phong (Văn Sửu): thủ thương lùi lấy đà (0-1) -> lao tới, thương chĩa trước (2-5, chân chạy nhanh)
    -> đâm mạnh (6 = trúng, người vươn tới) -> thu (7)."""
    m = [1, 2, 2, 2, 2, 3, 4, 5][f]
    fr = thrust(m, 6, role)
    b = fr["bones"]
    if 2 <= f <= 5:
        w = walk((f * 2) % 6, 6, role)["bones"]
        for k in role["legs"]:
            b[k] = w.get(k, {})
        b["body"]["y"] = b["body"].get("y", 0) + w["body"]["y"]
    lunge = [0, -0.6, 0.4, 0.7, 0.8, 0.9, 1.4, 0.3][f]
    if role["dir"] == "side":
        b["body"]["x"] = b["body"].get("x", 0) + 3 * lunge
        b["body"]["r"] = b["body"].get("r", 0) + 6 * lunge
        b["head"]["r"] = b["head"].get("r", 0) + 2 * lunge
    else:
        b["body"]["sy"] = b["body"].get("sy", 1) * (1 - 0.03 * max(0, lunge))
        b["body"]["y"] = b["body"].get("y", 0) + 1.2 * lunge
    return fr
