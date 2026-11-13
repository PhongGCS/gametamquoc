"""Spec sinh tự động (art/gear_v2/make_spec.py): lớp trang bị v2 cắt theo rig hero_chien_nam."""
import copy, importlib.util
from pathlib import Path
_p = Path(__file__).resolve().parents[1] / "hero_chien_nam.py"
_s = importlib.util.spec_from_file_location("base", _p); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_m).items() if k.isupper()})
CODE = "g2_hair2_nu_full_bui_mai_bang"
ANIMS = _m.ANIMS
DIRS = copy.deepcopy(_m.DIRS)
SRC = {'down': 'hair2_nu_full_bui_mai_bang_down', 'side': 'hair2_nu_full_bui_mai_bang_side', 'up': 'hair2_nu_full_bui_mai_bang_up'}
FIX = {'down': (1038, 1127), 'side': (1033, 1123), 'up': (1054, 1127)}
HEAD_ONLY = True
for d, D in DIRS.items():
    D["src"] = "/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gear_v2/out/rigsrc/" + SRC[d] + ".png"
    D["fig_h"], D["feet_y"] = FIX[d]
    D["parts"] = [p for p in D["parts"] if not p.get("image")]
    if HEAD_ONLY:
        # tóc / mũ: KHÔNG cắt theo bộ phận cơ thể (cắt ngang vai, mất phần ngoài tay, nét viền chéo ở đường cắt):
        # cả lớp đi theo xương đầu; các bộ phận khác rỗng
        for p in D["parts"]:
            p.pop("fills", None)
            if p.get("name") == "head":
                p["poly"] = [(-5000, -5000), (5000, -5000), (5000, 5000), (-5000, 5000)]
        D["parts"].sort(key=lambda p: p.get("name") != "head")
    # vùng "đầu" của rig gốc có cạnh trên sát đỉnh đầu trọc → búi tóc / chóp mũ nhô cao bị cắt phẳng: kéo cạnh trên lên mép ảnh
    for p in D["parts"]:
        if p.get("name") == "head" and p.get("poly"):
            top = min(q[1] for q in p["poly"])
            p["poly"] = [(q[0], -2000 if q[1] == top else q[1]) for q in p["poly"]]
