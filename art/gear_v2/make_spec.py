"""make_spec.py <code> <name_down> <name_side> <name_up> → art/rig/specs/g2/<code>.py dựa trên hero_chien_nam:
src = out/rigsrc/<name>.png, khoá fig_h/feet_y/feet_x theo ảnh rig Nam gốc, bỏ bộ phận vũ khí/công cụ (image)."""
import sys, os, numpy as np
from PIL import Image
code, *names = sys.argv[1:]
os.makedirs('../rig/specs/g2', exist_ok=True)
G = os.path.abspath('out/rigsrc')
FIX = {}
for d in ('down', 'side', 'up'):
    a = np.asarray(Image.open(f'../buoc2/work/rgba/chien_nam_{d}_rig_v1.png'))[..., 3] > 127; ys = np.nonzero(a)[0]
    FIX[d] = (int(ys.max() - ys.min() + 1), int(ys.max()))
src = dict(zip(('down', 'side', 'up'), names))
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
for d, D in DIRS.items():
    D["src"] = "{G}/" + SRC[d] + ".png"
    D["fig_h"], D["feet_y"] = FIX[d]
    D["parts"] = [p for p in D["parts"] if not p.get("image")]
''')
print('spec', code)
