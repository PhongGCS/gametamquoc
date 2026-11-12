"""
art/tools/render_map.py — vẽ bố cục 1 map từ dữ liệu server (nền terrain, đường, sông, tường, đồ vật, NPC, bãi quái,
điểm / hộ tống Sử Ký) bằng chính ảnh trong client/assets/sprites. Dùng khi không chụp được trong game (headless).

  cargo run --release -- --dump-maps <tmp> <map…>      (trong server/)
  uv run --python 3.12 --with pillow python art/tools/render_map.py <tmp>/<map>.json <out.png> [scale=0.25] [--labels]

Không phải bản vẽ chính xác của Godot (không có decal / bóng / y-sort theo khúc tường), đủ để duyệt bố cục.
"""

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
SPR = ROOT / "client/assets/sprites"
_cache = {}


def tex(code):
    if code not in _cache:
        p = SPR / f"{code}.png"
        _cache[code] = Image.open(p).convert("RGBA") if p.exists() else None
    return _cache[code]


def bbox_alpha(im):
    return im.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox() or (0, 0, im.width, im.height)


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    S = float(sys.argv[3]) if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else 0.25
    labels = "--labels" in sys.argv
    m = json.loads(src.read_text())
    W, H = int(m["w"]), int(m["h"])
    skin = m.get("wall_skin", "")
    img = Image.new("RGBA", (int(W * S), int(H * S)), (120, 160, 90, 255))

    def sc(v):
        return int(round(v * S))

    # ---- nền theo vùng (vùng sau đè vùng trước)
    for z in m.get("zones", []):
        t = tex("terrain_" + z["ground"])
        x, y, w, h = z["rect"]
        if t is None:
            continue
        ts = t.resize((max(1, sc(t.width)), max(1, sc(t.height))))
        layer = Image.new("RGBA", img.size)
        for tx in range(0, img.width, ts.width):
            for ty in range(0, img.height, ts.height):
                layer.paste(ts, (tx, ty))
        mask = Image.new("L", img.size, 0)
        d = ImageDraw.Draw(mask)
        if z.get("poly"):
            d.polygon([(sc(px), sc(py)) for px, py in z["poly"]], fill=255)
        else:
            d.rectangle([sc(x), sc(y), sc(x + w), sc(y + h)], fill=255)
        img.paste(layer, (0, 0), mask)
    d = ImageDraw.Draw(img)
    for r in m.get("water", []):
        d.line([(sc(a), sc(b)) for a, b in r["pts"]], fill=(70, 120, 160, 255), width=max(1, sc(r["w"])), joint="curve")
    road = tex("terrain_road")
    for r in m.get("roads", []):
        col = (176, 150, 112, 255) if r["k"] != "street" else (170, 165, 150, 255)
        d.line([(sc(a), sc(b)) for a, b in r["pts"]], fill=col, width=max(1, sc(r["w"])), joint="curve")
    for b in m.get("bridges", []):
        x, y, w, h = b
        d.rectangle([sc(x), sc(y), sc(x + w), sc(y + h)], fill=(140, 100, 60, 255), outline=(60, 40, 20, 255))
    if m.get("safe") and m["safe"][2] > 0:
        x, y, w, h = m["safe"]
        d.rectangle([sc(x), sc(y), sc(x + w), sc(y + h)], outline=(255, 255, 255, 160), width=2)

    # ---- vật đứng (tường, deco, NPC) sắp theo y chân
    items = []
    walls = m.get("walls", [])
    kinds = m.get("wall_kinds", [])
    for i, rc in enumerate(walls):
        k = kinds[i] if i < len(kinds) else "cliff"
        items.append((rc[1] + rc[3], "wall", k, rc))
    for o in m.get("deco", []):
        items.append((o["y"], "deco", o["k"], (o["x"], o["y"])))
    for n in m.get("npcs", []):
        items.append((n["y"], "npc", n.get("sprite") or n["id"], (n["x"], n["y"], n["id"])))
    items.sort(key=lambda t: t[0])

    def paste(im, x, y, scale=1.0, flip=False):
        """Dán ảnh với chân (giữa cạnh dưới phần có hình) tại (x, y) thế giới."""
        bb = bbox_alpha(im)
        im = im.crop(bb)
        if flip:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        w, h = max(1, sc(im.width * scale)), max(1, sc(im.height * scale))
        im = im.resize((w, h))
        img.alpha_composite(im, (sc(x) - w // 2, sc(y) - h))

    def skinned(code):
        if not skin:
            return code
        alt = {"prop_wall_town": f"prop_wall_{skin}", "prop_wall_town_v": f"prop_wall_{skin}_v",
               "prop_wall_corner": f"prop_wall_{skin}_corner", "prop_gate": f"prop_gate_{skin}"}.get(code, code)
        return alt if tex(alt) is not None else code

    for _, typ, k, v in items:
        if typ == "wall":
            x, y, w, h = v
            if k == "town_wall" and w >= h:
                t = tex(skinned("prop_wall_town"))
                seg = t.crop(bbox_alpha(t))
                cx = x
                while cx < x + w - 1:
                    ww = min(seg.width, x + w - cx)
                    piece = seg.crop((0, 0, int(ww), seg.height))
                    pw, ph = max(1, sc(piece.width)), max(1, sc(piece.height))
                    img.alpha_composite(piece.resize((pw, ph)), (sc(cx), sc(y + h) - ph))
                    cx += ww
            elif k == "town_wall":
                t = tex(skinned("prop_wall_town_v"))
                seg = t.crop(bbox_alpha(t))
                east = x > W / 2
                if east:
                    seg = seg.transpose(Image.FLIP_LEFT_RIGHT)
                cy = y
                while cy < y + h - 1:
                    hh = min(seg.height, y + h - cy)
                    piece = seg.crop((0, 0, seg.width, int(hh)))
                    pw, ph = max(1, sc(piece.width)), max(1, sc(piece.height))
                    img.alpha_composite(piece.resize((pw, ph)), (sc(x + w / 2) - pw // 2, sc(cy)))
                    cy += hh
            elif k in ("fence", "fence_v", "cliff", "mine_wall"):
                code = {"fence": "prop_fence", "fence_v": "prop_fence_v", "cliff": "prop_cliff", "mine_wall": "prop_mine_wall"}[k]
                t = tex(code)
                if t is None:
                    d.rectangle([sc(x), sc(y), sc(x + w), sc(y + h)], fill=(110, 90, 70, 255))
                    continue
                seg = t.crop(bbox_alpha(t))
                if k == "fence_v":
                    cy = y
                    while cy < y + h - 1:
                        img.alpha_composite(seg.resize((max(1, sc(seg.width)), max(1, sc(seg.height)))), (sc(x + w / 2 - seg.width / 2), sc(cy)))
                        cy += seg.height
                else:
                    cx = x
                    while cx < x + w - 1:
                        ww = min(seg.width, x + w - cx)
                        piece = seg.crop((0, 0, int(ww), seg.height))
                        img.alpha_composite(piece.resize((max(1, sc(piece.width)), max(1, sc(piece.height)))), (sc(cx), sc(y + h) - sc(piece.height)))
                        cx += ww
            else:
                code = skinned("prop_" + k) if k == "wall_corner" else "prop_" + k
                if k == "wall_corner":
                    code = skinned("prop_wall_corner")
                t = tex(code)
                if t is None:
                    d.rectangle([sc(x), sc(y), sc(x + w), sc(y + h)], fill=(90, 80, 70, 255))
                    continue
                bb = bbox_alpha(t)
                if k == "rock":
                    s = max(0.6, min(2.0, min(w, h * 1.6) / max(1, bb[2] - bb[0])))
                else:
                    s = w / max(1, bb[2] - bb[0])
                paste(t, x + w / 2, y + h, s)
        elif typ == "deco":
            x, y = v
            if k == "gate":
                t, s = tex(skinned("prop_gate")), 1.25
            elif k == "gate_side":
                t, s = tex("prop_gate_side"), 1.0
            else:
                t, s = tex("prop_" + k), 1.0
            if t is None:
                d.ellipse([sc(x) - 3, sc(y) - 3, sc(x) + 3, sc(y) + 3], fill=(255, 0, 255, 255))
                continue
            if tex("prop_" + k + "_anim") is not None and t.width > t.height * 1.5:
                t = t.crop((0, 0, t.height, t.height))
            paste(t, x, y, s, flip=(k == "gate_side" and x > W / 2))
        else:
            x, y, nid = v
            t = tex(f"npc_{k}_down") or tex(f"npc_{nid}_down")
            if t is not None:
                fr = t.crop((0, 0, t.height // 2 if t.width > t.height else t.width, t.height // 2 if t.width > t.height else t.height))
                fr = t.crop((0, 0, 128, 128)) if t.width >= 512 else fr
                paste(fr, x, y, 1.0)
            else:
                d.ellipse([sc(x) - 5, sc(y) - 10, sc(x) + 5, sc(y)], fill=(46, 139, 87, 255), outline=(0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Unicode.ttf", 11)
    except Exception:
        font = ImageFont.load_default()
    for p in m.get("portals", []):
        x, y, w, h = p["rect"]
        d.rectangle([sc(x), sc(y), sc(x + w), sc(y + h)], outline=(80, 200, 255, 255), width=2)
        d.text((sc(x), sc(y) - 13), "→ " + p["label"], fill=(255, 255, 255, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0, 255))
    for c in m.get("camps", []):
        r = max(c["r"], 40)
        d.ellipse([sc(c["x"] - r), sc(c["y"] - r), sc(c["x"] + r), sc(c["y"] + r)], outline=(220, 40, 40, 255), width=1)
        mt = tex(f"mon_{c['mon']}_down")
        if mt is not None:
            paste(mt.crop((0, 0, 128, 128)), c["x"], c["y"], 0.9)
        if labels:
            d.text((sc(c["x"]) - 20, sc(c["y"]) + 2), c["mon"], fill=(255, 220, 220, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0, 255))
    for n in m.get("nodes", []):
        d.ellipse([sc(n["x"]) - 3, sc(n["y"]) - 3, sc(n["x"]) + 3, sc(n["y"]) + 3], fill=(250, 230, 80, 255), outline=(0, 0, 0, 255))
        if labels and not n["kind"] in ("cay", "thao_duoc", "quang_sat", "quang_dong", "huyen_thiet", "linh_chi"):
            d.text((sc(n["x"]) + 4, sc(n["y"]) - 6), n["kind"], fill=(255, 255, 160, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0, 255))
    for p in m.get("sk_points", []):
        r = p["r"]
        d.ellipse([sc(p["x"] - r), sc(p["y"] - r), sc(p["x"] + r), sc(p["y"] + r)], outline=(255, 200, 0, 255), width=2)
        if labels:
            d.text((sc(p["x"]) - 30, sc(p["y"]) - 8), p["id"].replace("pt_", ""), fill=(255, 230, 120, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0, 255))
    for e in m.get("sk_escorts", []):
        pts = [tuple(e["from"])] + [tuple(p) for p in e["path"]]
        d.line([(sc(a), sc(b)) for a, b in pts], fill=(255, 140, 0, 255), width=2)
        d.ellipse([sc(pts[0][0]) - 5, sc(pts[0][1]) - 5, sc(pts[0][0]) + 5, sc(pts[0][1]) + 5], fill=(255, 140, 0, 255))
        if labels:
            d.text((sc(pts[0][0]) + 6, sc(pts[0][1])), e["id"], fill=(255, 190, 120, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0, 255))
    if labels:
        for n in m.get("npcs", []):
            d.text((sc(n["x"]) - 20, sc(n["y"]) + 2), n["id"], fill=(200, 255, 200, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0, 255))
        for gx in range(0, W, 400):
            d.line([(sc(gx), 0), (sc(gx), 6)], fill=(0, 0, 0, 255))
            d.text((sc(gx) + 1, 0), str(gx), fill=(0, 0, 0, 255), font=font)
        for gy in range(0, H, 400):
            d.line([(0, sc(gy)), (6, sc(gy))], fill=(0, 0, 0, 255))
            d.text((0, sc(gy) + 1), str(gy), fill=(0, 0, 0, 255), font=font)
    d.text((6, img.height - 18), f"{m['name']} ({m['id']})", fill=(255, 255, 255, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0, 255))
    img.convert("RGB").save(out)
    print(out)


if __name__ == "__main__":
    main()
