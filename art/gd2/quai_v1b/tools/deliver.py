"""deliver <code> [elite|hr|hr_elite]: chép 1x 3 hướng vào client/assets/sprites + ghi mục sprites_entries.json"""
import json, shutil, sys
from pathlib import Path
Q = Path(__file__).resolve().parents[1]; SPR = Q.parents[2] / "client/assets/sprites"
code = sys.argv[1]; kind = sys.argv[2] if len(sys.argv) > 2 else "normal"
ROWS = {"idle": [0, 4], "walk": [1, 6], "atk": [2, 6], "hurt": [3, 2], "dead": [4, 6], "skill": [5, 8]}
e = {"cell": [160, 128], "pivot": [80, 120]} if kind.startswith("hr") else {"cell": [128, 128], "pivot": [64, 120]}
if kind in ("elite", "hr_elite"):
    e["rows"] = ROWS
p = Q / "sprites_entries.json"
db = json.loads(p.read_text()) if p.exists() else {}
for d in ("down", "up", "side"):
    shutil.copy2(Q / f"sprites/{code}_{d}.png", SPR / f"{code}_{d}.png")
    db[f"{code}_{d}"] = e
p.write_text(json.dumps(db, indent=1, ensure_ascii=False))
print("chép", code, kind, "->", SPR)
