"""
art/mount/tools/assemble.py — ghép frame render 4x (640×512) thành sheet thú cưỡi ô 160×128 (+ @2x 320×256).

  python art/mount/tools/assemble.py <code> <frames_dir> <out_dir> --spec art/mount/specs/<code>.py

Giống art/rig/assemble.py: thu nhỏ Lanczos premultiplied -> @2x, nới viền ngoài #2A1A12, mép sắc, ép màu §6 -> 1x.
Không nâng frame (điểm yên phải cố định) — nếu có gì lòi quá đáy thì báo lỗi.
Thêm:
  * lớp phủ <code>_<dir>_fg.png (spec.FG): đúng điểm ảnh của sheet chính, lọc theo bóng các bộ phận phủ
    (render riêng scene <code>_<dir>fg) nới 1 px — game vẽ SAU người cưỡi.
  * spec.EMBERS(dir, anim, f, cell1x) (tuỳ chọn): vẽ thêm tàn lửa (VFX, không viền) vào frame.
"""

import argparse
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from process_sprite import add_outer_outline, finish_cell, resize_premult  # noqa: E402

STROKE2 = 4
CW, CH = 160, 128


def load(frames, code, d, anim, f):
    return np.asarray(Image.open(Path(frames) / f"{code}_{d}" / f"{anim}_{f}.png").convert("RGBA"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("code")
    ap.add_argument("frames")
    ap.add_argument("out")
    ap.add_argument("--spec", required=True)
    a = ap.parse_args()
    sp = importlib.util.spec_from_file_location("spec", a.spec)
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    embers = getattr(mod, "EMBERS", None)
    fgs = getattr(mod, "FG", {})

    out = Path(a.out)
    (out / "preview").mkdir(parents=True, exist_ok=True)
    cols = max(v[0] for v in mod.ANIM_LIST.values())
    rows = list(mod.ANIM_LIST.items())
    report = []
    for d in mod.DIRS:
        sheet1 = Image.new("RGBA", (cols * CW, len(rows) * CH))
        sheet2 = Image.new("RGBA", (cols * CW * 2, len(rows) * CH * 2))
        fg1 = Image.new("RGBA", sheet1.size) if d in fgs else None
        for ri, (anim, (nf, fps, loop, _)) in enumerate(rows):
            gif = []
            for f in range(nf):
                c2 = resize_premult(load(a.frames, a.code, d, anim, f), (CW * 2, CH * 2))
                c2 = add_outer_outline(c2, STROKE2)
                opq = np.nonzero(c2[..., 3].max(1) > 40)[0]
                if len(opq) and opq.max() > 2 * (CH - 8) - 1:
                    report.append(f"{d}/{anim}#{f}: LÒI QUÁ ĐÁY {opq.max() - (2 * (CH - 8) - 1)} px @2x")
                c2, c1 = finish_cell(c2, (CW, CH))
                if embers:
                    c1, c2 = embers(d, anim, f, c1, c2)
                edge = (c1[0, :, 3].max(), c1[-1, :, 3].max(), c1[:, 0, 3].max(), c1[:, -1, 3].max())
                if max(edge) > 0:
                    names = [n for n, e in zip(("trên", "dưới", "trái", "phải"), edge) if e > 0]
                    report.append(f"{d}/{anim}#{f}: chạm mép {'/'.join(names)}")
                sheet1.paste(Image.fromarray(c1), (f * CW, ri * CH))
                sheet2.paste(Image.fromarray(c2), (f * CW * 2, ri * CH * 2))
                if fg1 is not None:
                    m4 = load(a.frames, a.code, d + "fg", anim, f)
                    m1 = np.asarray(Image.fromarray(m4[..., 3]).resize((CW, CH), Image.BILINEAR)) > 60
                    m1 = ndimage.binary_dilation(m1, iterations=1)
                    fc = c1.copy()
                    fc[~m1] = 0
                    fg1.paste(Image.fromarray(fc), (f * CW, ri * CH))
                g = Image.new("RGBA", (CW, CH), (125, 179, 90, 255))
                g.alpha_composite(Image.fromarray(c1))
                gif.append(g.resize((CW * 3, CH * 3), Image.NEAREST).convert("RGB"))
            gif[0].save(out / "preview" / f"{a.code}_{d}_{anim}.gif", save_all=True, append_images=gif[1:],
                        duration=int(1000 / fps), loop=0, disposal=2)
        sheet1.save(out / f"{a.code}_{d}.png")
        sheet2.save(out / f"{a.code}_{d}@2x.png")
        if fg1 is not None:
            fg1.save(out / f"{a.code}_{d}_fg.png")
        print(f"{a.code}_{d}.png  {sheet1.size}  ({len(rows)} hàng × {cols} cột, ô {CW}×{CH})" + ("  + _fg" if fg1 else ""))
    print("\n".join(report) if report else "OK: không frame nào lòi đáy / chạm mép ô.")


if __name__ == "__main__":
    main()
