"""Ghép vài frame (1x) trên nền tối + cỏ để tự xem: view.py fx_name f1,f2,.. out.png"""
import json, sys
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parents[1]
n, fs, out = sys.argv[1], [int(x) for x in sys.argv[2].split(",")], sys.argv[3]
e = json.loads((H / "sprites_entries.json").read_text())[n]
cw, ch = e["cell"]
sh = Image.open(H / "sprites" / f"{n}.png")
strip = Image.open(H / "preview" / f"{n}_strip.png")
pw = strip.width // e["frames"]
cols = []
for f in fs:
    c = sh.crop((f * cw, 0, f * cw + cw, ch))
    dark = Image.new("RGBA", (cw, ch), (20, 16, 24, 255)); dark.alpha_composite(c)
    g = strip.crop((f * pw, 0, f * pw + pw, strip.height))
    col = Image.new("RGB", (max(cw, pw), ch + strip.height), (0, 0, 0))
    col.paste(dark.convert("RGB"), (0, 0)); col.paste(g, (0, ch))
    cols.append(col)
W = sum(c.width for c in cols); out_im = Image.new("RGB", (W, cols[0].height))
x = 0
for c in cols: out_im.paste(c, (x, 0)); x += c.width
out_im.save(out)
