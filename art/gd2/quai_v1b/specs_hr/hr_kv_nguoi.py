"""hr_kv_nguoi — NGƯỜI CƯỠI của mon_khan_vang_ky_binh: rig mon_khan_vang (art/rig/specs/mon_khan_vang.py, giáo tre),
ngồi yên (chân đứng ẩn, chân ngồi vẽ sẵn của rig_build theo RIDE_COLORS, hông đặt đúng SADDLE (64,106) ô 128).
Hàng khớp ngựa hr_kv_ngua: idle 4 · walk 6 · attack 6 (đâm giáo trên ngựa) · hurt 2 · die 6 (gục trên lưng ngựa) ·
skill 8 (xung phong: giơ giáo rồi kề giáo thẳng tới trước)."""
import copy, importlib.util, sys
from pathlib import Path

Q = Path(__file__).resolve().parents[1]; ART = Q.parents[1]
sys.path.insert(0, str(ART / "rig"))
from anims_common import _ride, hurt as _hurt, ride_idle, ride_walk, _arms  # noqa: E402
_s = importlib.util.spec_from_file_location("tpl_khan_vang", ART / "rig/specs/mon_khan_vang.py")
KV = importlib.util.module_from_spec(_s); _s.loader.exec_module(KV)

CODE = "hr_kv_nguoi"
RGBA = Q / "work/rgba"
DIRS = copy.deepcopy(KV.DIRS)
for _d, _D in DIRS.items():
    _D["src"] = str(RGBA / Path(_D["src"]).name)
    for _p in _D["parts"]:
        if _p.get("image"):
            _p["image"] = str(RGBA / Path(_p["image"]).name)
RIDE_COLORS = {"pants": "#B9A07E", "boot": "#6B3A22"}   # quần vải bố sáng, dép rơm nâu (theo ảnh khan_vang)

_BOB = [0, -0.5, -1, -0.5]


def _merge(base, over, skip=()):
    b = base["bones"]
    for k, v in over.get("bones", {}).items():
        if k in skip:
            continue
        if k == "body" and "body" in b:
            nb = dict(v); nb["y"] = v.get("y", 0) + b["body"].get("y", 0); b["body"] = nb
        else:
            b[k] = v
    if over.get("z"):
        base["z"] = {**base.get("z", {}), **over["z"]}
    return base


def _legs(role):
    return tuple(role["legs"])


def attack(f, n, role):
    base = _ride(f % 4, 4, role, _BOB, [0, 1, 2, 1])
    return _merge(base, KV.attack(f, n, role), skip=_legs(role) + ("root",))


def hurt(f, n, role):
    base = _ride(0, 4, role, _BOB, [0, 1, 2, 1])
    return _merge(base, _hurt(f, n, role), skip=_legs(role) + ("root",))


def die(f, n, role):
    # trúng đòn -> gục về trước trên lưng ngựa, tay buông, giáo rũ xuống
    base = _ride(0, 4, role, _BOB, [0, 1, 2, 1])
    k = [0, 0.2, 0.5, 0.85, 1, 1][f]
    b = base["bones"]
    if role["dir"] == "side":
        b["body"] = {"r": 38 * k, "y": 2 * k}
        b["head"] = {"r": 25 * k}
        b["arm_n"] = {"r": 10 * k}
        b["arm_f"] = {"r": 15 * k}
        b["weapon"] = {"r": 35 - 60 * k}
    else:
        o = role["out"]
        b["body"] = {"y": 3 * k, "sy": 1 - 0.12 * k, "sx": 1 + 0.03 * k}
        b["head"] = {"y": (4 if role["dir"] == "down" else -1) * k, "r": 10 * k * o}
        b.update(_arms(role, -12 + 20 * k, -12 + 25 * k))
        b["weapon"] = {"y": -9 * (1 - k), "r": -25 * k * o}
    return base


_SK = [1, 2, 2, 4, 4, 4, 4, 5]     # frame skill -> frame attack: giơ giáo (1-2) rồi giữ giáo kề thẳng (4), thu (5)


def skill(f, n, role):
    base = _ride(f % 4, 4, role, [0, -1, -2, -1], [0, 2, 4, 2])
    return _merge(base, KV.attack(_SK[f], 6, role), skip=_legs(role) + ("root",))


ANIM_LIST = {"idle": (4, 10, True, ride_idle), "walk": (6, 10, True, ride_walk), "attack": (6, 12, False, attack),
             "hurt": (2, 10, False, hurt), "die": (6, 10, False, die), "skill": (8, 12, False, skill)}
ANIMS = {d: ANIM_LIST for d in DIRS}
