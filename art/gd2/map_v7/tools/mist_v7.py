"""mist_v7.py — sương núi Ba Thục (0 credit): dải sương thấp cố định (giữ đáy 247) + 5 làn sương trôi ngang lặp vòng, 6 frame ô 256, 6 fps.
Màu trắng ngà/xám nhạt §6, alpha mềm (lõi ~170). -> sprites/prop_bashu_mist.png (frame 0) + prop_bashu_mist_anim.png (1536×256)."""
import math
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from process_sprite import palette_from_style_guide, snap_to_palette
_, PAL = palette_from_style_guide()
C, K = 256, 2
S = C * K


def frame(f, n=6):
    m = Image.new("L", (S, S), 0); d = ImageDraw.Draw(m)
    d.ellipse((P(30), P(212), P(226), P(250)), fill=200)          # dải sương thấp cố định
    ph = 2 * math.pi * f / n
    for i, (x, y, rx, ry, amp) in enumerate([(70, 196, 52, 16, 10), (160, 200, 60, 15, 12), (110, 176, 46, 12, 9), (180, 170, 34, 10, 8), (60, 166, 30, 9, 7)]):
        cx = x + amp * math.sin(ph + i * 1.3)
        cy = y + 2 * math.sin(ph * 2 + i)
        d.ellipse((P(cx - rx), P(cy - ry), P(cx + rx), P(cy + ry)), fill=170)
    m = m.filter(ImageFilter.GaussianBlur(10))
    al = np.asarray(m).astype(float)
    yy = np.linspace(0, 1, S)[:, None]
    rgb = np.zeros((S, S, 3)); top = np.array([0xF0, 0xED, 0xE6]); bot = np.array([0xD0, 0xCB, 0xC1])
    t = np.clip((yy - 0.6) / 0.38, 0, 1)[..., None]
    rgb[:] = top * (1 - t) + bot * t
    a = np.dstack([rgb, al]).astype(np.uint8)
    im = Image.fromarray(a, "RGBA").resize((C, C), Image.LANCZOS)
    a = np.asarray(im).copy()
    a[..., 3] = np.where(a[..., 3] < 24, 0, np.minimum(a[..., 3], 180))
    a[..., :3] = snap_to_palette(a[..., :3], np.full(a.shape[:2], 255), PAL)
    for src, dst in [("F4E6FF", "F0EDE6"), ("F5FFEB", "F5F0E6"), ("E8EDF1", "E6E2D9"), ("DCE3EA", "DBD8D2"), ("BDC3CA", "C7C3BA")]:
        a[np.all(a[..., :3] == np.array(list(bytes.fromhex(src))), -1), :3] = tuple(bytes.fromhex(dst))   # bỏ ánh tím/lam/lục lẻ
    return a


def P(v):
    return v * K


frames = [frame(f) for f in range(6)]
# đặt đáy (alpha > 128) đúng y = 247 cho mọi frame (dải thấp cố định nên dời chung)
bot = max(int(np.nonzero(fr[..., 3] > 128)[0].max()) for fr in frames)
frames = [np.roll(fr, 247 - bot, 0) for fr in frames]
Image.fromarray(frames[0]).save("sprites/prop_bashu_mist.png")
Image.fromarray(np.concatenate(frames, 1)).save("sprites/prop_bashu_mist_anim.png")
print("mist đáy", [int(np.nonzero(fr[..., 3] > 128)[0].max()) for fr in frames])
