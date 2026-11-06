"""entries.py <code> elite|hr|hr_elite : thêm 3 mục (down/up/side) vào sprites_entries.json của nhánh."""
import json, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1] / "sprites_entries.json"
code, kind = sys.argv[1], sys.argv[2]
E = json.loads(P.read_text()) if P.exists() else {}
rows = {"idle": [0, 4], "walk": [1, 6], "atk": [2, 6], "hurt": [3, 2], "dead": [4, 6], "skill": [5, 8]}
for d in ("down", "up", "side"):
    if kind == "elite":
        e = {"cell": [128, 128], "pivot": [64, 120], "rows": rows}
    elif kind == "hr_elite":
        e = {"cell": [160, 128], "pivot": [80, 120], "rows": rows}
    elif kind == "hr":
        e = {"cell": [160, 128], "pivot": [80, 120]}
    E[f"{code}_{d}"] = e
P.write_text(json.dumps(E, indent=1, ensure_ascii=False))
print(list(E))
