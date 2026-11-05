"""art/icons/check_icons.py — kiểm tra: kích thước, màu ngoài bảng §6, viền hồng, đốm rời, đủ danh sách id."""
import re, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
H = Path(__file__).parent
sys.path.insert(0, str(H))
from make_icons import ITEMS, SKILLS, PAL  # noqa
ROOT = H.parents[1]
pal = {tuple(int(x) for x in c) for c in PAL}
src = (ROOT / "server/src/data.rs").read_text()
game_items = re.findall(r'self\.item\("([a-z0-9_]+)"', src)
game_skills = re.findall(r'self\.skill\("([a-z0-9_]+)"', src)
print("game items", len(game_items), "missing:", [i for i in game_items if not (H / f"out/items/icon_{i}.png").exists()],
      "extra:", [i for i in ITEMS if i not in game_items])
print("game skills", len(game_skills), "missing:", [s for s in game_skills if not (H / f"out/skills/skill_{s}.png").exists()])
tot = dict(size_bad=0, off_pal=0, magenta=0)
for kind, ids, size in (("items", game_items, 64), ("skills", game_skills, 96)):
    for i in ids:
        f = H / f"out/{kind}/{'icon' if kind == 'items' else 'skill'}_{i}.png"
        a = np.asarray(Image.open(f).convert("RGBA")).astype(int)
        if a.shape[:2] != (size, size): tot["size_bad"] += 1; print("SIZE", f.name, a.shape)
        m = a[..., 3] > 0
        px = a[m][:, :3]
        off = sum(1 for p in map(tuple, px) if p not in pal)
        tot["off_pal"] += off
        # viền hồng: điểm nửa trong suốt hoặc sát mép có màu gần #FF00FF (R,B>200, G<90)
        mg = ((a[..., 0] > 200) & (a[..., 2] > 200) & (a[..., 1] < 90) & m).sum()
        tot["magenta"] += mg
        lab, n = ndimage.label(a[..., 3] > 40)
        sizes = sorted(ndimage.sum(np.ones_like(lab), lab, range(1, n + 1)), reverse=True)
        small = [int(s) for s in sizes[1:] if s < 12]
        if off or mg or small:
            print(f.name, "off", off, "mag", mg, "specks<12px", small)
print(tot)
