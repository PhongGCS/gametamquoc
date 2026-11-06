"""gear/P56/icon/tools/deliver.py — chép 1x out/icon_*_p{5,6}.png vào client/assets/sprites + ghi sprites_entries.json (luồng chính gộp)."""
import json
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SP = HERE.parents[3] / "client/assets/sprites"
ent = {}
for f in sorted((HERE / "out").glob("icon_*_p[56].png")):
    shutil.copy2(f, SP / f.name)
    m = re.match(r"icon_(\w+?)(?:_(chien|muu|cung))?_p(\d)$", f.stem)
    slot, k, n = m.groups()
    e = {"cell": [64, 64], "layer": "icon", "slot": slot}
    e["klass"] = k          # dây chuyền / ngọc bội: null như mục p1–p4 trong sprites.json
    e["tier"] = int(n)
    ent[f.stem] = e
(HERE / "sprites_entries.json").write_text(json.dumps(ent, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(ent), "icon chép vào client + sprites_entries.json")
