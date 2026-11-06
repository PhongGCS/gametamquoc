"""Vẽ đa giác bộ phận, vùng tô bù và điểm xoay của spec lên ảnh lưới để kiểm tra đường cắt.
  python boss/tools/overlay.py <spec.py> <dir> <out.png>"""
import importlib.util, sys
from pathlib import Path
from PIL import Image, ImageDraw
sp = importlib.util.spec_from_file_location("spec", sys.argv[1]); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
D = m.DIRS[sys.argv[2]]
src = Path(D["src"]); grid = src.parents[1] / ("grid_" + src.name)
im = Image.open(grid).convert("RGBA"); ov = Image.new("RGBA", im.size); d = ImageDraw.Draw(ov)
cols = [(255,0,0),(0,160,0),(0,0,255),(255,128,0),(160,0,160),(0,160,160),(120,120,0),(255,0,128)]
for i, p in enumerate(D["parts"]):
    c = cols[i % len(cols)]
    if p.get("poly"):
        d.polygon([tuple(q) for q in p["poly"]], outline=c + (255,), fill=c + (40,))
        d.text(tuple(p["poly"][0]), p["name"], fill=c + (255,))
    for f in p.get("fills", []):
        d.polygon([tuple(q) for q in f["poly"]], outline=c + (255,), fill=(255, 255, 0, 60))
for b, (par, (x, y)) in D["bones"].items():
    d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(255, 0, 0, 255)); d.text((x + 9, y - 6), b, fill=(200, 0, 0, 255))
im.alpha_composite(ov); im.convert("RGB").save(sys.argv[3])
