"""
Spec rig chuẩn ghép lớp (AD 2026-11-13): thân đầu TRỌC + lớp tóc riêng.
  make(hero, tier)          -> spec phẩm gốc (biến thể face), ảnh nguồn = art/bald/src/<hero>_<tier>_<dir>_bald.png
  make_hair(hero)           -> spec P1 (biến thể hair: đầu gốc), CHỈ hiện phần head -> lớp tóc hair_<hero>_<dir>
Đa giác / xương / animation / fig_h / feet_y giữ nguyên spec phẩm -> đầu trọc, lớp tóc, mũ trùng khít mọi phẩm.
"""
import copy
import importlib.util
import sys
from pathlib import Path

ART = Path(__file__).resolve().parents[2]
BALD = ART / "bald"


def load(path):
    before, path0 = set(sys.modules), list(sys.path)
    s = importlib.util.spec_from_file_location(Path(path).stem + "_src", path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    art = str(Path(__file__).resolve().parents[1 if "make_src" in __file__ else 2])
    for k in set(sys.modules) - before:  # chỉ module phụ của spec (trong art/), không đụng numpy…
        if str(getattr(sys.modules[k], "__file__", "") or "").startswith(art):
            del sys.modules[k]
    sys.path[:] = path0
    return m


def tier_spec(hero, tier):
    for f in sorted(ART.glob(f"gear/**/specs/hero_{hero}_{tier}.py"), key=lambda f: ("/P" not in str(f), str(f))):
        if Path(load(f).DIRS["down"]["src"]).exists():
            return f
    raise FileNotFoundError(f"{hero} {tier}")


def make(hero, tier):
    m = load(tier_spec(hero, tier))
    dirs = {}
    for d, D in m.DIRS.items():
        D = copy.deepcopy(D)
        D["src"] = str(BALD / f"src/{hero}_{tier}_{d}_bald.png")
        dirs[d] = D
    return m, dirs


def make_hair(hero):
    m = load(tier_spec(hero, "p1"))
    dirs = {}
    for d, D in m.DIRS.items():
        D = copy.deepcopy(D)
        face = Path(D["src"])
        D["src"] = str(face.with_name(face.name.replace("_face.png", "_hair.png")))
        # chỉ phần đầu; thân giữ lại (ẩn) để cắt đa giác như cũ; bỏ tay / chân / vũ khí / cuốc (animation tự bật cuốc)
        D["parts"] = [p for p in D["parts"] if p["name"] == "head" or p.get("poly", 0) is None]
        for p in D["parts"]:
            if p["name"] != "head":
                p["visible"] = False
        dirs[d] = D
    return m, dirs


def make_helm(hero, tier):
    """đầu đội mũ (biến thể full của phẩm), chỉ phần head -> helm_<hệ>_p<n>[_nu]_<dir> cho mũ vẽ sẵn trong ảnh giáp."""
    m = load(tier_spec(hero, tier))
    dirs = {}
    for d, D in m.DIRS.items():
        D = copy.deepcopy(D)
        face = Path(D["src"])
        D["src"] = str(face.with_name(face.name.replace("_face.png", "_full.png")))
        D["parts"] = [p for p in D["parts"] if p["name"] == "head" or p.get("poly", 0) is None]
        for p in D["parts"]:
            if p["name"] != "head":
                p["visible"] = False
        dirs[d] = D
    return m, dirs
