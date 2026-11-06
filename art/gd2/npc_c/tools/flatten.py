"""Làm phẳng màu ảnh gốc rig (khử nhiễu nén -> mặt không lốm đốm sau khi ép bảng §6):
lọc trung vị 5×5, gom k-means 32 cụm, ép tâm cụm về bảng §6 ngay ở độ phân giải gốc. Ghi đè work/rgba/<file> (giữ bản .orig.png)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
A = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(A / "tools"))
from process_sprite import palette_from_style_guide, snap_to_palette  # noqa: E402
PAL = palette_from_style_guide()[1]
for f in sys.argv[1:]:
    p = Path(f); o = p.with_suffix(".orig.png")
    if not o.exists():
        Image.open(p).save(o)
    im = Image.open(o).convert("RGBA")
    rgb = np.asarray(im.convert("RGB").filter(ImageFilter.MedianFilter(5)))
    a = np.asarray(im)[..., 3]
    # gom màu theo cụm (k-means 32) rồi ép TÂM cụm về bảng §6 -> mỗi mảng màu phẳng chỉ ra 1 màu bảng
    from scipy.cluster.vq import kmeans2, vq
    m = a > 127
    px = rgb[m].astype(np.float64)
    rng = np.random.default_rng(0)
    cent, _ = kmeans2(px[rng.choice(len(px), min(40000, len(px)), replace=False)], 32, minit="++", seed=1)
    lab, _ = vq(px, cent)
    cs = snap_to_palette(cent.reshape(1, -1, 3).clip(0, 255).astype(np.uint8), np.full((1, len(cent)), 255, np.uint8), PAL)[0]
    # da: tâm cụm gần màu da sáng / da bóng của ảnh Meshy -> ép thẳng Da sáng #F2C9A0 / Da tối #D9A27A (§6),
    # tránh bị kéo về tông bóng cam / nâu do nằm giữa nhiều mã
    for src, dst in (((252, 197, 142), (242, 201, 160)), ((232, 150, 104), (217, 162, 122))):
        d = np.linalg.norm(cent - np.array(src), axis=1)
        cs[d < 26] = dst
    out = np.asarray(im).copy()
    out[m, :3] = cs[lab]
    out[~m, :3] = snap_to_palette(rgb, a, PAL)[~m]
    Image.fromarray(out.astype(np.uint8)).save(p)
    print(p.name, "ok")
