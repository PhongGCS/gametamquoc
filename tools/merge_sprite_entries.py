#!/usr/bin/env python3
"""Gộp art/gd2/*/sprites_entries.json (nhánh vẽ giao) vào client/assets/sprites/sprites.json.

- Giữ định dạng 1 dòng / mục, mục cũ giữ nguyên thứ tự, mục mới thêm cuối.
- Quái / boss giao theo hướng (mon_x_down …): thêm mục gốc `mon_x` (client tra meta theo mã không có hướng)
  mang cell / pivot / rows. Sheet quái có 6 hàng (tinh anh) → rows có thêm "skill" (hàng 5, 8 frame).
- Chạy lại bao nhiêu lần cũng được (idempotent): python3 tools/merge_sprite_entries.py
"""
import glob
import json
import os
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPR = os.path.join(ROOT, "client/assets/sprites")
MANIFEST = os.path.join(SPR, "sprites.json")
MON_ROWS = {"idle": [0, 4], "walk": [1, 6], "atk": [2, 6], "hurt": [3, 2], "dead": [4, 6]}
ELITE_ROWS = dict(MON_ROWS, skill=[5, 8])


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def main():
    cur = json.load(open(MANIFEST))
    add = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "art/gd2/*/sprites_entries.json"))):
        add.update(json.load(open(f)))
    # mục gốc cho quái / boss
    for k, v in list(add.items()):
        if not (k.startswith("mon_") or k.startswith("boss_")):
            continue
        for d in ("_down", "_side", "_up"):
            if k.endswith(d):
                base = k[: -len(d)]
                e = {"cell": v.get("cell"), "pivot": v.get("pivot")}
                rows = v.get("rows")
                if rows is None and k.startswith("mon_"):
                    png = os.path.join(SPR, k + ".png")
                    if os.path.exists(png) and v.get("cell"):
                        _, h = png_size(png)
                        rows = ELITE_ROWS if h >= 6 * v["cell"][1] else None
                if rows:
                    e["rows"] = rows
                add.setdefault(base, {k2: v2 for k2, v2 in e.items() if v2 is not None})
    n_new = sum(1 for k in add if k not in cur)
    cur.update(add)
    lines = ["{"]
    keys = list(cur.keys())
    for i, k in enumerate(keys):
        lines.append("  %s: %s%s" % (json.dumps(k), json.dumps(cur[k], ensure_ascii=False), "," if i < len(keys) - 1 else ""))
    lines.append("}")
    open(MANIFEST, "w").write("\n".join(lines) + "\n")
    print(f"sprites.json: {len(cur)} mục (+{n_new} mới)")


if __name__ == "__main__":
    main()
