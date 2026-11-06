"""FIX56/muu/tools/bluepct.py <dir_sprites> [tag] — % px lam (hue 190–250°, sat > 0,2) trên vùng giáp+mũ ở 1x idle#0 mỗi hướng.
Vùng = điểm đục của sheet giáp + lớp mũ, trừ viền ngoài #2A1A12. Viền hệ muu = họ #3A6EA5 (gốc + bóng/sáng suy ra §5) -> không tính
vào tử số (cột 'lam'), cột 'lam+mép' coi cả điểm lam kề họ #3A6EA5 (mép khử răng cưa) là viền. In thêm % họ #3A6EA5, #4A5A78, #374C5A, #1F4E5F, đen #2B2A30."""
import colorsys
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage


def fam(h):
    rgb = tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    r, g, b = (c / 255 for c in rgb)
    hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
    sh = tuple(round(c * 255) for c in colorsys.hls_to_rgb((hh - 15 / 360) % 1, ll * 0.75, ss))
    hl = tuple(round(c * 255) for c in colorsys.hls_to_rgb(hh, min(1, ll + (1 - ll) * 0.35), ss))
    return {rgb, sh, hl}


def is_col(rgb, cols):
    m = np.zeros(rgb.shape[:2], bool)
    for c in cols:
        m |= np.all(rgb == np.array(c), -1)
    return m


def trim_zone(frame4):
    """vùng viền hệ ở 1x = điểm #3A6EA5 trong frame Godot 4x (bản full) gộp 4x4, nới 1 px (gồm mép khử răng cưa)."""
    f = np.asarray(Image.open(frame4).convert('RGBA')).astype(int)
    t = (np.abs(f[..., :3] - np.array([0x3A, 0x6E, 0xA5])).max(-1) <= 6) & (f[..., 3] > 0)
    return ndimage.binary_dilation(t.reshape(128, 4, 128, 4).any((1, 3)), structure=np.ones((3, 3)))


def measure(sheet, helm, zone=None):
    a = Image.fromarray(sheet[:128, :128].copy())
    if helm is not None:
        a.alpha_composite(Image.fromarray(helm[:128, :128]))
    im = np.asarray(a)
    rgb = im[..., :3]
    op = im[..., 3] > 0
    reg = op & ~is_col(rgb, fam("#2A1A12"))
    f = rgb.astype(float) / 255
    mx, mn = f.max(-1), f.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    hue = np.vectorize(lambda r, g, b: colorsys.rgb_to_hsv(r, g, b)[0] * 360, otypes=[float])(f[..., 0], f[..., 1], f[..., 2])
    blue = reg & (hue >= 190) & (hue <= 250) & (sat > 0.2)
    trim = reg & is_col(rgb, fam("#3A6EA5"))
    near = ndimage.binary_dilation(trim, iterations=1)
    n = reg.sum()
    zn = zone if zone is not None else near
    pc = lambda m: round(100 * m.sum() / max(n, 1), 1)
    return dict(lam_ngoai_vien=pc(blue & ~trim & ~zn), lam=pc(blue & ~trim), lam_mep=pc(blue & ~near), vien3A6EA5=pc(trim),
                c4A5A78=pc(reg & is_col(rgb, fam("#4A5A78"))), c374C5A=pc(reg & is_col(rgb, fam("#374C5A"))),
                c1F4E5F=pc(reg & is_col(rgb, fam("#1F4E5F"))), den2B2A30=pc(reg & is_col(rgb, fam("#2B2A30"))),
                c5E6670=pc(reg & is_col(rgb, fam("#5E6670"))), n=int(n))


if __name__ == "__main__":
    S = Path(sys.argv[1]); tag = sys.argv[2] if len(sys.argv) > 2 else ""
    for g in ("nam", "nu"):
        for d in ("down", "side", "up"):
            if not (S / f"hero_muu_{g}_p5_{d}.png").exists():
                continue
            sh = np.asarray(Image.open(S / f"hero_muu_{g}_p5_{d}.png").convert("RGBA"))
            hp = S / (f"helm_muu_p5_{d}.png" if g == "nam" else f"helm_muu_p5_nu_{d}.png")
            hm = np.asarray(Image.open(hp).convert("RGBA")) if hp.exists() else None
            fr = Path(sys.argv[3]) / g / f"godot/frames/hero_muu_{g}_p5full_{d}/idle_0.png" if len(sys.argv) > 3 else None
            z = trim_zone(fr) if fr is not None else None
            print(tag, g, d, {k: float(v) for k, v in measure(sh, hm, z).items()})
