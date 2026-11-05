"""
gear/cape/tools/cape_anchor.py — điểm neo áo choàng từng frame cho 6 hero + ảnh kiểm chứng.

  RIG_GODOT=art/gear/cape/godot (đã chạy rig_build cho 6 spec hero_*)
  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/cape/tools/cape_anchor.py [--check]

Mỗi frame: neck = điểm cổ GẮN THÂN (xương body · vị trí nghỉ của xương head) trong ô 1x;
m = phần tuyến tính của biến đổi toàn cục xương body (xoay + co giãn thở / nhún / ngã).
Áo choàng: đặt điểm neo `anchor` của ảnh cape_p<n>_<dir> trùng neck, biến đổi theo m (cùng tỉ lệ 1x↔1x).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

A = Path(__file__).resolve().parents[3]
G = A / "gear/cape/godot"
HEROES = ["chien_nam", "chien_nu", "muu_nam", "muu_nu", "cung_nam", "cung_nu"]
DIRS = ("down", "side", "up")
ROWS = ["idle", "walk", "attack", "cast", "hurt", "die", "gather", "ride_idle", "ride_walk"]
LAYER = {"down": "behind_sheet", "side": "behind_sheet", "up": "over_sheet_under_head"}


def mat(pos, rot, scl):
    c, s = math.cos(rot), math.sin(rot)
    return np.array([[c * scl[0], -s * scl[1], pos[0]], [s * scl[0], c * scl[1], pos[1]], [0, 0, 1]])


def frames(hero, d):
    rd = json.loads((G / f"rigdata_hero_{hero}_{d}.json").read_text())
    parent = {b: p for b, p, _ in rd["bones"]}
    rest = {b: tuple(pos) for b, _, pos in rd["bones"]}
    path = rd["bone_path"]
    out = {}
    for an in ROWS:
        a = rd["anims"][an]
        tr = a["tracks"]
        lst = []
        for f in range(a["frames"]):
            Gc = {}

            def glob(b):
                if b in Gc:
                    return Gc[b]
                p = path[b]
                m = mat(tr.get(f"{p}:position", [rest[b]] * (f + 1))[f], tr.get(f"{p}:rotation", [0] * (f + 1))[f],
                        tr.get(f"{p}:scale", [(1, 1)] * (f + 1))[f])
                base = mat(rd["feet4"], 0, (1, 1)) if parent[b] is None else glob(parent[b])
                Gc[b] = base @ m
                return Gc[b]

            gb = glob("body")
            neck = gb @ np.array([rest["head"][0], rest["head"][1], 1.0])
            L = gb[:2, :2]
            lst.append({"x": round(neck[0] / 4, 2), "y": round(neck[1] / 4, 2),
                        "m": [round(float(v), 4) for v in (L[0, 0], L[0, 1], L[1, 0], L[1, 1])]})
        out[an] = lst
    return out


def build():
    data = {
        "version": 1,
        "note": ("Áo choàng dùng chung mọi hệ / giới: ảnh cape_p<n>_<dir>.png (ô 64×64, điểm neo `anchor` = tâm cổ áo, "
                 "xem cape_p<n>_<dir>.json). Mỗi frame của sheet hero: đặt anchor trùng (x, y) (ô 1x 128, gốc trên-trái), "
                 "biến đổi theo m = [a, b, c, d]: điểm ô = (x, y) + [[a, b], [c, d]] · (điểm ảnh − anchor) "
                 "(Godot: Transform2D(Vector2(a, c), Vector2(b, d), Vector2(x, y)) · dời(−anchor)); @2x nhân x, y, anchor với 2. "
                 "(x, y) = điểm cổ gắn THÂN (không theo đầu gật). THỨ TỰ VẼ: down / side -> áo choàng VẼ TRƯỚC tiên (sau "
                 "sheet giáp, vũ khí, fg, mũ); up -> sheet giáp -> vũ khí -> fg -> ÁO CHOÀNG -> mũ / tóc (nhìn từ sau áo che lưng "
                 "và che vũ khí đang ở sau lưng; mũ / tóc đè lên cổ áo). Hướng up cần sheet giáp có đầu tách lớp "
                 "(hero_<hero>_p<n>); với sheet hero cũ (đầu vẽ liền) cổ áo đè lên chân tóc ~2 px. "
                 "Hướng trái = lật ngang cả ô như sheet. Mọi frame đều hiện (kể cả die / ride)."),
        "cell": 128, "pivot": [64, 119], "rows": ROWS,
        "layer": LAYER,
        "image": {"cell": [64, 64], "anchor": {"down": [32, 7], "side": [46, 7], "up": [32, 7]}, "files": "cape_p<1-4>_<down|side|up>.png"},
        "heroes": {h: {d: frames(h, d) for d in DIRS} for h in HEROES},
    }
    (A / "gear/cape_anchor.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    return data


def place(img2, fr, anchor2=(64, 14)):
    L = np.array(fr["m"], float).reshape(2, 2)
    M = np.eye(3)
    M[:2, :2] = L
    M[:2, 2] = [fr["x"] * 2, fr["y"] * 2]
    M = M @ np.array([[1, 0, -anchor2[0]], [0, 1, -anchor2[1]], [0, 0, 1]])
    inv = np.linalg.inv(M)
    pm = np.asarray(img2).astype(np.float32)
    pm[..., :3] *= pm[..., 3:4] / 255
    ch = [np.asarray(Image.fromarray(pm[..., i], "F").transform((256, 256), Image.AFFINE, tuple(inv[:2].flatten()),
                                                                 resample=Image.BILINEAR)) for i in range(4)]
    o = np.dstack(ch)
    a = o[..., 3:4]
    o[..., :3] = np.where(a > 0, o[..., :3] * 255 / np.maximum(a, 1e-6), 0)
    o[..., 3] = np.where(o[..., 3] > 110, 255, 0)              # mép sắc như sprite
    return Image.fromarray(o.clip(0, 255).astype(np.uint8))


def compose(data, hero, d, an, f, tier, sheet, head=None):
    """ô @2x (256) theo thứ tự vẽ: sheet (đã gồm vũ khí nếu là sheet cũ) + áo choàng + đầu."""
    fr = data["heroes"][hero][d][an][f]
    r, c = ROWS.index(an), f
    box = (c * 256, r * 256, c * 256 + 256, r * 256 + 256)
    an_ = data["image"]["anchor"][d]
    cape = place(Image.open(A / f"gear/cape/sprites/cape_p{tier}_{d}@2x.png").convert("RGBA"), fr, (an_[0] * 2, an_[1] * 2))
    sh = sheet.crop(box)
    out = Image.new("RGBA", (256, 256), (125, 179, 90, 255))
    if data["layer"][d] == "behind_sheet":
        out.alpha_composite(cape)
        out.alpha_composite(sh)
        if head:
            out.alpha_composite(head.crop(box))
    else:
        out.alpha_composite(sh)
        out.alpha_composite(cape)
        if head:
            out.alpha_composite(head.crop(box))
    return out


def check(data):
    CL = A.parent / "client/assets/sprites"
    S2 = lambda p: Image.open(p).convert("RGBA").resize((1536, 2304), Image.NEAREST)
    shots = [("idle", 0), ("walk", 2), ("attack", 4), ("die", 5), ("ride_walk", 2)]
    rows = []
    # (hero, tier, sheet, head): sheet giáp có đầu tách lớp nếu có, không thì sheet cũ
    sets = [("chien_nam", 3, f"hero_chien_nam_p3", "helm_chien_p3"), ("muu_nam", 1, "hero_muu_nam_p1", "helm_muu_p1"),
            ("cung_nam", 2, "hero_cung_nam_p1", "helm_cung_p1"), ("chien_nu", 4, "hero_chien_nu_p1", "helm_chien_p1_nu"),
            ("cung_nu", 1, "hero_cung_nu_p1", "helm_cung_p1_nu"), ("muu_nu", 3, "hero_muu_nu", None)]
    for hero, tier, sh, hd in sets:
        for d in DIRS:
            sp = CL / f"{sh}_{d}.png"
            if not sp.exists():
                sp = CL / f"hero_{hero}_{d}.png"
                hd_p = None
            else:
                hd_p = CL / f"{hd}_{d}.png" if hd else None
            sheet = S2(sp)
            head = S2(hd_p) if hd_p and hd_p.exists() else None
            row = [compose(data, hero, d, an, f, tier, sheet, head) for an, f in shots]
            rows.append((f"{hero} P{tier} {d}", row))
    W, H = 256 * len(shots), 256 * len(rows)
    canvas = Image.new("RGB", (W, H))
    for i, (_, row) in enumerate(rows):
        for j, t in enumerate(row):
            canvas.paste(t.convert("RGB"), (j * 256, i * 256))
    canvas.resize((W // 2, H // 2), Image.NEAREST).save(A / "gear/cape/preview_capes.png")
    # GIF walk + idle cho 3 hero
    for hero, tier, sh, hd in sets[:3]:
        for d in DIRS:
            sp = CL / f"{sh}_{d}.png"
            sheet = S2(sp)
            head = S2(CL / f"{hd}_{d}.png")
            fr = [compose(data, hero, d, "walk", f, tier, sheet, head).resize((384, 384), Image.NEAREST).convert("RGB")
                  for f in range(6)]
            (A / "gear/cape/preview").mkdir(exist_ok=True)
            fr[0].save(A / f"gear/cape/preview/cape_{hero}_p{tier}_{d}_walk.gif", save_all=True,
                       append_images=fr[1:], duration=100, loop=0)
    print("đã ghi preview_capes.png +", len(sets[:3]) * 3, "GIF")


if __name__ == "__main__":
    d = build()
    print("cape_anchor.json:", sum(len(v) for h in d["heroes"].values() for dd in h.values() for v in dd.values()), "frame")
    if "--check" in sys.argv:
        check(d)
