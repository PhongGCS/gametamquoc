"""
art/rig/assemble.py — ghép frame Godot đã render thành sprite sheet đúng YEU_CAU_SPRITE.

  uv run --python 3.12 --with pillow --with numpy --with scipy \
    python art/rig/assemble.py <code> <frames_dir> <out_dir> [--spec art/rig/specs/<code>.py]

Mỗi frame 4x (512) -> @2x (256): thu nhỏ Lanczos premultiplied, nới viền ngoài #2A1A12,
mép sắc, ép màu bảng §6 -> bản 1x (128). Sheet: mỗi hàng 1 animation theo thứ tự trong spec,
6 cột (ô thừa để trống). Xuất <code>_<dir>.png và <code>_<dir>@2x.png, kèm GIF xem thử từng hàng.
"""

import argparse
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from process_sprite import add_outer_outline, finish_cell, resize_premult  # noqa: E402

STROKE2 = 4
# lubo_fix: lông trĩ vẽ bằng màu đánh dấu (tools/fix_plume.py: G cao, R = 0, B = vạch) -> tô lại + viền mảnh
PL_BASE = np.array([150, 38, 34], float)      # đỏ sẫm thân lông
PL_BAR = np.array([226, 178, 112], float)     # vạch vàng nhạt
PL_OUT = np.array([0x2A, 0x1A, 0x12], float)
STROKE2_THIN = 2                              # viền ngoài quanh lông: 1 px ở 1x (thường 2 px)


def plume_marker(c2):
    """Trả (ảnh đã tô lại màu lông, mặt nạ điểm lông)."""
    f = c2.astype(float)
    r, g, b, a = f[..., 0], f[..., 1], f[..., 2], f[..., 3]
    m = (a > 0) & (g - r > 40) & (r < 110)
    k = np.clip((g - r) / 255, 0, 1)[..., None]
    t = np.clip(b / np.maximum(g, 1) / (200 / 255), 0, 1)[..., None]
    col = PL_BASE * (1 - t) + PL_BAR * t
    out = f.copy()
    out[..., :3] = np.where(m[..., None], col * k + PL_OUT * (1 - k), f[..., :3])
    return out.clip(0, 255).astype(np.uint8), m


def outline_thin(rgba, px, px_thin, thin):
    """Như add_outer_outline nhưng quanh điểm `thin` chỉ nới px_thin."""
    al = rgba[..., 3].astype(np.float32) / 255
    dist, (iy, ix) = ndimage.distance_transform_edt(al < 0.5, return_indices=True)
    pmap = np.where(thin[iy, ix], px_thin, px)
    grown = np.maximum(np.clip(pmap + 0.5 - dist, 0, 1), al)
    out = rgba.astype(np.float32)
    add = np.clip(grown - al, 0, 1)
    new_a = al + add
    for i, c in enumerate(PL_OUT):
        out[..., i] = np.where(new_a > 0, (out[..., i] * al + c * add) / np.maximum(new_a, 1e-4), 0)
    out[..., 3] = new_a * 255
    return out.clip(0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("code")
    ap.add_argument("frames")
    ap.add_argument("out")
    ap.add_argument("--spec")
    ap.add_argument("--cell", type=int, default=256)
    a = ap.parse_args()
    spec_path = Path(a.spec or HERE.parent / "specs" / f"{a.code}.py")
    sp = importlib.util.spec_from_file_location("spec", spec_path)
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)

    out = Path(a.out)
    (out / "preview").mkdir(parents=True, exist_ok=True)
    C, C2 = a.cell, a.cell * 2
    cols = max(v[0] for v in mod.ANIM_LIST.values())
    report = []
    for d in mod.DIRS:
        rows = list(mod.ANIM_LIST.items())
        sheet1 = Image.new("RGBA", (cols * C, len(rows) * C))
        sheet2 = Image.new("RGBA", (cols * C2, len(rows) * C2))
        for ri, (anim, (nf, fps, loop, _)) in enumerate(rows):
            gif = []
            for f in range(nf):
                fr = np.asarray(Image.open(Path(a.frames) / f"{a.code}_{d}" / f"{anim}_{f}.png").convert("RGBA"))
                c2 = resize_premult(fr, (C2, C2))
                c2, thin = plume_marker(c2)
                c2 = outline_thin(c2, STROKE2, STROKE2_THIN, thin)
                # giữ chân trên mặt đất: nếu mũi giày / thân chúi quá đáy pivot (y 1x = C-9) thì đẩy cả frame lên
                opq = np.nonzero(c2[..., 3].max(1) > 40)[0]
                over = int(opq.max()) - (2 * (C - 8) - 1) if len(opq) else 0
                if over > 0:
                    c2 = np.concatenate([c2[over:], np.zeros_like(c2[:over])], 0)
                    report.append(f"{d}/{anim}#{f}: nâng {over / 2:.1f} px (1x) về mặt đất")
                c2, c1 = finish_cell(c2, (C, C))
                edge = (c1[0, :, 3].max(), c1[-1, :, 3].max(), c1[:, 0, 3].max(), c1[:, -1, 3].max())
                if max(edge) > 0:
                    names = [n for n, e in zip(("trên", "dưới", "trái", "phải"), edge) if e > 0]
                    report.append(f"{d}/{anim}#{f}: chạm mép {'/'.join(names)}")
                lab, nlab = ndimage.label(c1[..., 3] > 40, structure=np.ones((3, 3)))
                if nlab > 1:
                    sz = ndimage.sum(np.ones_like(lab), lab, range(1, nlab + 1))
                    small = [int(x) for x in sz if x < 0.5 * sz.max()]
                    if small:
                        report.append(f"{d}/{anim}#{f}: mảnh rời {small} px")
                sheet1.paste(Image.fromarray(c1), (f * C, ri * C))
                sheet2.paste(Image.fromarray(c2), (f * C2, ri * C2))
                g = Image.new("RGBA", (C, C), (125, 179, 90, 255))
                g.alpha_composite(Image.fromarray(c1))
                gif.append(g.resize((C * 3, C * 3), Image.NEAREST).convert("RGB"))
            gif[0].save(out / "preview" / f"{a.code}_{d}_{anim}.gif", save_all=True, append_images=gif[1:],
                        duration=int(1000 / fps), loop=0 if loop else 1, disposal=2)
        sheet1.save(out / f"{a.code}_{d}.png")
        sheet2.save(out / f"{a.code}_{d}@2x.png")
        print(f"{a.code}_{d}.png  {sheet1.size}  ({len(rows)} hàng × {cols} cột, ô {C})")
    print("\n".join(report) if report else "OK: không frame nào chạm mép ô hay có mảnh rời.")


if __name__ == "__main__":
    main()
