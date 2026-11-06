"""
gear/P56/muu/tools/layers56.py <nam|nu> <p5|p6> — sheet giáp + lớp mũ (hiệu ảnh) + cấy tóc gốc + kiểm tra §10 cho P5/P6 muu.
Gộp P34/chien/tools/layers34.py (cấy + nối điểm lẻ) và P34/cung/tools/fixremnant.py (vụn mũ ngoài đầu gốc -> lớp mũ).

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/P56/muu/tools/layers56.py nam p5

Lớp tóc KHÔNG xuất: dùng chung client hair_muu_<giới>_<dir> (= hiệu ảnh so với sheet P1 B/muu, D/muu_nu).
1. Sheet render Godot GỐC lưu ở <g>/work/orig_sheets (fg lấy từ đây, để tóc cấy không lọt vào fg).
2. CẤY điểm bản `hair` (đầu gốc) ở chỗ tóc chung chưa phủ kín, CHỈ trong vùng mũ phủ kín (bản full đục và khác sheet).
3. Nối điểm lẻ của tóc chung bằng 1 điểm viền từ sheet P1 (kề cả điểm lẻ lẫn thân).
4. Vụn mũ ở sheet giáp nằm ngoài bóng đầu gốc (P1 + tóc chung, nới 1/2 px), nửa trên ô -> chuyển sang lớp mũ.
5. Lớp mũ = hiệu ảnh bản full so với sheet MỚI.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

A = Path(__file__).resolve().parents[4]          # art/
sys.path.insert(0, str(A / "tools"))
from process_sprite import palette_from_style_guide  # noqa: E402

PAL = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
DIRS = ("down", "side", "up")
ROWS = [("idle", 4), ("walk", 6), ("attack", 6), ("cast", 6), ("hurt", 2), ("die", 6), ("gather", 4),
        ("ride_idle", 4), ("ride_walk", 6)]
SRC = {"nam": A / "gear/B/muu/sprites", "nu": A / "gear/D/muu_nu/sprites"}


def load(p):
    return np.asarray(Image.open(p).convert("RGBA"))


def diff_layer(base, other):
    m = np.any(base != other, axis=-1)
    out = np.zeros_like(other)
    out[m] = other[m]
    return out


def over(dst, src):
    a = Image.fromarray(dst)
    a.alpha_composite(Image.fromarray(src))
    return np.asarray(a)


def off_palette(im):
    op = im[..., 3] > 0
    return sum(1 for c in map(tuple, im[op][:, :3]) if c not in PAL)


def frags(im, cell):
    n = tot = mx = 0
    for r, (name, k) in enumerate(ROWS):
        for f in range(k):
            a = im[r * cell:(r + 1) * cell, f * cell:(f + 1) * cell, 3] > 40
            lab, c = ndimage.label(a, structure=np.ones((3, 3)))
            if c > 1:
                sz = sorted(ndimage.sum(a, lab, range(1, c + 1)))[:-1]
                n += 1
                tot += int(sum(sz))
                mx = max(mx, int(max(sz)))
    return n, tot, mx


def touches(im, cell):
    for r, (_, n) in enumerate(ROWS):
        for f in range(n):
            a = im[r * cell:(r + 1) * cell, f * cell:(f + 1) * cell, 3] > 0
            if a[0].any() or a[-1].any() or a[:, 0].any() or a[:, -1].any():
                return True
    return False


def lone_mask(comp, cell):
    lone = np.zeros(comp.shape[:2], bool)
    for r, (_, n) in enumerate(ROWS):
        for f in range(n):
            sl = (slice(r * cell, (r + 1) * cell), slice(f * cell, (f + 1) * cell))
            a = comp[sl][..., 3] > 40
            lab, k = ndimage.label(a, structure=np.ones((3, 3)))
            if k > 1:
                sz = ndimage.sum(a, lab, range(1, k + 1))
                lone[sl] = np.isin(lab, 1 + np.nonzero(sz < 0.5 * sz.max())[0])
    return lone


def main():
    g, tier = sys.argv[1], sys.argv[2]
    hero = f"muu_{g}"
    J = A / "gear/P56/muu" / g
    G, P, OUT, ORIG = J / "work/godot", J / "work/py", J / "sprites", J / "work/orig_sheets"
    code = f"hero_{hero}_{tier}"
    helm_name = f"helm_muu_{tier}" + ("_nu" if g == "nu" else "")
    OUT.mkdir(parents=True, exist_ok=True)
    ORIG.mkdir(parents=True, exist_ok=True)
    for d in DIRS:
        for suf in ("", "@2x"):
            cell = 256 if suf else 128
            base = load(G / code / f"{code}_{d}{suf}.png")
            Image.fromarray(base).save(ORIG / f"{code}_{d}{suf}.png")
            full = load(G / f"{code}full" / f"{code}full_{d}{suf}.png")
            hairr = load(G / f"{code}hair" / f"{code}hair_{d}{suf}.png")
            shared = load(SRC[g] / f"hair_{hero}_{d}{suf}.png")
            p1 = load(SRC[g] / f"hero_{hero}_p1_{d}{suf}.png")
            before = over(base, shared)
            h0 = int(((hairr[..., 3] > 127) & (before[..., 3] < 128)).sum())
            covered = (full[..., 3] == 255) & np.any(full != base, -1)
            m = np.any(hairr != base, -1) & (shared[..., 3] < 255) & covered
            base2 = base.copy()
            base2[m] = hairr[m]
            bridged = 0
            for _ in range(3):
                lone = lone_mask(over(base2, shared), cell)
                if not lone.any():
                    break
                nb = ndimage.binary_dilation(lone, structure=np.ones((3, 3))) & (base2[..., 3] == 0) & (p1[..., 3] > 40)
                nb &= ndimage.binary_dilation(base2[..., 3] > 40, structure=np.ones((3, 3)))
                base2[nb] = p1[nb]
                bridged += int(nb.sum())
            # vụn mũ ở sheet giáp ngoài bóng đầu gốc -> bỏ khỏi sheet (sẽ vào lớp mũ qua hiệu ảnh vì bản full có)
            orig = ndimage.binary_dilation(over(p1, shared)[..., 3] > 0, iterations=1 if suf == "" else 2)
            top = (np.arange(base2.shape[0]) % cell < 60 * cell // 128)[:, None]
            mv = top & (base2[..., 3] > 0) & (shared[..., 3] == 0) & ~orig & (full[..., 3] > 0) & ~m
            base2[mv] = 0
            helm = diff_layer(base2, full)
            Image.fromarray(base2).save(OUT / f"{code}_{d}{suf}.png")
            Image.fromarray(helm).save(OUT / f"{helm_name}_{d}{suf}.png")
            e1 = int(np.any(over(base2, helm) != full, -1).sum())
            comp = over(base2, shared)
            dif = np.abs(comp.astype(int) - hairr.astype(int)).max(-1)
            holes = int(((hairr[..., 3] > 127) & (comp[..., 3] < 128)).sum())
            bad = off_palette(base2) + off_palette(helm)
            print(f"{d}{suf:4s}: cấy {int(m.sum())} px, nối {bridged}, vụn mũ chuyển {int(mv.sum())}; giáp+mũ lệch {e1}; "
                  f"giáp+tóc chung lệch >40: {int((dif > 40).sum())}, lỗ {h0}->{holes}; màu ngoài §6 {bad}; "
                  f"chạm mép {touches(base2, cell) or touches(helm, cell)}; mảnh rời (ô, px, lớn nhất) "
                  f"giáp+tóc {frags(comp, cell)} giáp+mũ {frags(over(base2, helm), cell)}")
        full1 = load(G / f"{code}full" / f"{code}full_{d}.png")
        ys = np.nonzero(full1[:128, :128, 3].any(1))[0]
        hair1 = over(load(OUT / f"{code}_{d}.png"), load(SRC[g] / f"hair_{hero}_{d}.png"))
        ys2 = np.nonzero(hair1[:128, :128, 3].any(1))[0]
        bots, ious, worst = set(), [], {}
        for v in ("", "full", "hair", "fan"):
            gg = load(G / f"{code}{v}" / f"{code}{v}_{d}.png")
            pp = load(P / f"{code}{v}" / f"{code}{v}_{d}.png")
            vi = []
            for r, (_, n) in enumerate(ROWS):
                for f in range(n):
                    cg = gg[r * 128:(r + 1) * 128, f * 128:(f + 1) * 128, 3] > 0
                    cp = pp[r * 128:(r + 1) * 128, f * 128:(f + 1) * 128, 3] > 0
                    vi.append((cg & cp).sum() / max((cg | cp).sum(), 1))
                    if r == 0 and v == "full":
                        bots.add(int(np.nonzero(cg.any(1))[0].max()))
            worst[v or "face"] = round(float(min(vi)), 4)
            ious += vi
        print(f"{d}: idle#0 cao {ys.max() - ys.min() + 1}px có mũ / {ys2.max() - ys2.min() + 1}px tóc, top y {ys.min()}, "
              f"đáy idle {sorted(bots)}, IoU Godot/Python min {worst}")


if __name__ == "__main__":
    main()
