"""overlay <spec.py>: vẽ đa giác bộ phận + xương lên ảnh gốc 3 hướng, ghép cạnh ảnh rest -> work/ov_<code>.png"""
import importlib.util, sys
from pathlib import Path
from PIL import Image, ImageDraw
sp = importlib.util.spec_from_file_location("s", sys.argv[1]); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
Q = Path(__file__).resolve().parents[1]
cols = [(255,0,0),(0,160,0),(0,0,255),(200,0,200),(0,170,170),(200,120,0),(90,90,90),(255,80,160)]
tiles = []
for d, D in m.DIRS.items():
    im = Image.new("RGBA", Image.open(D["src"]).size, (255,255,255,255)); im.alpha_composite(Image.open(D["src"]).convert("RGBA"))
    dr = ImageDraw.Draw(im)
    for i, p in enumerate(D["parts"]):
        c = cols[i % len(cols)]
        if p.get("poly"):
            dr.line([tuple(q) for q in p["poly"]] + [tuple(p["poly"][0])], fill=c, width=4)
            dr.text(tuple(p["poly"][0]), p["name"], fill=c)
        for f in p.get("fills", []):
            dr.line([tuple(q) for q in f["poly"]] + [tuple(f["poly"][0])], fill=c + (255,), width=1)
    for b, (par, (x, y)) in D["bones"].items():
        dr.ellipse((x-9, y-9, x+9, y+9), fill=(255,200,0), outline=(0,0,0)); dr.text((x+10, y-5), b, fill=(0,0,0))
    tiles.append(im.convert("RGB").resize((im.width//2, im.height//2)))
    rp = Q / "godot" / f"rest_{m.CODE}_{d}.png"
    if rp.exists(): tiles.append(Image.open(rp).convert("RGB").resize((int(512*im.height/2/512),)*2))
H = max(t.height for t in tiles); c = Image.new("RGB", (sum(t.width for t in tiles), H), "white"); x = 0
for t in tiles: c.paste(t, (x, 0)); x += t.width
c.save(Q / "work" / f"ov_{m.CODE}.png"); print("ov", c.size)
