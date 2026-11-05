"""P34/chien/tools/mkjob.py — tạo job từ bộ công cụ mẫu (D/chien_nu cho nữ, B/chien cho nam): thay đường dẫn, phẩm,
cỡ mũ (side 92% / up 85%), bật dải thép (P3: dải M0; P4: dải thép sáng hơn), viền đỏ như M0 (sat ×1.35, val ×1.18)."""
import re, shutil, sys
from pathlib import Path
G = Path(__file__).resolve().parents[3]           # art/gear
job, tmpl, hero, tier = sys.argv[1:5]             # nu_p3 D/chien_nu chien_nu p3
dst = G / "P34/chien" / job
src = G / tmpl
for sub in ("tools", "specs"):
    if (dst / sub).exists():
        shutil.rmtree(dst / sub)
    shutil.copytree(src / sub, dst / sub, ignore=shutil.ignore_patterns("__pycache__"))
for sub in ("source/raw", "work/rgba", "sprites", "preview", "godot"):
    (dst / sub).mkdir(parents=True, exist_ok=True)
for f in ("project.godot", "render.gd"):
    shutil.copy(G.parent / "rig/godot" / f, dst / "godot" / f)
old_path = "gear/" + tmpl
new_path = f"gear/P34/chien/{job}"
for f in list((dst / "tools").glob("*.py")) + list((dst / "specs").glob("*.py")):
    t = f.read_text()
    t = t.replace(old_path, new_path).replace("p1", tier).replace("P1", tier.upper())
    t = re.sub(r"parents\[(\d)\]", lambda m: f"parents[{int(m.group(1)) + 1}]", t)   # job sâu hơn mẫu 1 cấp
    if f.name == "split.py":
        t = re.sub(r'HELM_SCALE = \{[^}]*\}.*', 'HELM_SCALE = {"down": 1.0, "side": 0.92, "up": 0.85}   # mũ cứng P3/P4 (AD)', t)
        t = t.replace('tone(src, "chien", steel=False)', 'tone(src, "chien", steel=True)')
        if hero == "chien_nam":
            t = re.sub(r'HELM_EXTRA = \{"side": \[[^\]]*\]\}', 'HELM_EXTRA = {}', t)
        # neo thu mũ = đáy phần mũ trên đường cổ (không lấy đuôi ngựa / đuôi khăn dưới cổ)
        t = t.replace("            hy, hx = np.nonzero(helm)\n",
                      "            hy, hx = np.nonzero(helm & (yy < HELM_CUT[d]) & head)\n")
    if f.name == "tone.py":
        t = re.sub(r'CLASS_TRIM = \{.*', 'CLASS_TRIM = {"chien": {"hue": (345, 12), "sat_k": 1.35, "val_k": 1.18}}   # như M0 P3', t)
        if tier == "p4":
            t = re.sub(r'STEEL_RAMP = \[.*?\]\n', 'STEEL_RAMP = [(0.00, "#5E6670"), (0.25, "#949BA5"), (0.50, "#BDC3CA"), (0.80, "#DCE3EA"), '
                       '(1.00, "#E8EDF1")]   # P4 Tinh Cương: thép bóng sáng hơn P3\n', t, flags=re.S)
    (f.with_name(f.name.replace("p1", tier))).write_text(t)
    if "p1" in f.name:
        f.unlink()
print(job, sorted(p.name for p in (dst / "specs").glob("*.py")))
