import sys
from PIL import Image, ImageSequence
im = Image.open(sys.argv[1]); fr = [f.convert("RGB") for f in ImageSequence.Iterator(im)]
n = int(sys.argv[3]) if len(sys.argv) > 3 else len(fr)
fr = fr[:n]; w, h = fr[0].size; cols = min(n, 6); rows = (n + cols - 1) // cols
out = Image.new("RGB", (cols * w, rows * h))
for i, f in enumerate(fr): out.paste(f, ((i % cols) * w, (i // cols) * h))
s = min(1.0, 1800 / out.width); out = out.resize((int(out.width * s), int(out.height * s)))
out.save(sys.argv[2])
