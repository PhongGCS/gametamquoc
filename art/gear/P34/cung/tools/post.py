"""
P34/cung/tools/post.py — sau render: tách lớp mũ, lớp fg, kiểm tra §10, ảnh duyệt, GIF (giáp P3 / P4, cung_nam / cung_nu).

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/P34/cung/tools/post.py <hero> <phẩm>

Vào: work/godot/hero_<hero>_<p>{,full,bow,maska,maskb,maskonly}/... (sheet đã assemble) + godot/frames(_py) (4x).
Ra sprites/: hero_<hero>_<p>_<dir>, helm_cung_<p>[_nu]_<dir>, hero_<hero>_<p>_fg_<dir> (+@2x);
preview_<hero>_<p>.png, preview_overlay_<hero>_<p>.png, preview/*.gif.
Lớp tóc: xuất RIÊNG theo giáp hair_<hero>_<p>_<dir> (lớp tóc chung hair_<hero> là hiệu ảnh so với sheet P1 -> thủng lỗ trên P3/P4).
Lớp fg: vùng khối vũ khí = điểm màu A ở bản maskonly; bị che = trong vùng đó mà maska == maskb.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
A = HERE.parents[2]
ROOT = A.parent
sys.path.insert(0, str(A / "tools"))
from process_sprite import palette_from_style_guide  # noqa: E402

PAL = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
DIRS = ("down", "side", "up")
G = HERE / "work/godot"
P = HERE / "work/py"
F4 = HERE / "godot/frames"
S = HERE / "sprites"
HERO, TIER = sys.argv[1], sys.argv[2]
CODE = f"hero_{HERO}_{TIER}"
HELM = f"helm_cung_{TIER}" + ("_nu" if HERO.endswith("_nu") else "")
HAIR_SHARED = ROOT / "client/assets/sprites" / f"hair_{HERO}"
HAIR = HERE.parents[1] / {"cung_nam": "B/cung", "cung_nu": "D/cung_nu"}[HERO] / "sprites" / f"hair_{HERO}"  # tóc CHUNG (sheet đã sửa đường cắt bằng fixcut.py)
F4P = HERE / "godot/frames_py"
_s = importlib.util.spec_from_file_location("s", A / f"rig/specs/hero_{HERO}.py")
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


def frags(sheet):
    """số frame có mảnh rời (thành phần liên thông nhỏ ≤ 40 px tách khỏi khối chính)."""
    from scipy import ndimage as nd
    bad = []
    for r, (an, nf, _) in enumerate(ROWS):
        for f in range(nf):
            c = sheet[r * 128:(r + 1) * 128, f * 128:(f + 1) * 128, 3] > 0
            lab, n = nd.label(c, structure=np.ones((3, 3)))
            if n > 1:
                sz = nd.sum(c, lab, range(1, n + 1))
                if (sz <= 40).any():
                    bad.append(f"{an}#{f}:{int(sz.min())}")
    return bad


def layers():
    S.mkdir(parents=True, exist_ok=True)
    for d in DIRS:
        for suf in ("", "@2x"):
            base = load(G / CODE / f"{CODE}_{d}{suf}.png")
            full = load(G / f"{CODE}full" / f"{CODE}full_{d}{suf}.png")
            hairv = load(G / f"{CODE}hair" / f"{CODE}hair_{d}{suf}.png")
            hl, hr = diff_layer(base, full), diff_layer(base, hairv)
            Image.fromarray(base).save(S / f"{CODE}_{d}{suf}.png")
            Image.fromarray(hl).save(S / f"{HELM}_{d}{suf}.png")
            pass  # không xuất tóc riêng (dùng tóc chung)
            e1 = np.any(over(base, hl) != full, -1).sum()
            e2 = np.any(over(base, hr) != hairv, -1).sum()
            print(f"{d}{suf:4s}: ghép lại lệch {e1}/{e2} px (mũ/tóc), màu ngoài §6 {offpal(base) + offpal(hl) + offpal(hr)}"
                  + (f", chạm mép {touches(base)}/{touches(full)}/{touches(hairv)}, mảnh rời full {frags(full)} "
                     f"hair {frags(hairv)}" if suf == "" else ""))
        full = load(G / f"{CODE}full" / f"{CODE}full_{d}.png")
        hair = load(G / f"{CODE}hair" / f"{CODE}hair_{d}.png")
        shared = over(load(G / CODE / f"{CODE}_{d}.png"), load(Path(f"{HAIR_SHARED}_{d}.png")))
        print(f"   {d}: (tham khảo) ghép với lớp tóc CHUNG lệch bản hair {np.any(shared != hair, -1).sum()} px, mảnh rời "
              f"{len(frags(shared))} frame")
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
        src = (G / f"{CODE}full" / "SOURCE").read_text().strip() if (G / f"{CODE}full" / "SOURCE").exists() else "?"
        print(f"{d}: idle#0 cao {np.ptp(h1) + 1}px có mũ / {np.ptp(h2) + 1}px giáp+tóc chung, đáy idle {sorted(bots)}, "
              f"IoU Godot/Python min {min(ious):.4f} (nguồn sheet: {src})")


def clean_frags():
    """Vụn đầu của sheet giáp thò ra ngoài lớp tóc chung (ghép giáp + tóc thành mảnh rời ≤ 40 px ở 1x / 160 px ở @2x):
    xoá ở sheet giáp CHỈ những điểm lớp mũ phủ lên -> ghép giáp + mũ giữ nguyên từng điểm ảnh."""
    for d in DIRS:
        tot = 0
        for suf, c, lim in (("", 128, 40), ("@2x", 256, 160)):
            base = load(S / f"{CODE}_{d}{suf}.png").copy()
            hl = load(S / f"{HELM}_{d}{suf}.png")
            hr = load(Path(f"{HAIR}_{d}{suf}.png")) if Path(f"{HAIR}_{d}{suf}.png").exists() else None
            if hr is None:      # client chỉ có 1x: dựng tóc @2x bằng phóng NEAREST để tìm vụn
                hr = np.asarray(Image.fromarray(load(Path(f"{HAIR}_{d}.png"))).resize((base.shape[1], base.shape[0]), Image.NEAREST))
            comp = over(base, hr)
            for r, (_, nf, _) in enumerate(ROWS):
                for f in range(nf):
                    sl = np.s_[r * c:(r + 1) * c, f * c:(f + 1) * c]
                    a = comp[sl][..., 3] > 0
                    lab, n = ndimage.label(a, structure=np.ones((3, 3)))
                    if n < 2:
                        continue
                    sz = ndimage.sum(a, lab, range(1, n + 1))
                    small = np.isin(lab, 1 + np.nonzero(sz <= lim)[0])
                    kill = small & (base[sl][..., 3] > 0) & (hl[sl][..., 3] > 0)
                    base[sl][kill, 3] = 0
                    tot += int(kill.sum()) if suf == "" else 0
            Image.fromarray(base).save(S / f"{CODE}_{d}{suf}.png")
        print(f"{d}: xoá vụn đầu {tot} px (1x) ở sheet giáp (đều nằm dưới mũ)")


def fg():
    for d in DIRS:
        # fg lấy từ sheet render gốc (TRƯỚC fixcut): tóc cấy không được lọt vào fg (fg vẽ sau sheet, đè lên mũ).
        # Bỏ cả vụn mũ fixremnant đã chuyển khỏi sheet (gốc có, sheet giao không có).
        sheets = {}
        for k in ("", "@2x"):
            cur = load(S / f"{CODE}_{d}{k}.png")
            orig = HERE / "work/orig_sheets" / f"{CODE}_{d}{k}.png"
            src = load(orig).copy() if orig.exists() else cur.copy()
            src[(cur[..., 3] == 0) & (src[..., 3] > 0)] = 0
            sheets[k] = src
        outs = {k: np.zeros_like(v) for k, v in sheets.items()}
        n = 0
        for r, (an, nf, _) in enumerate(ROWS):
            for f in range(nf):
                p = lambda v: (F4 if (G / f"{CODE}{v}" / "SOURCE").read_text().strip() == "godot" else F4P) / f"{CODE}{v}_{d}/{an}_{f}.png"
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
    dr.text((4, 2), f"old idle#0 | {TIER.upper()} cầm cung {TIER} (bow): " + " ".join(f"{a}#{f}" for a, f in picks), fill=(0, 0, 0))
    for i, d in enumerate(DIRS):
        old = load(ROOT / f"client/assets/sprites/hero_{HERO}_{d}.png")
        bow = load(G / f"{CODE}bow" / f"{CODE}bow_{d}.png")
        out.paste(tile(cell(old, 0, 0)), (0, 16 + 256 * i))
        for j, (a, f) in enumerate(picks):
            out.paste(tile(cell(bow, idx[a], f)), (256 * (j + 1), 16 + 256 * i))
        dr.text((4, 18 + 256 * i), d, fill=(0, 0, 0))
    y = 16 + 256 * 3
    dr.text((4, y), "lớp (down idle#0): giáp | giáp+mũ | giáp+tóc chung | mũ | tóc chung | fg (attack#4)", fill=(0, 0, 0))
    base = load(S / f"{CODE}_down.png")
    hl = load(S / f"{HELM}_down.png")
    hr = load(Path(f"{HAIR}_down.png"))
    fgl = load(S / f"{CODE}_fg_down.png")
    for j, im in enumerate([cell(base, 0, 0), over(cell(base, 0, 0), cell(hl, 0, 0)), over(cell(base, 0, 0), cell(hr, 0, 0)),
                            cell(hl, 0, 0), cell(hr, 0, 0), cell(fgl, idx["attack"], 4)]):
        out.paste(tile(np.ascontiguousarray(im)), (256 * j, y + 14))
    out.save(HERE / f"preview_{HERO}_{TIER}.png")
    # chồng cũ/mới
    ov = Image.new("RGB", (384 * 4, 384 * 3 + 20), (240, 232, 220))
    d2 = ImageDraw.Draw(ov)
    d2.text((4, 2), f"đỏ = viền sheet cũ; nền = giáp {TIER.upper()} + mũ (không vũ khí); vạch y=119, chấm pivot (64,119)", fill=(0, 0, 0))
    for i, d in enumerate(DIRS):
        old = load(ROOT / f"client/assets/sprites/hero_{HERO}_{d}.png")
        new = over(load(S / f"{CODE}_{d}.png"), load(S / f"{HELM}_{d}.png"))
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
    ov.save(HERE / f"preview_overlay_{HERO}_{TIER}.png")
    # số đo cũ / mới (thân y >= 70)
    for d in DIRS:
        old = load(ROOT / f"client/assets/sprites/hero_{HERO}_{d}.png")
        new = load(G / f"{CODE}bow" / f"{CODE}bow_{d}.png")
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
        base, hr = load(S / f"{CODE}_{d}.png"), load(Path(f"{HAIR}_{d}.png"))
        r = idx["walk"]
        fr = [tile(over(cell(base, r, f), cell(hr, r, f)), 3).convert("RGB") for f in range(ROWS[r][1])]
        fr[0].save(gd / f"{CODE}_nohelm_{d}_walk.gif", save_all=True, append_images=fr[1:], duration=100, loop=0)


if __name__ == "__main__":
    if "--nolayers" not in sys.argv:    # sau fixcut.py: KHÔNG chạy lại layers() (ghi đè sheet đã sửa)
        layers()
    fg()
    previews()
