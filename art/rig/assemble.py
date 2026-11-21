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
sys.path.insert(0, str(HERE.parent / "tools"))
from process_sprite import add_outer_outline, finish_cell, resize_premult  # noqa: E402

STROKE2 = 4


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("code")
    ap.add_argument("frames")
    ap.add_argument("out")
    ap.add_argument("--spec")
    ap.add_argument("--cell", type=int, default=128)
    ap.add_argument("--no-outline", action="store_true",
                    help="không thêm viền ngoài (tóc / mũ v2 đã có nét viền trong tranh; viền thêm phủ mép ô mặt mũ lên mắt)")
    ap.add_argument("--no-palette", action="store_true",
                    help="không ép bảng màu §6 (ảnh tô chuyển màu mịn như trang bị v2: ép bảng làm da / vải loang lổ)")
    ap.add_argument("--rows", help="chỉ ghép các hàng này (vd ride_idle,ride_walk — render.gd chỉ render các hàng đó); "
                                   "hàng khác để trống (art/gear_v2/ride_rows.py ghép riêng hàng cưỡi vào sheet đã cài)")
    a = ap.parse_args()
    only = set(a.rows.split(",")) if a.rows else None
    spec_path = Path(a.spec or HERE / "specs" / f"{a.code}.py")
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
            if only is not None and anim not in only:
                continue
            gif = []
            for f in range(nf):
                fr = np.asarray(Image.open(Path(a.frames) / f"{a.code}_{d}" / f"{anim}_{f}.png").convert("RGBA"))
                c2 = resize_premult(fr, (C2, C2))
                if not a.no_outline and c2[..., 3].max() > 0:   # khung trống (lớp không thấy ở hướng này): edt không có
                    c2 = add_outer_outline(c2, STROKE2)           # nền → vẽ chấm viền ở góc trên-trái ô
                c2, c1 = finish_cell(c2, (C, C), palette=not a.no_palette)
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
