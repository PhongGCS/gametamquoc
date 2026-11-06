"""
gear/P56/chien/tools/layers34.py <job> <hero> <tier> — sheet giáp + lớp mũ (hiệu ảnh) + kiểm tra §10, cho P3/P4 chien.

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/P56/chien/tools/layers34.py nu_p3 chien_nu p3

Lớp tóc KHÔNG xuất: dùng chung client hair_<hero>_<dir> (= hiệu ảnh so với sheet P1, mà sheet P1 giữ mép tóc / tai /
tóc gáy quanh mặt). Sheet P3/P4 cắt đầu theo mũ nên ghép tóc chung bị thủng. Sửa (theo chỉ đạo luồng chính):
  CẤY vào sheet các điểm của bản render đầu gốc (`<code>hair`) ở chỗ tóc chung không phủ kín (alpha < 255),
  CHỈ trong vùng mũ phủ kín (bản full đục và khác sheet) -> khi đội mũ, tóc cấy nằm dưới mũ, không lòi ra.
  Lớp mũ tính lại = hiệu ảnh bản full so với sheet MỚI.
Vào: <job>/work/godot/<code>{,full,hair,dao}/..., <job>/work/py/... (IoU Godot/Python).
Ra: <job>/sprites/hero_<hero>_<tier>_<dir>{,@2x}.png, helm_chien_<tier>[_nu]_<dir>{,@2x}.png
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
SPR = A.parent / "client/assets/sprites"
REF = {"chien_nam": "hero_chien_nam_p3", "chien_nu": "hero_chien_nu_p1"}   # sheet gốc mà hair_<hero> được lấy hiệu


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
    """mảnh rời (ngoài mảnh lớn nhất, 8-liên thông, alpha > 40 như rig/assemble.py) trên mọi ô."""
    out = []
    for r, (name, n) in enumerate(ROWS):
        for f in range(n):
            a = im[r * cell:(r + 1) * cell, f * cell:(f + 1) * cell, 3] > 40
            lab, k = ndimage.label(a, structure=np.ones((3, 3)))
            if k > 1:
                sz = sorted(ndimage.sum(a, lab, range(1, k + 1)))[:-1]
                out.append(f"{name}#{f}:{[int(s) for s in sz]}")
    return out


def touches(im, cell):
    for r, (_, n) in enumerate(ROWS):
        for f in range(n):
            a = im[r * cell:(r + 1) * cell, f * cell:(f + 1) * cell, 3] > 0
            if a[0].any() or a[-1].any() or a[:, 0].any() or a[:, -1].any():
                return True
    return False


def main():
    job, hero, tier = sys.argv[1:4]
    J = A / "gear/P56/chien" / job
    G, P, OUT = J / "work/godot", J / "work/py", J / "sprites"
    code = f"hero_{hero}_{tier}"
    helm_name = f"helm_chien_{tier}" + ("_nu" if hero.endswith("_nu") else "")
    OUT.mkdir(parents=True, exist_ok=True)
    for stale in OUT.glob("hair_*.png"):         # tóc dùng chung: không xuất bản riêng
        stale.unlink()
    for d in DIRS:
        for suf in ("", "@2x"):
            cell = 256 if suf else 128
            base = load(G / code / f"{code}_{d}{suf}.png")
            full = load(G / f"{code}full" / f"{code}full_{d}{suf}.png")
            hairr = load(G / f"{code}hair" / f"{code}hair_{d}{suf}.png")
            shared = load(next(p for p in (SPR / f"hair_{hero}_{d}{suf}.png", A / f"gear/sprites/hair_{hero}_{d}{suf}.png",
                                           A / f"gear/D/{hero}/sprites/hair_{hero}_{d}{suf}.png") if p.exists()))
            before = over(base, shared)
            h0 = int(((hairr[..., 3] > 127) & (before[..., 3] < 128)).sum())
            covered = (full[..., 3] == 255) & np.any(full != base, -1)
            m = np.any(hairr != base, -1) & (shared[..., 3] < 255) & covered
            base2 = base.copy()
            base2[m] = hairr[m]
            # điểm lẻ còn lại khi ghép tóc chung: điểm của chính file tóc chung nằm trên chỗ sheet gốc của nó (REF)
            # có viền thân mà sheet mới không có -> cấy điểm REF kề bên (chỉ điểm kề cả điểm lẻ lẫn thân: 1 điểm viền nối, ~1–3 px/ô)
            rn = f"{REF[hero]}_{d}{suf}.png"
            ref = load(next(p for p in (SPR / rn, A / "gear/sprites" / rn, A / f"gear/D/{hero}/sprites" / rn) if p.exists()))
            bridged = 0
            for _ in range(3):
                comp = over(base2, shared)
                lone = np.zeros(comp.shape[:2], bool)
                for r, (_, n) in enumerate(ROWS):
                    for f in range(n):
                        sl = (slice(r * cell, (r + 1) * cell), slice(f * cell, (f + 1) * cell))
                        a = comp[sl][..., 3] > 40
                        lab, k = ndimage.label(a, structure=np.ones((3, 3)))
                        if k > 1:
                            sz = ndimage.sum(a, lab, range(1, k + 1))
                            lone[sl] = np.isin(lab, 1 + np.nonzero(sz < 0.5 * sz.max())[0])
                if not lone.any():
                    break
                nb = ndimage.binary_dilation(lone, structure=np.ones((3, 3))) & (base2[..., 3] == 0) & (ref[..., 3] > 40)
                nb &= ndimage.binary_dilation(base2[..., 3] > 40, structure=np.ones((3, 3)))   # chỉ điểm nối liền thân
                base2[nb] = ref[nb]
                bridged += int(nb.sum())
            helm = diff_layer(base2, full)
            Image.fromarray(base2).save(OUT / f"{code}_{d}{suf}.png")
            Image.fromarray(helm).save(OUT / f"{helm_name}_{d}{suf}.png")
            e1 = int(np.any(over(base2, helm) != full, -1).sum())
            comp = over(base2, shared)
            dif = np.abs(comp.astype(int) - hairr.astype(int)).max(-1)
            holes = int(((hairr[..., 3] > 127) & (comp[..., 3] < 128)).sum())
            extra = int(((hairr[..., 3] < 128) & (comp[..., 3] > 127)).sum())
            bad = off_palette(base2) + off_palette(helm)
            def nfr(im):
                f_ = frags(im, cell)
                return len(f_), sum(sum(eval(s.split(":")[1])) for s in f_), max([max(eval(s.split(":")[1])) for s in f_] or [0])
            fr = f"giáp cũ {nfr(base)} mới {nfr(base2)}, giáp+tóc trước {nfr(before)} sau {nfr(comp)}"
            fh = nfr(over(base2, helm))
            print(f"{d}{suf:4s}: cấy {int(m.sum())} px (+ nối điểm lẻ từ {REF[hero]} {bridged} px); ghép giáp+mũ lệch {e1}; giáp+tóc chung lệch "
                  f"{int((dif > 0).sum())} (>40: {int((dif > 40).sum())}), lỗ {h0}->{holes}, thừa {extra}; "
                  f"màu ngoài §6 {bad}; chạm mép {touches(base2, cell) or touches(helm, cell)}; "
                  f"mảnh rời (ô, tổng px, lớn nhất): {fr}, giáp+mũ {fh}")
        full1 = load(G / f"{code}full" / f"{code}full_{d}.png")
        ys = np.nonzero(full1[:128, :128, 3].any(1))[0]
        bots, ious = set(), []
        for v in ("", "full", "hair", "dao"):
            g = load(G / f"{code}{v}" / f"{code}{v}_{d}.png")
            p = load(P / f"{code}{v}" / f"{code}{v}_{d}.png")
            for r, (_, n) in enumerate(ROWS):
                for f in range(n):
                    cg = g[r * 128:(r + 1) * 128, f * 128:(f + 1) * 128, 3] > 0
                    cp = p[r * 128:(r + 1) * 128, f * 128:(f + 1) * 128, 3] > 0
                    ious.append((cg & cp).sum() / max((cg | cp).sum(), 1))
                    if r == 0 and v == "full":
                        bots.add(int(np.nonzero(cg.any(1))[0].max()))
        print(f"{d}: idle#0 cao {ys.max() - ys.min() + 1}px (có mũ), đáy idle {sorted(bots)}, "
              f"IoU Godot/Python min {min(ious):.4f}")


if __name__ == "__main__":
    main()
