"""ride_cape.py — áo choàng khi cưỡi ngựa, hướng nghiêng (dùng trong make_spec_cape.py).

Vì sao cần: áo choàng bake nguyên khối theo xương thân; hàng ride_* (anims_common._ride) chỉ dời cả người cho hông về
yên ngựa → áo choàng cưỡi = đúng áo choàng đứng dời xuống ~6 px. Hướng nghiêng áo là một dải hẹp (~15–20 px ô 1x) buông
thẳng sau lưng tới bắp chân: khi ngồi, ~40 px phía trên nằm khuất sau thân / giáp, chỉ còn ~15 px dưới hông (đoạn vốn
buông giữa hai bắp chân) lòi ra trên yên → "mẩu áo cụt" / "hộp tím dính sau mông" (D08).

Cách làm: dựng ảnh áo choàng RIÊNG cho hàng cưỡi từ chính ảnh rig hướng nghiêng (out/rigsrc/<tên>_side.png, cùng thiết kế,
cùng hoa văn): xoè quạt quanh cổ áo — mép trước (sát lưng) đứng yên, mép sau xoè ra sau tới góc TARGET_DEG so với phương
thẳng đứng, nên vạt dưới phủ lên mông ngựa sau lưng người cưỡi; vạt sau dài thêm tới DROOP (gấu áo trùm xuống mông
ngựa; DROOP giảm dần nếu đáy áo quá CELL_BOTTOM của ô 128 — áo P5 vạt rộng). Độ xoè tăng dần từ cổ áo (R0 → R1 px ảnh gốc)
nên cổ áo / vai giữ nguyên. Không cắt, không vẽ tay: chỉ lấy mẫu lại ảnh gốc (song tuyến trên ảnh nhân trước alpha).
Áo ngắn (P1–P3, gấu ngang hông) xoè thành vạt ngắn sau lưng, không chạm mông ngựa.

Ảnh ra: out/rigsrc/<tên>_side_ride.png, khung rig 896×1200 nới PAD px bên trái (vạt xoè ra sau vượt mép trái khung).
make_spec_cape.py gắn ảnh này làm bộ phận "image" cape_ride (xương cape_ride, con của body → nhún theo người cưỡi), chỉ
hiện ở hàng ride_* (D["role"]["ride_vis"]); các hàng khác giữ nguyên từng điểm ảnh.
"""
import numpy as np
from PIL import Image
from scipy import ndimage as nd

TARGET_DEG = 40.0   # góc mép sau vạt áo so với phương thẳng đứng (đo từ cổ áo, dương = về sau lưng)
DROOP = 0.2         # vạt sau dài thêm (tỉ lệ bán kính, tăng dần từ mép trước 0 tới mép sau DROOP): gấu áo phủ xuống mông ngựa
R0, R1 = 60, 250    # độ xoè tăng dần (smoothstep) từ R0 tới R1 px ảnh gốc tính từ cổ áo
PAD = 400           # nới khung bên trái (px ảnh gốc)
CELL_BOTTOM = 124   # đáy áo cưỡi (ô 1x, khung nghỉ) tối đa: còn chỗ cho viền ngoài, không bị cắt ở mép dưới ô 128


def fan(src, target=TARGET_DEG, droop=DROOP, r0=R0, r1=R1, pad=PAD):
    """src: RGBA uint8 khung rig, mặt nghiêng nhìn sang phải (lưng ở bên trái). Trả (RGBA uint8 nới pad bên trái, info)."""
    a = src[..., 3] > 127
    ys, xs = np.nonzero(a)
    top = ys.min()
    bx = np.nonzero(a[top:top + 40].any(0))[0]
    px, py = (bx.min() + bx.max()) / 2, top + 20            # cổ áo = giữa 40 hàng trên cùng
    sel = (ys - py) > 0.8 * r1                                # góc của vạt áo (bỏ vùng cổ áo)
    th = np.degrees(np.arctan2(-(xs[sel] - px), ys[sel] - py))
    th_f = float(np.percentile(th, 0.5)) - 2                 # mép trước (sát lưng): không dời
    th_b = float(np.percentile(th, 99.5))                    # mép sau
    m = max(1.0, (target - th_f) / (th_b - th_f))
    f = src.astype(np.float64)
    f[..., :3] *= f[..., 3:] / 255
    H, W = src.shape[:2]
    qy, qx = np.mgrid[0:H, 0:W + pad].astype(np.float64)
    qx -= pad
    vx, vy = qx - px, qy - py
    rho = np.hypot(vx, vy)
    the = np.degrees(np.arctan2(-vx, vy))
    w = np.clip((rho - r0) / (r1 - r0), 0, 1)
    w = w * w * (3 - 2 * w)
    meff = 1 + (m - 1) * w
    ths = np.radians(np.where(the > th_f, th_f + (the - th_f) / meff, the))
    t = np.clip((the - th_f) / (target - th_f), 0, 1)
    rho = rho / (1 + droop * t * w)
    sx, sy = px - rho * np.sin(ths), py + rho * np.cos(ths)
    out = np.stack([nd.map_coordinates(f[..., c], [sy, sx], order=1, cval=0) for c in range(4)], -1)
    al = out[..., 3:]
    out[..., :3] = np.where(al > 0.5, out[..., :3] * 255 / np.maximum(al, 1e-6), 0)
    return np.clip(out + 0.5, 0, 255).astype(np.uint8), {"collar": (px, py), "front": th_f, "back": th_b, "spread": m}


def ride_cape(name, fig_h, rigsrc="out/rigsrc"):
    """name = tên lớp hướng nghiêng (cape_x_nam_p6_side), fig_h = chiều cao người ở khung rig (spec FIX[side][0]).
    Ghi <rigsrc>/<name>_ride.png. Trả dict cho spec bộ phận image: image (đường dẫn tuyệt đối), grip (điểm cầm = hàng
    trên cùng ảnh, toạ độ khung rig gốc), ih (chiều cao alpha>127), info."""
    from pathlib import Path
    from ride_hip import RIDE_HIP_Y
    src = np.asarray(Image.open(f"{rigsrc}/{name}.png").convert("RGBA"))
    # gấu áo không chạm đáy ô 128: hông cưỡi (RIDE_HIP_Y) ở y 106 của ô (anims_common.SADDLE), người cao 92 px ô 1x
    # (rig_build.HEIGHT4 / 4) ứng với fig_h px khung rig → giảm DROOP từng nấc tới khi đáy áo ≤ y CELL_BOTTOM của ô
    y_lim = RIDE_HIP_Y + (CELL_BOTTOM - 106) * fig_h / 92
    for k in range(int(round(DROOP / 0.02)), -1, -1):
        img, info = fan(src, droop=k * 0.02)
        if np.nonzero((img[..., 3] > 16).any(1))[0].max() <= y_lim:
            break
    info["droop"] = k * 0.02
    p = Path(rigsrc).resolve() / f"{name}_ride.png"
    Image.fromarray(img, "RGBA").save(p)
    # điểm cầm như rig_build (bộ phận "image", grip_frac 0): gy = hàng alpha>127 trên cùng, gx = trung bình x hàng đó
    iy, ix = np.nonzero(img[..., 3] > 127)
    gy = int(iy.min())
    gx = float(np.nonzero(img[gy, :, 3] > 127)[0].mean())
    return {"image": str(p), "grip": (gx - PAD, float(gy)), "ih": int(iy.max() - iy.min() + 1),
            "info": {k: (tuple(round(float(x), 1) for x in v) if isinstance(v, tuple) else round(float(v), 2))
                     for k, v in info.items()}}
