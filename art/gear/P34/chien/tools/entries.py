"""P34/chien/tools/entries.py — sprites_entries.json (mục sprites.json cho luồng chính gộp) cho nu_p3, nam_p4, nu_p4."""
import json
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "sprites_entries.json"
HELM = {3: "mũ trụ sắt P3 viền đỏ, tua đỏ", 4: "mũ trụ thép bóng viền đồng P4, tua đỏ"}
e = {}
for g, t in (("nu", 3), ("nam", 4), ("nu", 4)):
    hn = f"helm_chien_p{t}" + ("_nu" if g == "nu" else "")
    for d in ("down", "side", "up"):
        base = {"cell": [128, 128], "pivot": [64, 120], "tier": t, "klass": "chien"}
        e[f"hero_chien_{g}_p{t}_{d}"] = {**base, "layer": "armor", "gender": g,
            "note": f"đầu chỉ có mặt (+ tóc gốc cấy dưới vùng mũ): luôn chồng {hn} HOẶC hair_chien_{g} (không mũ)"}
        e[f"{hn}_{d}"] = {**base, "layer": "helm", **({"gender": "nu"} if g == "nu" else {}),
            "draw": f"over armor ({HELM[t]}" + (", gồm tóc đuôi ngựa lộ)" if g == "nu" else ")")}
        e[f"hero_chien_{g}_p{t}_fg_{d}"] = {**base, "layer": "fg", "gender": g, "draw": "sau vũ khí (bộ phận đè lên vũ khí)"}
OUT.write_text(json.dumps(e, ensure_ascii=False, indent=1) + "\n")
print(len(e), "mục ->", OUT)
