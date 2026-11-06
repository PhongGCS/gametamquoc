"""gear/P56/icon/tools/mkref.py — ảnh ref cho từng tờ: lưới 3×3 icon P4 cùng loại (×4, nền magenta) để AI giữ khung/cỡ + màu hệ."""
from pathlib import Path
from PIL import Image

ART = Path(__file__).resolve().parents[4]
SP = ART.parent / "client/assets/sprites"
REF = Path(__file__).resolve().parents[1] / "ref"
K = ("chien", "muu", "cung")
GRIDS = {
    "s1_p5": [[f"icon_boots_{k}_p4" for k in K], [f"icon_ring_{k}_p4" for k in K], [f"icon_glove_{k}_p4" for k in K]],
    "s3_belt_neck": [[f"icon_belt_{k}_p4" for k in K], [f"icon_belt_{k}_p4" for k in K],
                     ["icon_neck_p4", "icon_neck_p4", "icon_jade_p4"]],
}
GRIDS["s2_p6"] = GRIDS["s1_p5"]
C = 340
REF.mkdir(exist_ok=True)
for name, g in GRIDS.items():
    im = Image.new("RGB", (C * 3, C * 3), (255, 0, 255))
    for r, row in enumerate(g):
        for c, n in enumerate(row):
            ic = Image.open(SP / f"{n}.png").convert("RGBA").resize((256, 256), Image.NEAREST)
            im.paste(ic, (c * C + 42, r * C + 42), ic)
    im.save(REF / f"{name}.png")
    print(name)
