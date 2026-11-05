"""Mẩu nền 512px (+@2x) ép màu + ảnh xem thử ghép ở tỉ lệ game và ở 50%, + soi viền trên nền đen/trắng."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
from process_sprite import palette_from_style_guide, snap_to_palette

D = Path("buoc1"); S = D / "sprites"
_, pal = palette_from_style_guide()
g = np.asarray(Image.open(D / "source/raw/tile_co_duong_dat_v1.png").convert("RGB"))
g2 = snap_to_palette(g, np.full(g.shape[:2], 255), pal)
Image.fromarray(g2).save(S / "tile_co_duong_dat@2x.png")
g1 = Image.fromarray(g2).resize((512, 512), Image.LANCZOS)
g1 = Image.fromarray(snap_to_palette(np.asarray(g1), np.full((512, 512), 255), pal))
g1.save(S / "tile_co_duong_dat.png")

scene = g1.convert("RGBA")
def put(name, cx, foot_y, cell):
    im = Image.open(S / name)
    scene.alpha_composite(im, (cx - cell[0] // 2, foot_y - (cell[1] - 8)))
put("prop_cay_dao.png", 340, 250, (256, 256))
put("hero_chien_nam_down_idle.png", 200, 330, (128, 128))
put("mon_soi_xam_side_idle.png", 380, 420, (128, 128))
scene.save(D / "preview_scene_1x.png")
scene.resize((256, 256), Image.LANCZOS).save(D / "preview_scene_50pct.png")

# soi viền: sprite @2x trên nền đen, trắng, xanh cỏ
tiles = []
for n in ["hero_chien_nam_down_idle@2x.png", "mon_soi_xam_side_idle@2x.png"]:
    im = Image.open(S / n)
    for c in [(0, 0, 0), (255, 255, 255), (125, 179, 90)]:
        b = Image.new("RGBA", im.size, c + (255,)); b.alpha_composite(im); tiles.append(b)
sheet = Image.new("RGBA", (256 * 3, 256 * 2))
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % 3) * 256, (i // 3) * 256))
sheet.save(D / "preview_edges@2x.png")
print("ok")
