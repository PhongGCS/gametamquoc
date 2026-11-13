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
# SỌ MỘT BẢN (AD 2026-11-13): hệ số co / giãn khối đầu quanh điểm nối cổ cho từng hero × hướng, để sọ mọi nhân vật
# cùng cỡ chuẩn (đo @2x: bề ngang cách đỉnh 32 px = 73 px) → một mũ khớp mọi bộ. Sinh bởi art/bald/skull.py.
import json  # noqa: E402
SKULL = json.loads((BALD / "skull.json").read_text()) if (BALD / "skull.json").exists() else {}


def _scale_head(src, hero, d, D):
    """ảnh nguồn + đa giác head đã co giãn quanh xương cổ (ảnh lưu art/bald/scaled/)."""
    f = SKULL.get(hero, {}).get(d, 1.0)
    head = next(p for p in D["parts"] if p["name"] == "head")
    px, py = D["bones"]["head"][1]
    if abs(f - 1) < 1e-4:
        return src
    head["poly"] = [[px + (x - px) * f, py + (y - py) * f] for x, y in head["poly"]]
    import hashlib
    key_ = hashlib.md5(f"{Path(src).resolve()}|{Path(src).stat().st_mtime_ns}".encode()).hexdigest()[:10]
    out = BALD / "scaled" / (Path(src).stem + f"_{f:.4f}_{key_}.png")  # khoá theo đường dẫn + mtime (src_old trùng tên src)
    if not out.exists():
        import numpy as np
        from PIL import Image, ImageDraw
        im = Image.open(src).convert("RGBA")
        a = np.asarray(im).copy()
        def pm(poly):
            m = Image.new("L", im.size, 0)
            ImageDraw.Draw(m).polygon([tuple(q) for q in poly], fill=255)
            m = np.asarray(m) > 0
            m[int(py):] = False
            return m
        inv = 1.0 / f
        sc = np.asarray(im.transform(im.size, Image.AFFINE, (inv, 0, px - px * inv, 0, inv, py - py * inv), resample=Image.BICUBIC))
        old = pm([[px + (x - px) / f, py + (y - py) / f] for x, y in head["poly"]])
        new = pm(head["poly"])
        a[old, 3] = 0
        b = sc.copy()
        b[..., 3] = np.where(b[..., 3] > 127, 255, 0)
        a[new] = b[new]
        out.parent.mkdir(exist_ok=True)
        Image.fromarray(a).save(out)
    return str(out)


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
        D["src"] = _scale_head(str(BALD / f"src/{hero}_{tier}_{d}_bald.png"), hero, d, D)
        dirs[d] = D
    return m, dirs


def make_hair(hero):
    m = load(tier_spec(hero, "p1"))
    dirs = {}
    for d, D in m.DIRS.items():
        D = copy.deepcopy(D)
        face = Path(D["src"])
        front = BALD / f"face/hair_{hero}_{d}.png"  # tóc THUẦN vẽ lại chính diện (face/integrate_front.py)
        hsrc = str(face.with_name(face.name.replace("_face.png", "_hair.png")))
        if front.exists():  # tóc thuần dán lên ảnh gốc đã xoá vùng đầu (thân ẩn vẫn còn để rig cắt đa giác)
            out = BALD / "scaled" / f"hairsrc_{hero}_{d}_{int(front.stat().st_mtime)}.png"
            if not out.exists():
                import numpy as np
                from PIL import Image, ImageDraw
                im = Image.open(hsrc).convert("RGBA")
                a = np.asarray(im).copy()
                hp = next(p for p in D["parts"] if p["name"] == "head")
                hm_ = Image.new("L", im.size, 0)
                ImageDraw.Draw(hm_).polygon([tuple(q) for q in hp["poly"]], fill=255)
                hm_ = np.asarray(hm_) > 0
                hm_[int(D["bones"]["head"][1][1]):] = False
                a[hm_, 3] = 0
                f = np.asarray(Image.open(front).convert("RGBA"))
                a[f[..., 3] > 0] = f[f[..., 3] > 0]
                out.parent.mkdir(exist_ok=True)
                Image.fromarray(a).save(out)
            hsrc = str(out)
        D["src"] = _scale_head(hsrc, hero, d, D)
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
