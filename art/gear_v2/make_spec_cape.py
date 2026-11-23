"""make_spec_cape.py (bản make_spec.py cho áo choàng: cả lớp đi nguyên khối theo xương THÂN — không cắt theo chân/tay,
không thì vạt áo dưới cùng theo xương chân → mảnh vụn lòi dưới bàn chân khi đi)
make_spec.py <code> <name_down> <name_side> <name_up> → art/rig/specs/g2/<code>.py dựa trên hero_chien_nam:
src = out/rigsrc/<name>.png, khoá fig_h/feet_y/feet_x theo ảnh rig Nam gốc, bỏ bộ phận vũ khí/công cụ (image).
Cưỡi ngựa, hướng nghiêng (ride_cape.py): áo choàng đứng chỉ dời xuống thì thành mẩu cụt trên yên → hàng ride_* thay bộ
phận "torso" bằng bộ phận ảnh "cape_ride" (ảnh rig nghiêng xoè quạt ra sau, phủ mông ngựa; xương cape_ride con của body),
qua D["role"]["ride_vis"] (anims_common._ride). Hàng khác không đổi; hướng xuống / lên giữ như cũ (áo khuất sau người /
dưới lớp mông ngựa)."""
import sys, os, numpy as np
from PIL import Image
from ride_hip import SPEC_LOOP, ride_hip
from ride_cape import ride_cape
code, *names = sys.argv[1:]
os.makedirs('../rig/specs/g2', exist_ok=True)
G = os.path.abspath('out/rigsrc')
FIX = {}
for d in ('down', 'side', 'up'):
    a = np.asarray(Image.open(f'../buoc2/work/rgba/chien_nam_{d}_rig_v1.png'))[..., 3] > 127; ys = np.nonzero(a)[0]
    FIX[d] = (int(ys.max() - ys.min() + 1), int(ys.max()))
head_only = True   # = nguyên khối (xem WHOLE)
src = dict(zip(('down', 'side', 'up'), names))
gender = 'nu' if ('_nu_' in code or code.endswith('_nu')) else 'nam'
rc = ride_cape(src['side'], FIX['side'][0])
RIDE_CAPE = {'side': {'image': rc['image'], 'grip': rc['grip'], 'height_frac': rc['ih'] / FIX['side'][0]}}
RC_INFO = rc['info']
open(f'../rig/specs/g2/{code}.py', 'w').write(f'''"""Spec sinh tự động (art/gear_v2/make_spec.py): lớp trang bị v2 cắt theo rig hero_chien_nam."""
import copy, importlib.util
from pathlib import Path
_p = Path(__file__).resolve().parents[1] / "hero_chien_nam.py"
_s = importlib.util.spec_from_file_location("base", _p); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
globals().update({{k: v for k, v in vars(_m).items() if k.isupper()}})
CODE = "{code}"
ANIMS = _m.ANIMS
DIRS = copy.deepcopy(_m.DIRS)
SRC = {src!r}
FIX = {FIX!r}
HEAD_ONLY = {head_only!r}
RIDE_COLORS = None   # áo choàng không có chân ngồi (trước đây kế thừa RIDE_COLORS chân đỏ của hero_chien_nam)
RIDE_HIP = {ride_hip(gender)!r}   # ride_hip.py: hông cưỡi (hông thật thân trọc v2)
RIDE_CUT = None
# ride_cape.py: {RC_INFO!r}
RIDE_CAPE = {RIDE_CAPE!r}   # hàng ride_*: áo choàng xoè phủ mông ngựa thay áo đứng (chỉ hướng nghiêng)
for d, D in DIRS.items():
{SPEC_LOOP}    D["src"] = "{G}/" + SRC[d] + ".png"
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
        D["parts"].append({{"name": "cape_ride", "bone": "cape_ride", "z": _z, "image": _rc["image"],
                           "height_frac": _rc["height_frac"], "grip_frac": 0.0, "visible": False}})
        D["role"]["ride_vis"] = {{"torso": False, "cape_ride": True}}
''')
print('spec', code)
