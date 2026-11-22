"""hair_tone.py: chuẩn hoá tông xám các kiểu tóc v2 → cùng một màu tóc (gear_draw.gd HAIR_COLORS, nhân modulate) ra cùng
độ sáng / sắc ở mọi kiểu, và không cháy trắng khi hệ số > 1 (bạc, vàng kim).

Vì sao: muse_place.py --grey chỉ kéo TRUNG VỊ độ sáng về 0.53, mà tranh tóc là vài mảng tông phẳng (viền / bóng / nền / ánh)
→ trung vị rơi vào một mảng, trung bình lệch 0.41–0.58, đỉnh sáng lệch 0.68–0.85: búi lệch nền sáng 0.78 × bạc 1.35 cháy
trắng 26%, búi mái bằng nền 0.53 thì bạc thành xám giữa.

Cách làm: mỗi kiểu MỘT đường cong (gộp 3 hướng → 3 hướng cùng tông), trên độ sáng L (= kênh xám trước sắc ấm (1.03, 1.0, 0.95)
mà muse_place --grey nhân vào; sắc đó giữ nguyên):
    y = HI · (x / x_hi)^γ          x ≤ x_hi   x_hi = phân vị P_HI của L (điểm ảnh alpha > 127, 3 hướng)
    y = HI + (HMAX − HI)·tanh(...)  x > x_hi   nén mềm, liền mạch bậc 1, tiệm cận HMAX
γ dò (chia đôi) cho trung bình L = MEAN (char_select.gd tô ô màu = 0.54 × HAIR_COLORS). Đơn điệu, trơn → giữ thứ tự sáng
tối / nét sợi; L = 0 (nét viền đen) giữ đen. Chỉ đổi RGB, alpha giữ nguyên.

Nguồn: out/norm_pretone/hair2_<g>_full_<kiểu>_<dir>.png (bản trước chuẩn hoá; lần chạy đầu tự chép từ out/norm/ — chạy lại
không chồng đường cong). Đặt lại tóc (place_hair.sh): out/norm khác kết quả chuẩn hoá của bản gốc đang giữ → tự lấy làm gốc mới.
make_nape.py đo ngưỡng nét viền LINE trên bản gốc này (ngưỡng đặt theo tông gốc) → tóc gáy giữ đúng hình như trước chuẩn hoá.
Ghi: out/norm/hair2_<g>_full_<kiểu>_<dir>.png. Tiếp theo: make_nape.py <kiểu> (tóc gáy lấy từ tóc full đã chuẩn hoá), rồi
bake: ride_rows.py --full --replace --install hair2_<g>_full_<kiểu> hair2_<g>_nape_<kiểu> …

Dùng: python hair_tone.py [--dry] [kiểu...]   (mặc định 6 kiểu đang dùng, vd nam_bui_lech)
"""
import os
import shutil
import sys

import numpy as np
from PIL import Image

MEAN, HI, HMAX, P_HI = 0.54, 0.70, 0.74, 99.0
TINT = np.array([1.03, 1.0, 0.95])          # = muse_place.py --grey
SRC, DST = 'out/norm_pretone', 'out/norm'
STY = ['nam_bui_lech', 'nam_duoi_ngua', 'nam_ngan_roi', 'nu_bui_tram', 'nu_bui_mai_bang', 'nu_buoc_nua']
DIRS = ('down', 'side', 'up')


def lum(rgb):
    """độ sáng trước sắc ấm: trung bình 3 kênh đã chia TINT (ít nhiễu làm tròn hơn lấy riêng kênh G)."""
    return (rgb / TINT).mean(-1)


def curve(x, x_hi, g):
    x = np.asarray(x, float)
    lo = HI * np.power(np.clip(x, 0, None) / x_hi, g)
    slope = HI * g / x_hi                     # đạo hàm tại x_hi → nối trơn
    k = HMAX - HI
    hi = HI + k * np.tanh((x - x_hi) * slope / k)
    return np.where(x <= x_hi, lo, hi)


def fit(L):
    x_hi = float(np.percentile(L, P_HI))
    a, b = 0.2, 4.0                            # γ lớn → tối hơn: trung bình giảm đơn điệu theo γ
    for _ in range(60):
        m = (a + b) / 2
        if curve(L, x_hi, m).mean() > MEAN:
            a = m
        else:
            b = m
    return x_hi, (a + b) / 2


def main():
    args = sys.argv[1:]
    dry = '--dry' in args
    sty = [s for s in args if not s.startswith('--')] or STY
    os.makedirs(SRC, exist_ok=True)
    for s in sty:
        g, st = s.split('_', 1)
        names = [f'hair2_{g}_full_{st}_{d}.png' for d in DIRS]
        for n in names:
            if not os.path.exists(f'{SRC}/{n}'):
                shutil.copy2(f'{DST}/{n}', f'{SRC}/{n}')
        x_hi, gam, ims, outs = tone(names)
        # out/norm khác kết quả chuẩn hoá từ bản gốc đang giữ → tóc vừa đặt lại (place_hair.sh): lấy nó làm gốc mới
        fresh = [n for n, o in zip(names, outs) if not np.array_equal(o, np.asarray(Image.open(f'{DST}/{n}').convert('RGBA')))]
        if fresh and not dry:
            for n in fresh:
                shutil.copy2(f'{DST}/{n}', f'{SRC}/{n}')
            print(f'{s}: gốc mới từ out/norm: {fresh}')
            x_hi, gam, ims, outs = tone(names)
        L = np.concatenate([lum(im[..., :3][im[..., 3] > 127] / 255) for im in ims])
        y = curve(L, x_hi, gam)
        print(f'{s:16s} x_hi={x_hi:.3f} γ={gam:.3f}  mean {L.mean():.3f}→{y.mean():.3f}  '
              f'p50 {np.median(L):.3f}→{np.median(y):.3f}  max {L.max():.3f}→{y.max():.3f}')
        if dry:
            continue
        for n, out in zip(names, outs):
            Image.fromarray(out).save(f'{DST}/{n}')


def tone(names):
    """một đường cong cho cả 3 hướng của kiểu: (x_hi, γ, ảnh gốc float, ảnh đã chuẩn hoá uint8)."""
    ims = [np.asarray(Image.open(f'{SRC}/{n}').convert('RGBA')).astype(float) for n in names]
    x_hi, gam = fit(np.concatenate([lum(im[..., :3][im[..., 3] > 127] / 255) for im in ims]))
    outs = []
    for im in ims:
        out = im.copy()
        out[..., :3] = np.clip(curve(lum(im[..., :3] / 255), x_hi, gam)[..., None] * TINT * 255, 0, 255).round()
        outs.append(out.astype(np.uint8))
    return x_hi, gam, ims, outs


if __name__ == '__main__':
    main()
