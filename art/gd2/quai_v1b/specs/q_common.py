"""q_common — rig 4 chân GĐ2 (lợn / gấu / hổ) theo khuôn mon_soi_xam (art/rig/specs/mon_soi_xam.py):
side: head, tail, hind_n/hind_f/front_f/front_n · down: head, tail, front_l/front_r · up: head, tail, hind_l/hind_r.
Đa giác vẽ tay trên ảnh gốc của từng con. Animation dùng lại của sói (idle/walk kiệu/attack vồ/hurt/die)."""
import importlib.util
from pathlib import Path

ART = Path(__file__).resolve().parents[3]
RGBA = ART / "gd2/quai_v1b/work/rgba"
_s = importlib.util.spec_from_file_location("tpl_soi", ART / "rig/specs/mon_soi_xam.py")
SOI = importlib.util.module_from_spec(_s)
_s.loader.exec_module(SOI)
INP = lambda poly: {"poly": poly, "inpaint": True}  # noqa: E731
R = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]  # noqa: E731


def part(name, z, poly, **kw):
    return {"name": name, "bone": name if name != "body" else "body", "z": z, "poly": poly, **kw}


def side(src, H, root, head, tail, legs, head_poly, tail_poly, leg_polys, fills, nocut=()):
    """legs/leg_polys: dict hind_n, hind_f, front_f, front_n."""
    parts = [part("head", 6, head_poly, cut_outline=False)]
    if tail_poly:
        parts.append(part("tail", 1, tail_poly))
    for n, z in (("hind_n", 2), ("hind_f", 1), ("front_f", 1), ("front_n", 2)):
        parts.append(part(n, z, leg_polys[n], **({"cut_outline": False} if n in nocut else {})))
    parts.append({"name": "body", "bone": "body", "z": 3, "poly": None, "fills": [INP(f) for f in fills]})
    return {"src": str(RGBA / src), "feet_x": root[0], "height_px": H,
            "bones": {"root": (None, root), "body": ("root", root), "head": ("body", head), "tail": ("body", tail),
                      **{n: ("root", p) for n, p in legs.items()}},
            "parts": parts, "role": {"dir": "side", "legs": ()}}


def front(d, src, H, root, head, tail, legs, head_poly, tail_poly, leg_polys, fills, head_z=6, tail_first=False,
          nocut_legs=False, tail_z=1):
    names = ("front_l", "front_r") if d == "down" else ("hind_l", "hind_r")
    hp = part("head", head_z, head_poly, cut_outline=False)
    tp = part("tail", tail_z, tail_poly) if tail_poly else None
    parts = ([tp, hp] if tail_first else [hp, tp])
    parts = [p for p in parts if p]
    for n in names:
        parts.append(part(n, 2 if d == "down" else 1, leg_polys[n], **({"cut_outline": False} if nocut_legs else {})))
    parts.append({"name": "body", "bone": "body", "z": 3, "poly": None, "fills": [INP(f) for f in fills]})
    return {"src": str(RGBA / src), "feet_x": root[0], "height_px": H,
            "bones": {"root": (None, root), "body": ("root", root), "head": ("body", head), "tail": ("body", tail),
                      **{n: ("root", p) for n, p in zip(names, legs)}},
            "parts": parts, "role": {"dir": d, "legs": ()}}


ANIM_LIST = SOI.ANIM_LIST
