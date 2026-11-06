"""mon_son_tac_dau_muc — Thủ Lĩnh Sơn Trại (H, TINH ANH). Rig = mon_son_tac (art/rig/specs/mon_son_tac.py) giữ nguyên
xương / tư thế / animation; ảnh gốc = ảnh rig son_tac sửa bằng nano (cùng khung): áo đỏ thẫm, băng sắt trán, áo choàng
đỏ, cổ lông, cờ lưng. Đa giác bộ phận bám silhouette CŨ (tools/dm_prep.py -> work/dm_polys.json); phần mới ngoài
silhouette cũ (áo choàng, cờ) = bộ phận cape* gắn thân (down: sau cùng; up: trước tay/chân; side: sau thân).
Hàng 6 'skill' 8 frame: Bổ Sơn — nhảy lên bổ rìu xuống đất (frame 5 TRÚNG)."""
import copy, importlib.util, json, math
from pathlib import Path

Q = Path(__file__).resolve().parents[1]; ART = Q.parents[1]
_s = importlib.util.spec_from_file_location("tpl_son_tac", ART / "rig/specs/mon_son_tac.py")
ST = importlib.util.module_from_spec(_s); _s.loader.exec_module(ST)
RGBA = Q / "work/rgba"
P = json.loads((Q / "work/dm_polys.json").read_text())
CODE = "mon_son_tac_dau_muc"
CAPE_Z = {"down": 0, "up": 4, "side": 1}
AXE = str(RGBA / "axe_v1.png")


def _mk(d):
    D = copy.deepcopy(ST.DIRS[d])
    D["src"] = str(RGBA / f"dau_muc_{d}_v2.png")
    limbs = [p for p in D["parts"] if p.get("poly")]
    for p in D["parts"]:
        if p["name"] in P[d]["parts"]:
            p["poly"] = [tuple(q) for q in P[d]["parts"][p["name"]]]
        if p.get("image"):
            p["image"] = AXE
    # áo choàng: tô bù chỗ tay / chân che (lộ ra khi tay vung) bằng màu áo choàng
    capes = [{"name": f"cape{i}", "bone": "body", "z": CAPE_Z[d], "poly": [tuple(q) for q in c],
              "cut_outline": False, "fills": []} for i, c in enumerate(P[d]["cape"])]
    if d == "down":   # mỗi tay: tô bù vào mảnh áo choàng gần nhất (cùng phía), lộ ra khi tay vung
        cen = lambda poly: (sum(q[0] for q in poly) / len(poly), sum(q[1] for q in poly) / len(poly))  # noqa: E731
        for p in limbs:
            if not p["name"].startswith("arm"):
                continue
            ax, ay = cen(p["poly"])
            near = [c for c in capes if cen(c["poly"])[1] > 650]          # bỏ cờ (trên cao)
            c = min(near, key=lambda c: (cen(c["poly"])[0] - ax) ** 2 + (cen(c["poly"])[1] - ay) ** 2)
            c["fills"].append({"poly": p["poly"], "inpaint": True})
    # thứ tự: tay/chân/đầu giành điểm ảnh trước, rồi áo choàng, cuối cùng thân (phần còn lại)
    out = [p for p in D["parts"] if p.get("poly")] + capes + [p for p in D["parts"] if not p.get("poly")]
    D["parts"] = out
    for p in D["parts"]:
        if p["name"] == "torso":
            p["cut_outline"] = False
    return D


DIRS = {d: _mk(d) for d in ("down", "up", "side")}

#                    0     1     2     3     4     5     6     7
_MAP = [0, 1, 2, 2, 3, 4, 4, 5]          # frame skill -> frame attack (bổ rìu) của son_tac
_JY = [2, 1, -9, -15, -8, 1, 1, 0]       # nhảy lên rồi đáp (y dương = xuống)
_SY = [0.9, 0.95, 1.04, 1.04, 1.0, 0.88, 0.92, 1.0]


def skill(f, n, role):
    fr = ST.attack(_MAP[f], 6, role)
    b = fr["bones"]
    root = b.setdefault("root", {})
    root["y"] = root.get("y", 0) + _JY[f]
    if role["dir"] == "side":
        root["x"] = root.get("x", 0) + [0, -2, 2, 5, 8, 9, 8, 3][f]
    body = b.setdefault("body", {})
    body["sy"] = body.get("sy", 1) * _SY[f]
    body["sx"] = body.get("sx", 1) * (1 + (1 - _SY[f]) * 0.5)
    return fr


ANIM_LIST = {**ST.ANIM_LIST, "skill": (8, 12, False, skill)}
ANIMS = {d: ANIM_LIST for d in DIRS}
