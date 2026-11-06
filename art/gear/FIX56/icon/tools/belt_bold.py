"""FIX56/icon/tools/belt_bold.py — đai lưng P1–P6 (18 icon) đọc rõ hơn ở 1x (0 credit), làm trên bản 1x đã ép §6:
1. thân dày thêm 1 px: mỗi cột chèn 1 px (nhân đôi px giữa đoạn đục DƯỚI CÙNG của cột — với đai vòng P1 là thân trước),
   điểm chèn làm mượt (trung vị 9 cột) để chạy theo cung đai P5/P6; khoá/dải màu hệ giữ nguyên, chỉ giãn dọc.
2. viền ngoài #2A1A12 liền: vòng px biên (8 lân cận) -> #2A1A12; thêm 1 px viền ra ngoài theo chiều dọc
   (mép trên/dưới dày 2 px; chiều ngang giữ nguyên nên cạnh dài vẫn 58 px).
Nguồn: FIX56/icon/before/<tên>.png (bản client cũ). Ra: FIX56/icon/out/<tên>.png."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

H = Path(__file__).resolve().parents[1]
OUTL = np.array([0x2A, 0x1A, 0x12], np.uint8)
NAMES = [f"icon_belt_{k}_p{p}" for k in ("chien", "muu", "cung") for p in range(1, 7)]


def thicken(a):
    op = a[..., 3] > 0
    W = a.shape[1]
    ins = np.full(W, -1)
    for x in range(W):
        ys = np.nonzero(op[:, x])[0]
        if len(ys) < 5:
            continue
        # đoạn liền dưới cùng
        br = np.nonzero(np.diff(ys) > 1)[0]
        seg = ys[br[-1] + 1:] if len(br) else ys
        if len(seg) >= 5:
            ins[x] = (seg[0] + seg[-1] + 1) // 2
    xs = np.nonzero(ins >= 0)[0]
    sm = ins.copy()
    for x in xs:
        win = ins[max(0, x - 4):x + 5]
        sm[x] = int(np.median(win[win >= 0]))
    out = np.zeros((a.shape[0] + 1, W, 4), np.uint8)
    for x in range(W):
        col = a[:, x]
        y = sm[x] if sm[x] >= 0 else a.shape[0]
        out[:y, x] = col[:y]
        if y < a.shape[0]:
            out[y, x] = col[y]
            out[y + 1:, x] = col[y:]
    return out


def outline(a):
    op = a[..., 3] > 0
    inner = ndimage.binary_erosion(op, np.ones((3, 3), bool), border_value=0)
    ring = op & ~inner
    vgrow = ndimage.binary_dilation(op, np.array([[0, 1, 0], [0, 1, 0], [0, 1, 0]], bool)) & ~op
    b = a.copy()
    b[ring | vgrow, :3] = OUTL
    b[ring | vgrow, 3] = 255
    return b


def fit64(a):
    """bỏ 1 hàng trống (thêm do chèn) — giữ 64×64, căn giữa theo bbox dọc."""
    op = a[..., 3] > 0
    ys = np.nonzero(op.any(1))[0]
    h = ys[-1] - ys[0] + 1
    out = np.zeros((64, 64, 4), np.uint8)
    y0 = (64 - h) // 2
    out[y0:y0 + h] = a[ys[0]:ys[-1] + 1]
    return out


if __name__ == "__main__":
    (H / "out").mkdir(exist_ok=True)
    for n in NAMES:
        a = np.asarray(Image.open(H / "before" / f"{n}.png").convert("RGBA"))
        b = fit64(outline(thicken(a)))
        Image.fromarray(b, "RGBA").save(H / "out" / f"{n}.png")
    print(len(NAMES), "đai")
