"""
P2/cung/nam/tools/post.py — sau render Godot: tách lớp, lớp fg, kiểm tra §10, ảnh duyệt, GIF (cung_nam P2).

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/P2/cung/nam/tools/post.py

Vào: work/godot/hero_cung_nam_p2{,full,hair,bow,maska,maskb,maskonly}/... (sheet đã assemble) + godot/frames (4x).
Ra sprites/: hero_cung_nam_p2_<dir>, helm_cung_p2_<dir>, hair_cung_nam_<dir>, hero_cung_nam_p2_fg_<dir> (+@2x);
preview_p2_cung_nam.png, preview_overlay_p2.png, preview/*.gif.
Lớp fg: vùng khối vũ khí = điểm màu A ở bản maskonly; bị che = trong vùng đó mà maska == maskb.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
A = HERE.parents[3]
ROOT = A.parent
sys.path.insert(0, str(A / "tools"))
from process_sprite import palette_from_style_guide  # noqa: E402

PAL = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
DIRS = ("down", "side", "up")
G = HERE / "work/godot"
P = HERE / "work/py"
F4 = HERE / "godot/frames"
# biến thể mask render bằng Python (Godot lượt mask treo / lỗi) — frames_py cùng ô 4x 512
PY_ONLY = {"maska", "maskb", "maskonly"}
S = HERE / "sprites"
CODE = "hero_cung_nam_p2"
_s = importlib.util.spec_from_file_location("s", A / "rig/specs/hero_cung_nam.py")
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)
ROWS = [(k, v[0], v[1]) for k, v in _m.ANIM_LIST.items()]
GRASS = (0x7D, 0xB3, 0x5A, 255)


def load(p):
    return np.asarray(Image.open(p).convert("RGBA"))


def diff_layer(base, other):
    m = np.any(base != other, -1)
    o = np.zeros_like(other)
    o[m] = other[m]
    return o


def over(*layers):
    a = Image.fromarray(layers[0])
    for l in layers[1:]:
        a.alpha_composite(Image.fromarray(l))
    return np.asarray(a)


def offpal(im):
    op = im[..., 3] > 0
    return sum(1 for c in map(tuple, im[op][:, :3]) if c not in PAL)


def touches(sheet):
    n = 0
    for r, (_, nf, _) in enumerate(ROWS):
        for f in range(nf):
            c = sheet[r * 128:(r + 1) * 128, f * 128:(f + 1) * 128, 3] > 0
            if c[0].any() or c[-1].any() or c[:, 0].any() or c[:, -1].any():
                n += 1
    return n


def pool(m, k):
    h, w = m.shape
    return m.reshape(h // k, k, w // k, k).mean((1, 3))


def layers():
    S.mkdir(parents=True, exist_ok=True)
    for d in DIRS:
        for suf in ("", "@2x"):
            base = load(G / CODE / f"{CODE}_{d}{suf}.png")
            full = load(G / f"{CODE}full" / f"{CODE}full_{d}{suf}.png")
            hair = load(G / f"{CODE}hair" / f"{CODE}hair_{d}{suf}.png")
            hl, hr = diff_layer(base, full), diff_layer(base, hair)
            Image.fromarray(base).save(S / f"{CODE}_{d}{suf}.png")
            Image.fromarray(hl).save(S / f"helm_cung_p2_{d}{suf}.png")
            Image.fromarray(hr).save(S / f"hair_cung_nam_{d}{suf}.png")
            e1 = np.any(over(base, hl) != full, -1).sum()
            e2 = np.any(over(base, hr) != hair, -1).sum()
            print(f"{d}{suf:4s}: ghép lại lệch {e1}/{e2} px (khăn/tóc), màu ngoài §6 "
                  f"{offpal(base) + offpal(hl) + offpal(hr)}"
                  + (f", chạm mép {touches(base)}/{touches(full)}/{touches(hair)}" if suf == "" else ""))
        full = load(G / f"{CODE}full" / f"{CODE}full_{d}.png")
        hair = load(G / f"{CODE}hair" / f"{CODE}hair_{d}.png")
        bots, ious = set(), []
        for v in ("", "full", "hair"):
            g = load(G / f"{CODE}{v}" / f"{CODE}{v}_{d}.png")
            p = load(P / f"{CODE}{v}" / f"{CODE}{v}_{d}.png")
            for r, (_, nf, _) in enumerate(ROWS):
                for f in range(nf):
                    cg = g[r * 128:(r + 1) * 128, f * 128:(f + 1) * 128, 3] > 0
                    cp = p[r * 128:(r + 1) * 128, f * 128:(f + 1) * 128, 3] > 0
                    ious.append((cg & cp).sum() / max((cg | cp).sum(), 1))
                    if r == 0:
                        bots.add(int(np.nonzero(cg.any(1))[0].max()))
        h1 = np.nonzero(full[:128, :128, 3].any(1))[0]
        h2 = np.nonzero(hair[:128, :128, 3].any(1))[0]
        print(f"{d}: idle#0 cao {np.ptp(h1) + 1}px có khăn / {np.ptp(h2) + 1}px tóc gốc, đáy idle {sorted(bots)}, "
              f"IoU Godot/Python min {min(ious):.4f}")


def fg():
    for d in DIRS:
        sheets = {k: load(S / f"{CODE}_{d}{k}.png") for k in ("", "@2x")}
        outs = {k: np.zeros_like(v) for k, v in sheets.items()}
        n = 0
        for r, (an, nf, _) in enumerate(ROWS):
            for f in range(nf):
                p = lambda v: (F4 if (F4 / f"{CODE}{v}_{d}/{an}_{f}.png").exists() and v not in PY_ONLY
                               else F4.parent / "frames_py") / f"{CODE}{v}_{d}/{an}_{f}.png"
                if not p("maskonly").exists():
                    continue
                only = load(p("maskonly")).astype(int)
                rect = (np.abs(only[..., :3] - [0x4A, 0xA3, 0xFF]).sum(-1) < 60) & (only[..., 3] > 0)
                if not rect.any():
                    continue
                rect = ndimage.binary_dilation(rect, iterations=4)
                fa, fb = load(p("maska")).astype(int), load(p("maskb")).astype(int)
                vis4 = np.any(np.abs(fa - fb) > 8, -1)
                cov4 = rect & ~vis4 & (fa[..., 3] > 0)
                for suf, k in (("", 4), ("@2x", 2)):
                    c = 512 // k
                    cov = (pool(cov4.astype(float), k) >= 0.25) & (pool(vis4.astype(float), k) < 0.5)
                    sl = np.s_[r * c:(r + 1) * c, f * c:(f + 1) * c]
                    src = sheets[suf][sl]
                    m = cov & (src[..., 3] > 0)
                    outs[suf][sl][m] = src[m]
                    if suf == "":
                        n += int(m.sum())
        for suf, o in outs.items():
            Image.fromarray(o).save(S / f"{CODE}_fg_{d}{suf}.png")
        print(f"{d}: fg {n} px (1x), màu ngoài §6 {offpal(outs[''])}")


def cell(sheet, r, f):
    return sheet[r * 128:(r + 1) * 128, f * 128:(f + 1) * 128]


def tile(arr, k=2):
    im = Image.new("RGBA", (128, 128), GRASS)
    im.alpha_composite(Image.fromarray(arr))
    return im.resize((128 * k, 128 * k), Image.NEAREST)


def previews():
    idx = {an: r for r, (an, _, _) in enumerate(ROWS)}
    picks = [("idle", 0), ("walk", 2), ("attack", 4), ("cast", 3), ("die", 5), ("ride_walk", 2)]
    W = 256 * (len(picks) + 1)
    out = Image.new("RGB", (W, 256 * 4 + 60), (240, 232, 220))
    dr = ImageDraw.Draw(out)
    dr.text((4, 2), "old idle#0 | P2 cầm cung gốc (bow): " + " ".join(f"{a}#{f}" for a, f in picks), fill=(0, 0, 0))
    for i, d in enumerate(DIRS):
        old = load(ROOT / f"client/assets/sprites/hero_cung_nam_{d}.png")
        bow = load(G / f"{CODE}bow" / f"{CODE}bow_{d}.png")
        out.paste(tile(cell(old, 0, 0)), (0, 16 + 256 * i))
        for j, (a, f) in enumerate(picks):
            out.paste(tile(cell(bow, idx[a], f)), (256 * (j + 1), 16 + 256 * i))
        dr.text((4, 18 + 256 * i), d, fill=(0, 0, 0))
    y = 16 + 256 * 3
    dr.text((4, y), "lớp (down idle#0): giáp | giáp+khăn | giáp+tóc | khăn | tóc | fg (attack#4)", fill=(0, 0, 0))
    base = load(S / f"{CODE}_down.png")
    hl = load(S / "helm_cung_p2_down.png")
    hr = load(S / "hair_cung_nam_down.png")
    fgl = load(S / f"{CODE}_fg_down.png")
    for j, im in enumerate([cell(base, 0, 0), over(cell(base, 0, 0), cell(hl, 0, 0)), over(cell(base, 0, 0), cell(hr, 0, 0)),
                            cell(hl, 0, 0), cell(hr, 0, 0), cell(fgl, idx["attack"], 4)]):
        out.paste(tile(np.ascontiguousarray(im)), (256 * j, y + 14))
    out.save(HERE / "preview_cung_nam_p2.png")
    # chồng cũ/mới
    ov = Image.new("RGB", (384 * 4, 384 * 3 + 20), (240, 232, 220))
    d2 = ImageDraw.Draw(ov)
    d2.text((4, 2), "đỏ = viền sheet cũ; nền = giáp P2 + khăn (không vũ khí); vạch y=119, chấm pivot (64,119)", fill=(0, 0, 0))
    for i, d in enumerate(DIRS):
        old = load(ROOT / f"client/assets/sprites/hero_cung_nam_{d}.png")
        new = over(load(S / f"{CODE}_{d}.png"), load(S / f"helm_cung_p2_{d}.png"))
        for j, (a, f) in enumerate([("idle", 0), ("walk", 3), ("attack", 4), ("die", 5)]):
            r = idx[a]
            t = tile(cell(new, r, f), 3)
            oa = cell(old, r, f)[..., 3] > 0
            edge = oa & ~ndimage.binary_erosion(oa)
            px = t.load()
            for yy, xx in zip(*np.nonzero(edge)):
                for dy in range(3):
                    for dx in range(3):
                        px[xx * 3 + dx, yy * 3 + dy] = (230, 30, 30, 255)
            dt = ImageDraw.Draw(t)
            dt.line([(0, 119 * 3 + 1), (384, 119 * 3 + 1)], fill=(255, 255, 255, 255))
            dt.ellipse([64 * 3 - 4, 119 * 3 - 3, 64 * 3 + 4, 119 * 3 + 5], fill=(30, 60, 230, 255))
            ov.paste(t, (384 * j, 20 + 384 * i))
    ov.save(HERE / "preview_overlay_cung_nam_p2.png")
    # số đo cũ / mới (thân y >= 70)
    for d in DIRS:
        old = load(ROOT / f"client/assets/sprites/hero_cung_nam_{d}.png")
        # so thân với bản cầm cung GỐC (như sheet cũ) nếu có — cung P2 khác hình / điểm cầm sẽ làm sai số đo thân
        vb = "bowold" if (G / f"{CODE}bowold" / f"{CODE}bowold_{d}.png").exists() else "bow"
        new = load(G / f"{CODE}{vb}" / f"{CODE}{vb}_{d}.png")
        offs, ious = [], []
        for r, (an, nf, _) in enumerate(ROWS):
            for f in range(nf):
                a, b = cell(old, r, f)[70:, :, 3] > 0, cell(new, r, f)[70:, :, 3] > 0
                if not a.any() or not b.any():
                    continue
                ca, cb = np.array(np.nonzero(a)).mean(1), np.array(np.nonzero(b)).mean(1)
                offs.append(np.hypot(*(ca - cb)))
                ious.append((a & b).sum() / (a | b).sum())
        print(f"{d}: cũ/mới thân — lệch tâm TB {np.mean(offs):.2f} max {np.max(offs):.2f} px, "
              f"IoU TB {np.mean(ious):.3f} min {np.min(ious):.3f}")
    # GIF
    gd = HERE / "preview"
    gd.mkdir(exist_ok=True)
    for d in DIRS:
        bow = load(G / f"{CODE}bow" / f"{CODE}bow_{d}.png")
        for r, (an, nf, fps) in enumerate(ROWS):
            fr = [tile(cell(bow, r, f), 3).convert("RGB") for f in range(nf)]
            fr[0].save(gd / f"{CODE}_{d}_{an}.gif", save_all=True, append_images=fr[1:], duration=int(1000 / fps),
                       loop=0, disposal=2)
        base, hr = load(S / f"{CODE}_{d}.png"), load(S / f"hair_cung_nam_{d}.png")
        r = idx["walk"]
        fr = [tile(over(cell(base, r, f), cell(hr, r, f)), 3).convert("RGB") for f in range(ROWS[r][1])]
        fr[0].save(gd / f"{CODE}_nohelm_{d}_walk.gif", save_all=True, append_images=fr[1:], duration=100, loop=0)


if __name__ == "__main__":
    layers()
    fg()
    previews()
