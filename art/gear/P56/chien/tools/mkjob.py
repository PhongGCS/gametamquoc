"""P56/chien/tools/mkjob.py <job> <src_job> <hero> <tier> — tạo job P5/P6 từ job P34/chien đã duyệt (nam_p4 / nu_p4):
copy tools + specs, thay đường dẫn + phẩm (giữ đao P4 cho bản xem trước), copy ảnh nguồn đã chọn vào <job>/source/raw/*_v1.png."""
import re, shutil, sys
from pathlib import Path
G = Path(__file__).resolve().parents[3]           # art/gear
job, sj, hero, tier = sys.argv[1:5]
dst, src = G / "P56/chien" / job, G / "P34/chien" / sj
for sub in ("tools", "specs"):
    if (dst / sub).exists():
        shutil.rmtree(dst / sub)
    shutil.copytree(src / sub, dst / sub, ignore=shutil.ignore_patterns("__pycache__"))
for sub in ("source/raw", "work/rgba", "sprites", "preview", "godot"):
    (dst / sub).mkdir(parents=True, exist_ok=True)
for f in ("project.godot", "render.gd"):
    shutil.copy(G.parent / "rig/godot" / f, dst / "godot" / f)
if (src / "hand_anchor_chien_nu.json").exists():
    shutil.copy(src / "hand_anchor_chien_nu.json", dst / "hand_anchor_chien_nu.json")
for f in list((dst / "tools").glob("*.py")) + list((dst / "specs").glob("*.py")):
    t = f.read_text()
    t = t.replace(f"gear/P34/chien/{sj}", f"gear/P56/chien/{job}").replace("weapon_dao_p4", "WEAPON_KEEP")
    t = t.replace("dao_p4", "WEAPONK2")
    t = t.replace('"p4"', f'"{tier}"').replace("_p4", f"_{tier}").replace("p4dao", f"{tier}dao")
    t = t.replace("WEAPON_KEEP", "weapon_dao_p4").replace("WEAPONK2", "dao_p4")
    t = t.replace('tier == "' + tier + '" and d == "side" and p["name"] == "torso"', 'False and d == "side" and p["name"] == "torso"')   # mẫu tô thân P4 không dùng
    nf = f.with_name(f.name.replace("p4", tier))
    nf.write_text(t)
    if nf != f:
        f.unlink()
print(job, sorted(p.name for p in (dst / "specs").glob("*.py")), sorted(p.name for p in (dst / "tools").glob("*.py")))
