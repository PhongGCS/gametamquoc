"""Icon vật phẩm nhiệm vụ Sử Ký còn thiếu → Muse, lưới 4×4 / ảnh (nền magenta), cắt thành icon 64px.

  uv run --python 3.12 --with pillow --with numpy --with scipy python art/su_ky/muse_icons/gen.py [--batches 0,1] [--cut]

Ra: art/su_ky/muse_icons/raw/b<NN>.png (+ b<NN>.json: thứ tự mã), out/icon_<mã>.png (64×64, nền trong suốt).
"""
import argparse, glob, json, os, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

H = Path(__file__).resolve().parent
R = H.parents[2]
sys.path.insert(0, str(R / 'art/gear_v2'))
import muse  # noqa: E402
import numpy as np  # noqa: E402

SP = R / 'client/assets/sprites'
N = 4  # lưới N×N


def missing():
    items = {}
    for f in sorted(glob.glob(str(R / 'server/content/su_ky/reg/*/items.tsv'))):
        for l in open(f, encoding='utf-8'):
            c = l.rstrip('\n').split('\t')
            if c[0] == 'id' or len(c) < 3:
                continue
            if not (SP / f'icon_{c[0]}.png').exists():
                items.setdefault(c[0], (c[1], c[2]))
    return sorted(items.items())


def prompt(chunk):
    lines = '\n'.join(f'{i + 1}. {name} — {desc}' for i, (_, (name, desc)) in enumerate(chunk))
    return (f'A {N}x{N} grid sprite sheet of {len(chunk)} separate inventory item icons for a Three Kingdoms era '
            'ancient China RPG. Each icon is ONE single object, centered in its own equal square cell, filling about 80% '
            'of the cell, slight 3/4 top-down view. Painted game icon style: rich colors, soft shading, thin dark outline, '
            'light from top-left, like a polished mobile RPG item icon. Read the Vietnamese item names and descriptions '
            'below and draw exactly that object (no people, no text, no letters, no numbers, no frames, no borders, '
            'no grid lines). Order: left to right, top to bottom.\n' + lines +
            '\nAny unused cells are empty. Flat solid magenta #FF00FF background everywhere, no shadows on the background.')


def gen(b, chunk):
    out = H / f'raw/b{b:02d}.png'
    json.dump([k for k, _ in chunk], open(H / f'raw/b{b:02d}.json', 'w'))
    if not out.exists():
        muse.gen(str(out), prompt(chunk), size='1024x1024')
    return out


def magmask(a):
    """Nền magenta (kể cả viền hồng nhạt pha nền)."""
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (r > 150) & (b > 150) & (g < 0.6 * np.minimum(r, b))


def despill(rgba):
    """Khử viền hồng: điểm hồng/tím sát nền → hạ đỏ/xanh dương về mức xanh lá; điểm hồng đậm ở rìa → trong suốt."""
    from scipy import ndimage
    a = rgba[..., :3].astype(float)
    al = rgba[..., 3] > 0
    edge = al & ~ndimage.binary_erosion(al, iterations=3)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    pink = edge & (r > g + 40) & (b > g + 40)
    m = np.minimum(r, b) - g  # lượng magenta
    k = np.clip(m, 0, None)
    a[..., 0] = np.where(pink, r - k * 0.85, r)
    a[..., 2] = np.where(pink, b - k * 0.85, b)
    out = rgba.copy()
    out[..., :3] = np.clip(a, 0, 255).astype(np.uint8)
    strong = edge & (r > 200) & (b > 200) & (g < 120)
    out[..., 3] = np.where(strong, 0, out[..., 3])
    return out


def fit(rgba, side=64, pad=4):
    from PIL import Image
    t = Image.fromarray(rgba, 'RGBA')
    s = max(t.size)
    sq = Image.new('RGBA', (s, s))
    sq.paste(t, ((s - t.width) // 2, (s - t.height) // 2))
    o = Image.new('RGBA', (side, side))
    o.paste(sq.resize((side - 2 * pad,) * 2, Image.LANCZOS), (pad, pad))
    return o


def cut(b):
    """Tách vật theo thành phần liên thông (không cắt mù theo ô), gán về ô có tâm gần nhất."""
    from PIL import Image
    from scipy import ndimage
    ids = json.load(open(H / f'raw/b{b:02d}.json'))
    a = np.asarray(Image.open(H / f'raw/b{b:02d}.png').convert('RGB'))
    Hh, W = a.shape[:2]
    fg = ~magmask(a.astype(int))
    fg = ndimage.binary_opening(fg, iterations=1)
    lab, n = ndimage.label(ndimage.binary_closing(fg, iterations=2))
    cw, ch = W / N, Hh / N
    groups = {}
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        area = int((lab[sl] == i).sum())
        if area < 150:
            continue
        cy, cx = ndimage.center_of_mass(lab == i)
        cell = min(int(cy // ch), N - 1) * N + min(int(cx // cw), N - 1)
        groups.setdefault(cell, []).append(i)
    os.makedirs(H / 'out', exist_ok=True)
    occ = sorted(groups)
    if len(occ) == len(ids) and occ != list(range(len(ids))):
        print('lệch ô', b, occ)  # Muse bỏ trống ô giữa chừng → gán theo thứ tự đọc
        groups = {i: groups[c] for i, c in enumerate(occ)}
    for c, k in enumerate(ids):
        if c not in groups:
            print('trống', b, k)
            continue
        m = np.isin(lab, groups[c]) & fg
        ys, xs = np.nonzero(m)
        y1, y2, x1, x2 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        rgba = np.dstack([a, m * 255]).astype(np.uint8)[y1:y2, x1:x2]
        fit(despill(rgba)).save(H / f'out/icon_{k}.png')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--batches', default='')
    ap.add_argument('--cut', action='store_true')
    a = ap.parse_args()
    ms = missing()
    chunks = [ms[i:i + N * N] for i in range(0, len(ms), N * N)]
    sel = [int(x) for x in a.batches.split(',')] if a.batches else list(range(len(chunks)))
    os.makedirs(H / 'raw', exist_ok=True)
    print(len(ms), 'thiếu,', len(chunks), 'lưới; chạy', sel)
    if not a.cut:
        with ThreadPoolExecutor(int(os.environ.get("PAR", "6"))) as ex:
            list(ex.map(lambda b: gen(b, chunks[b]), sel))
    for b in sel:
        cut(b)
