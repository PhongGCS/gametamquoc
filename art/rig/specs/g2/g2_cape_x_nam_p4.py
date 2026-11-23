"""Spec sinh tự động (art/gear_v2/make_spec.py): lớp trang bị v2 cắt theo rig hero_chien_nam."""
import copy, importlib.util
from pathlib import Path
_p = Path(__file__).resolve().parents[1] / "hero_chien_nam.py"
_s = importlib.util.spec_from_file_location("base", _p); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_m).items() if k.isupper()})
CODE = "g2_cape_x_nam_p4"
ANIMS = _m.ANIMS
DIRS = copy.deepcopy(_m.DIRS)
SRC = {'down': 'cape_x_nam_p4_down', 'side': 'cape_x_nam_p4_side', 'up': 'cape_x_nam_p4_up'}
FIX = {'down': (1038, 1127), 'side': (1033, 1123), 'up': (1054, 1127)}
HEAD_ONLY = True
RIDE_COLORS = None   # áo choàng không có chân ngồi (trước đây kế thừa RIDE_COLORS chân đỏ của hero_chien_nam)
RIDE_HIP = {'down': {'leg_l': (432, 925), 'leg_r': (605, 925)}, 'side': {'leg_f': (480, 925), 'leg_b': (480, 925)}, 'up': {'leg_l': (363, 925), 'leg_r': (548, 925)}}   # ride_hip.py: hông cưỡi (hông thật thân trọc v2)
RIDE_CUT = None
# ride_cape.py: {'collar': (426.0, 486.0), 'front': -5.18, 'back': 22.07, 'spread': 1.66, 'droop': 0.2}
RIDE_CAPE = {'side': {'image': '/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gear_v2/out/rigsrc/cape_x_nam_p4_side_ride.png', 'grip': (430.20000000000005, 466.0), 'height_frac': 0.6001936108422071}}   # hàng ride_*: áo choàng xoè phủ mông ngựa thay áo đứng (chỉ hướng nghiêng)
for d, D in DIRS.items():
    # hàng ride_*: xương hông cưỡi (gốc root) + chân ngồi v2 (rig_build D["ride"], art/gear_v2/ride_hip.py)
    _root = next(b for b, (par, _) in D["bones"].items() if par is None)
    for _lg, _q in RIDE_HIP[d].items():
        D["bones"]["rh_" + _lg] = (_root, _q)
    D["ride"] = {"bones": {_lg: "rh_" + _lg for _lg in RIDE_HIP[d]}, "cut": RIDE_CUT, "cut_parts": ["torso"],
                 "shape": "_v2", "z_side": (4, 0)}
    D["src"] = "/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gear_v2/out/rigsrc/" + SRC[d] + ".png"
    D["fig_h"], D["feet_y"] = FIX[d]
    D["parts"] = [p for p in D["parts"] if not p.get("image")]
    if HEAD_ONLY:
        # tóc / mũ: KHÔNG cắt theo bộ phận cơ thể (cắt ngang vai, mất phần ngoài tay, nét viền chéo ở đường cắt):
        # cả lớp đi theo xương đầu; các bộ phận khác rỗng
        for p in D["parts"]:
            p.pop("fills", None)
            if p.get("name") == "torso":
                p["poly"] = [(-5000, -5000), (5000, -5000), (5000, 5000), (-5000, 5000)]
        D["parts"].sort(key=lambda p: p.get("name") != "torso")
    # vùng "đầu" của rig gốc có cạnh trên sát đỉnh đầu trọc → búi tóc / chóp mũ nhô cao bị cắt phẳng: kéo cạnh trên lên mép ảnh
    for p in D["parts"]:
        if p.get("name") == "head" and p.get("poly"):
            top = min(q[1] for q in p["poly"])
            p["poly"] = [(q[0], -2000 if q[1] == top else q[1]) for q in p["poly"]]
    if d in RIDE_CAPE:
        _rc = RIDE_CAPE[d]
        D["bones"]["cape_ride"] = ("body", _rc["grip"])
        _z = next(p["z"] for p in D["parts"] if p.get("name") == "torso")
        D["parts"].append({"name": "cape_ride", "bone": "cape_ride", "z": _z, "image": _rc["image"],
                           "height_frac": _rc["height_frac"], "grip_frac": 0.0, "visible": False})
        D["role"]["ride_vis"] = {"torso": False, "cape_ride": True}
