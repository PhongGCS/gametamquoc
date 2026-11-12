"""
art/bald/make_src.py — ảnh nguồn rig "đầu trọc" cho từng phẩm:
  biến thể hair của phẩm (giáp phẩm + ĐÚNG đầu P1 gốc dán cùng chỗ) → trong đa giác phần head, điểm nào
  (a) là nội dung đầu P1 (trùng ảnh rig gốc) và (b) bị đổi khi cạo (ảnh gốc ≠ đầu trọc đã căn)
  thì lấy điểm của đầu trọc (kể cả trong suốt). Giáp của phẩm giữ nguyên.
Ra src/<hero>_<tier>_<dir>_bald.png. Đầu trọc dùng chung mọi phẩm → mặt không đổi theo giáp.

  uv run --with pillow --with numpy --with scipy python art/bald/make_src.py [hero ...]
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
ART = HERE.parent
sys.path.insert(0, str(HERE))
from align import HEROES, DIRS, orig_path  # noqa: E402

TIERS = ["p1", "p2", "p3", "p4", "p5", "p6"]


def load(path):
    """nạp spec; bỏ module phụ nó import (p34_common, gear_common… trùng tên giữa các nhánh) để lần sau nạp đúng bản."""
    before, path0 = set(sys.modules), list(sys.path)
    s = importlib.util.spec_from_file_location(Path(path).stem, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    art = str(Path(__file__).resolve().parents[1 if "make_src" in __file__ else 2])
    for k in set(sys.modules) - before:  # chỉ module phụ của spec (trong art/), không đụng numpy…
        if str(getattr(sys.modules[k], "__file__", "") or "").startswith(art):
            del sys.modules[k]
    sys.path[:] = path0
    return m


def tier_spec(hero, tier):
    """spec phẩm có ảnh nguồn còn trên đĩa (P2 của Chiến / Mưu có spec cũ ở gear/B, gear/D đã mất ảnh)."""
    for f in sorted(ART.glob(f"gear/**/specs/hero_{hero}_{tier}.py"), key=lambda f: ("/P" not in str(f), str(f))):
        if Path(load(f).DIRS["down"]["src"]).exists():
            return f
    raise FileNotFoundError(f"không có spec còn ảnh nguồn: {hero} {tier}")


def poly_mask(shape, poly):
    im = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(im).polygon([tuple(p) for p in poly], fill=255)
    return np.asarray(im) > 0


def dist(a, b):
    return np.sqrt(((a[..., :3].astype(int) - b[..., :3].astype(int)) ** 2).sum(-1))


def main():
    heroes = sys.argv[1:] or HEROES
    (HERE / "src").mkdir(exist_ok=True)
    for hero in heroes:
        base = load(ART / f"rig/specs/hero_{hero}.py")
        for d in DIRS:
            o = np.asarray(Image.open(orig_path(hero, d)).convert("RGBA"))
            b = np.asarray(Image.open(HERE / f"aligned/{hero}_{d}.png").convert("RGBA"))
            head = next(p for p in base.DIRS[d]["parts"] if p["name"] == "head")
            pm = poly_mask(o.shape, head["poly"])
            ny = int(base.DIRS[d]["bones"]["head"][1][1])
            oa, ba = o[..., 3] > 127, b[..., 3] > 127
            changed = (oa != ba) | (oa & ba & (dist(o, b) > 45))
            for tier in TIERS:
                m = load(tier_spec(hero, tier))
                face = Path(m.DIRS[d]["src"])
                hair = face.with_name(face.name.replace("_face.png", "_hair.png"))
                t = np.asarray(Image.open(hair if hair.exists() else face).convert("RGBA")).copy()
                ta = t[..., 3] > 127
                p1 = (ta == oa) & (~ta | (dist(t, o) < 30))     # điểm của đầu P1 gốc trong ảnh phẩm
                rep = pm & changed & p1
                t[rep] = b[rep]
                # vụn của ảnh phẩm (mẩu mũ / lọn tóc riêng) trong đa giác đầu, trên cổ, ngoài bóng đầu trọc → xoá
                above = np.zeros_like(pm)
                above[:ny] = True
                junk = pm & above & ~ba & (t[..., 3] > 0)
                t[junk, 3] = 0
                rep |= junk
                # mảnh rời nhỏ (lọn đuôi tóc / vệt sót dưới cổ) không dính vào người → xoá
                lab, n = ndimage.label(t[..., 3] > 0, structure=np.ones((3, 3)))
                if n > 1:
                    sz = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
                    for j, z in enumerate(sz):
                        if z < 2500:
                            t[lab == j + 1, 3] = 0
                Image.fromarray(t).save(HERE / f"src/{hero}_{tier}_{d}_bald.png")
                print(f"{hero}_{tier}_{d}: thay {int(rep.sum())} điểm (nguồn {hair.name if hair.exists() else face.name})")


if __name__ == "__main__":
    main()
