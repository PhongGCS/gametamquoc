"""tent_recolor.py — lều liên quân = đổi màu vải lều Khăn Vàng prop_tent (props_zones, đã duyệt) sang 3 màu, 0 credit.
Ánh xạ từng tông vàng -> tông vải mới (sáng / gốc / bóng / tối)."""
import numpy as np
from PIL import Image
from pathlib import Path
src = Path(__file__).resolve().parents[3] / "props_zones/sprites/prop_tent.png"
a = np.asarray(Image.open(src).convert("RGBA"))
Y = ["#F2C230", "#E0B23A", "#D4A537", "#C9962A", "#A87B2E", "#E8C547", "#FFD34D"]
T = {"white": ["#EFE8D8", "#EFE8D8", "#D8D2C4", "#C7C3BA", "#9AA3AD", "#EFE8D8", "#FFFFFF"],
     "red":   ["#D9433A", "#D9433A", "#B8322A", "#B8322A", "#8E3B32", "#D9433A", "#FF7A2A"],
     "blue":  ["#3A7FD9", "#3A6EA5", "#3A6EA5", "#3A6EA5", "#1F4E5F", "#3A7FD9", "#8FD3FF"]}
def h(x): return np.array([int(x[i:i + 2], 16) for i in (1, 3, 5)], np.uint8)
for name, tgt in T.items():
    o = a.copy()
    for y, t in zip(Y, tgt):
        o[np.all(a[..., :3] == h(y), -1), :3] = h(t)
    Image.fromarray(o).save(f"sprites/prop_allied_tent_{name}.png")
    print(name, "đổi", sum(int(np.all(a[..., :3] == h(y), -1).sum()) for y in Y), "điểm")
