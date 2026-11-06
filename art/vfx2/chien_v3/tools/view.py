"""view.py fx_name f1,f2,.. out.png [zoom] — xếp dọc các frame trên cỏ (từ preview strip)."""
import json, sys
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parents[1]
n, fs, out = sys.argv[1], [int(x) for x in sys.argv[2].split(",")], sys.argv[3]
z = float(sys.argv[4]) if len(sys.argv) > 4 else 1
e = json.loads((H / "sprites_entries.json").read_text())[n]
strip = Image.open(H / "preview" / f"{n}_strip.png")
pw = strip.width // e["frames"]
ims = [strip.crop((f * pw, 0, f * pw + pw, strip.height)) for f in fs]
o = Image.new("RGB", (pw, strip.height * len(ims)))
for k, im in enumerate(ims): o.paste(im, (0, k * strip.height))
if z != 1: o = o.resize((int(o.width * z), int(o.height * z)), Image.NEAREST)
o.save(out)
