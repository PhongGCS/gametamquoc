"""P34/cung/tools/prep.py — như gear/tools/prep_p3.py, tổng quát: tách nền ảnh giáp + căn theo ảnh rig gốc của hero.
  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/P34/cung/tools/prep.py <hero> <phẩm>  (hero = cung_nam | cung_nu)
Ra gear/P34/cung/work/rgba/<hero>_<p>_<dir>_v1.png."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

A = Path(__file__).resolve().parents[4]          # art/
sys.path.insert(0, str(A / "tools"))
from process_sprite import remove_background  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
SRCS = {"cung_nam": {"down": "cung_nam_down_rig_v1", "side": "cung_nam_side_rig_v1", "up": "cung_nam_up_rig_v2"},
        "cung_nu": {"down": "cung_nu_down_rig_v1", "side": "cung_nu_side_rig_v1", "up": "cung_nu_up_rig_v1"}}
NECK_Y = 620


def main():
    hero, tier = sys.argv[1], sys.argv[2]
    for d, s in SRCS[hero].items():
        ref = np.asarray(Image.open(A / f"buoc2/work/rgba/{s}.png").convert("RGBA"))
        rgb, fg, _ = remove_background(Image.open(HERE / f"source/raw/{hero}_{tier}_{d}_v1.png").convert("RGB"))
        new = np.dstack([rgb, (fg * 255).astype(np.uint8)])
        H, W = ref.shape[:2]
        if new.shape[:2] != (H, W):
            new = np.asarray(Image.fromarray(new, "RGBA").resize((W, H), Image.LANCZOS))
        ra = ref[..., 3] > 127
        about = (W / 2, np.nonzero(ra.any(1))[0].max())
        na = Image.fromarray(((new[..., 3] > 127) * 255).astype(np.uint8), "L")
        body = np.zeros((H, W), bool)
        body[NECK_Y:] = True

        def co(s_, dx, dy):
            cx, cy = about
            return (1 / s_, 0, cx - (dx + cx) / s_, 0, 1 / s_, cy - (dy + cy) / s_)

        def mask(s_, dx, dy, k):
            m = na.transform((W, H), Image.AFFINE, co(s_, dx, dy), resample=Image.NEAREST)
            return np.asarray(m.resize((W // k, H // k), Image.NEAREST)) > 127

        rq = np.asarray(Image.fromarray(ra).resize((W // 4, H // 4), Image.NEAREST))
        bq = body[::4, ::4][:H // 4, :W // 4]
        sc = lambda m, r, b: (m & r & b).sum() / max(((m | r) & b).sum(), 1)
        best = (-1, None)
        for s_ in np.arange(0.95, 1.051, 0.01):
            for dy in range(-20, 21, 4):
                for dx in range(-20, 21, 4):
                    v = sc(mask(s_, dx, dy, 4), rq, bq)
                    if v > best[0]:
                        best = (v, (s_, dx, dy))
        s0, dx0, dy0 = best[1]
        best = (-1, None)
        for s_ in (s0 - 0.005, s0, s0 + 0.005):
            for dy in range(dy0 - 3, dy0 + 4):
                for dx in range(dx0 - 3, dx0 + 4):
                    v = sc(mask(s_, dx, dy, 1), ra, body)
                    if v > best[0]:
                        best = (v, (s_, dx, dy))
        s_, dx, dy = best[1]
        pm = new.astype(np.float32)
        pm[..., :3] *= pm[..., 3:4] / 255
        ch = [np.asarray(Image.fromarray(pm[..., i], "F").transform((W, H), Image.AFFINE, co(s_, dx, dy),
                                                                     resample=Image.BICUBIC)) for i in range(4)]
        o = np.dstack(ch).clip(0, 255)
        a = o[..., 3:4]
        o[..., :3] = np.where(a > 0, o[..., :3] * 255 / np.maximum(a, 1e-6), 0)
        out = o.clip(0, 255).astype(np.uint8)
        (HERE / "work/rgba").mkdir(parents=True, exist_ok=True)
        Image.fromarray(out, "RGBA").save(HERE / f"work/rgba/{hero}_{tier}_{d}_v1.png")
        oy = np.nonzero(out[..., 3].max(1) > 127)[0]
        print(f"{d}: tỉ lệ {s_:.3f}, dời ({dx}, {dy}), IoU thân {best[0]:.3f}, y {oy.min()}-{oy.max()} | gốc đáy {about[1]}")


if __name__ == "__main__":
    main()
