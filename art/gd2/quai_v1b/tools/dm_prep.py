"""dm_prep: ảnh đầu mục (sửa từ ảnh rig son_tac, cùng khung) -> đa giác bộ phận bám đúng silhouette CŨ,
phần mới (áo choàng / cờ) ngoài silhouette cũ -> bộ phận 'cape*' riêng. Ghi work/dm_polys.json."""
import importlib.util, json, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw
Q = Path(__file__).resolve().parents[1]; ART = Q.parents[1]
sp = importlib.util.spec_from_file_location("st", ART / "rig/specs/mon_son_tac.py"); ST = importlib.util.module_from_spec(sp); sp.loader.exec_module(ST)
OLD = {"down": "son_tac_down_rig_v1", "up": "son_tac_up_rig_v2", "side": "son_tac_side_rig_v2"}
K = np.ones((3, 3), np.uint8)
def pm(shape, poly):
    im = Image.new("L", shape[::-1], 0); ImageDraw.Draw(im).polygon([tuple(p) for p in poly], fill=1); return np.asarray(im).astype(bool)
def polys_of(mask, min_area):
    cs, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    out = []
    for c in cs:
        if cv2.contourArea(c) < min_area: continue
        a = cv2.approxPolyDP(c, 2.0, True)[:, 0, :]
        out.append([[int(x), int(y)] for x, y in a])
    return out
res = {}
for d, D in ST.DIRS.items():
    old = np.asarray(Image.open(Q / f"work/rgba/{OLD[d]}.png"))[..., 3] > 127
    new = np.asarray(Image.open(Q / f"work/rgba/dau_muc_{d}_v1.png"))[..., 3] > 127
    oldd = cv2.dilate(old.astype(np.uint8), K, iterations=8).astype(bool)
    r = {"parts": {}, "cape": []}
    for p in D["parts"]:
        if not p.get("poly"): continue
        m = pm(old.shape, p["poly"]) & oldd
        ps = polys_of(m, 500); ps.sort(key=lambda q: -cv2.contourArea(np.array(q)))
        r["parts"][p["name"]] = ps[0]
    cape = new & ~cv2.dilate(old.astype(np.uint8), K, iterations=5).astype(bool)
    cape = cv2.morphologyEx(cape.astype(np.uint8), cv2.MORPH_OPEN, K, iterations=2)
    r["cape"] = polys_of(cape, 1500)
    res[d] = r
    print(d, {k: len(v) for k, v in r["parts"].items()}, "cape", [len(c) for c in r["cape"]])
(Q / "work/dm_polys.json").write_text(json.dumps(res))
