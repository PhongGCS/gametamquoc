"""FIX56/icon/tools/mkref_glove.py — ref cho tờ găng đôi P5/P6:
ref/glove_layout.png : lưới 3×2 găng ĐÔI P4 (bố cục đôi, cỡ ô) trên magenta
ref/glove_design.png : găng P5 (đã bỏ ánh lam -> đen trung tính) | găng P6 hiện tại, phóng lớn, trên magenta"""
import colorsys
from pathlib import Path
import numpy as np
from PIL import Image

H = Path(__file__).resolve().parents[1]
ART = H.parents[2]
SP = ART.parent / "client/assets/sprites"
P56 = ART / "gear/P56/icon/out"
K = ("chien", "muu", "cung")
C = 340
im = Image.new("RGB", (C * 3, C * 2), (255, 0, 255))
for r in range(2):
    for c, k in enumerate(K):
        ic = Image.open(SP / f"icon_glove_{k}_p4.png").convert("RGBA").resize((256, 256), Image.NEAREST)
        im.paste(ic, (c * C + 42, r * C + 42), ic)
im.save(H / "ref/glove_layout.png")


def neutral(a):
    a = a.copy()
    rgb = a[..., :3].astype(float) / 255
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            if a[y, x, 3] == 0:
                continue
            h, s, v = colorsys.rgb_to_hsv(*rgb[y, x])
            if 0.5 < h < 0.72 and s > 0.12:
                a[y, x, :3] = np.array(colorsys.hsv_to_rgb(0.69, 0.06, v * 0.85)) * 255
    return a


im = Image.new("RGB", (C * 2 + 40, C + 40), (255, 0, 255))
for c, p in enumerate((5, 6)):
    a = np.asarray(Image.open(P56 / f"icon_glove_chien_p{p}@2x.png").convert("RGBA"))
    if p == 5:
        a = neutral(a)
    ic = Image.fromarray(a).resize((320, 320), Image.NEAREST)
    im.paste(ic, (c * (C + 20) + 30, 30), ic)
im.save(H / "ref/glove_design.png")
print("ok")
