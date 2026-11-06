"""P56/cung/tools/check.py — kiểm §10 file giao (sprites/) sau fixcut: màu §6 1x/@2x, chạm mép, mảnh rời (từng lớp + ghép
giáp+mũ, giáp+tóc chung), đáy idle, IoU Godot/Python (render work/), đủ file."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parents[1]
A = HERE.parents[2]
sys.path.insert(0, str(A / "tools"))
from process_sprite import palette_from_style_guide  # noqa: E402
PAL = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
S, G, P = HERE / "sprites", HERE / "work/godot", HERE / "work/py"
HB = {"cung_nam": A / "gear/B/cung/sprites", "cung_nu": A / "gear/D/cung_nu/sprites"}
L = lambda p: np.asarray(Image.open(p).convert("RGBA"))


def over(a, b):
    x = Image.fromarray(a); x.alpha_composite(Image.fromarray(b)); return np.asarray(x)


def offpal(im):
    op = im[..., 3] > 0
    return len({c for c in map(tuple, im[op][:, :3]) if c not in PAL}) and sum(1 for c in map(tuple, im[op][:, :3]) if c not in PAL)


def cells(im, c):
    for r in range(im.shape[0] // c):
        for f in range(im.shape[1] // c):
            yield r, f, im[r * c:(r + 1) * c, f * c:(f + 1) * c]


def touch(im, c):
    return [f"{r}#{f}" for r, f, x in cells(im, c) if (a := x[..., 3] > 0)[0].any() | a[-1].any() | a[:, 0].any() | a[:, -1].any()]


def frags(im, c, lim):
    out = []
    for r, f, x in cells(im, c):
        a = x[..., 3] > 0
        lab, n = nd.label(a, structure=np.ones((3, 3)))
        if n > 1 and (sz := nd.sum(a, lab, range(1, n + 1)) <= lim).any():
            out.append(f"{r}#{f}")
    return out


bad = 0
for hero in ("cung_nam", "cung_nu"):
    for t in ("p5", "p6"):
        code, helm = f"hero_{hero}_{t}", f"helm_cung_{t}" + ("_nu" if hero == "cung_nu" else "")
        for d in ("down", "side", "up"):
            names = [f"{code}_{d}", f"{helm}_{d}", f"{code}_fg_{d}"]
            for suf, c, lim in (("", 128, 40), ("@2x", 256, 160)):
                ims = {}
                for n in names:
                    p = S / f"{n}{suf}.png"
                    if not p.exists():
                        print("THIẾU", p.name); bad += 1; continue
                    ims[n] = L(p)
                    op = offpal(ims[n]); tc = touch(ims[n], c)
                    if op or tc:
                        print(f"{p.name}: màu ngoài §6 {op}, chạm mép {tc}"); bad += 1
                base, hl = ims[names[0]], ims[names[1]]
                sh = L(HB[hero] / f"hair_{hero}_{d}{suf}.png")
                fb, fm, fh = frags(base, c, lim), frags(over(base, hl), c, lim), frags(over(base, sh), c, lim)
                if fm or fh:
                    bad += 1
                print(f"{code} {d}{suf}: mảnh rời giáp+mũ {len(fm)}, giáp+tóc chung {len(fh)} (sheet giáp đứng riêng {len(fb)} frame)")
            ious, bots = [], set()
            for v in ("", "full", "hair"):
                g = L(G / f"{code}{v}" / f"{code}{v}_{d}.png"); p = L(P / f"{code}{v}" / f"{code}{v}_{d}.png")
                for r, f, x in cells(g, 128):
                    y = p[r * 128:(r + 1) * 128, f * 128:(f + 1) * 128]
                    a, b = x[..., 3] > 0, y[..., 3] > 0
                    if a.any() or b.any():
                        ious.append((a & b).sum() / (a | b).sum())
            sheet = over(over(L(S / f"{code}_{d}.png"), L(S / f"{helm}_{d}.png")), np.zeros((1152, 768, 4), np.uint8))
            for f in range(6):
                for comp in (over(L(S / f"{code}_{d}.png"), L(S / f"{helm}_{d}.png")), over(L(S / f"{code}_{d}.png"), L(HB[hero] / f"hair_{hero}_{d}.png"))):
                    ys = np.nonzero(comp[:128, f * 128:(f + 1) * 128, 3].any(1))[0]
                    if ys.size: bots.add(int(ys.max()))
            h1 = np.nonzero(over(L(S / f"{code}_{d}.png"), L(S / f"{helm}_{d}.png"))[:128, :128, 3].any(1))[0]
            h2 = np.nonzero(over(L(S / f"{code}_{d}.png"), L(HB[hero] / f"hair_{hero}_{d}.png"))[:128, :128, 3].any(1))[0]
            print(f"   {d}: đáy idle {sorted(bots)}, cao idle#0 mũ {np.ptp(h1) + 1} / tóc {np.ptp(h2) + 1} px, IoU Godot/Python min {min(ious):.4f}")
            if bots != {119} or min(ious) < 0.998:
                bad += 1
print("LỖI:", bad)
