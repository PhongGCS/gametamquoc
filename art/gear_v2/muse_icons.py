"""muse_icons.py — icon mũ / áo choàng / áo giáp v2 lấy thẳng từ ảnh Muse thô đã dùng để bake lớp mặc (raw/muse/helmet_*, cape_p*)
→ icon khớp đúng màu / kiểu món đang mặc. Mũ: hình nghiêng (giữa); áo choàng: hướng lưng (phải, thấy hoa văn).
Tách nền magenta, 128x128 trong suốt, lề 6 px, căn giữa đáy. Ghi thẳng client/assets/sprites/icon_*.png."""
import numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage
H = Path(__file__).resolve().parent
OUT = H.parents[1] / 'client/assets/sprites'


def key(im):
    a = np.asarray(im.convert('RGB')).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mag = (r > 150) & (b > 150) & (g < 110) & (abs(r - b) < 90)
    alpha = np.where(mag, 0, 255).astype(np.uint8)
    # khử viền hồng: điểm sát nền có sắc tím → kéo về xám tối của nét viền
    edge = ndimage.binary_dilation(mag, iterations=2) & ~mag
    spill = edge & (np.minimum(r, b) - g > 40)
    a[spill] = (a[spill] * 0 + [60, 40, 35])
    return Image.fromarray(np.dstack([a.astype(np.uint8), alpha]), 'RGBA')


def panels(rgba):
    al = np.asarray(rgba)[..., 3] > 0
    # nới theo cỡ ảnh: Muse đôi khi trả ảnh nhỏ (498 px) → khe giữa hai hình chỉ vài px, nới 4 làm dính hình nghiêng với lưng
    lab, n = ndimage.label(ndimage.binary_dilation(al, iterations=max(1, round(4 * al.shape[1] / 1920))))
    objs = ndimage.find_objects(lab)
    sizes = ndimage.sum(al, lab, range(1, n + 1))
    big = sorted([o for o, s in zip(objs, sizes) if s > al.sum() * 0.01], key=lambda o: o[1].start)
    # gom 3 nhóm theo phần ba bề ngang ảnh (tâm từng mảnh); mặt trước áo choàng có thể là 2 dải rời
    W = al.shape[1]
    out = []
    for k in range(3):
        g = [o for o in big if k * W / 3 <= (o[1].start + o[1].stop) / 2 < (k + 1) * W / 3]
        out.append((slice(min(o[0].start for o in g), max(o[0].stop for o in g)),
                    slice(min(o[1].start for o in g), max(o[1].stop for o in g))))
    return out


def icon(src, idx, dst, pad=6, S=128, unpink=False):
    rg = key(Image.open(src))
    if unpink:   # bóng magenta trong cổ / ống tay áo giáp → tối như lòng áo
        a = np.asarray(rg).copy(); r, g, b = (a[..., i].astype(int) for i in range(3))
        m = (abs(r - b) < 45) & (np.minimum(r, b) - g > 40) & (a[..., 3] > 0)
        a[m, :3] = (48, 26, 22); rg = Image.fromarray(a, 'RGBA')
    ps = panels(rg)
    assert len(ps) == 3, (src, len(ps))
    sl = ps[idx]
    c = rg.crop((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
    c.thumbnail((S - 2 * pad, S - 2 * pad), Image.LANCZOS)
    o = Image.new('RGBA', (S, S))
    o.alpha_composite(c, ((S - c.width) // 2, (S - c.height) // 2))
    o.save(dst)


def flip_side_helmets():
    """mũ mà place_helmets.sh đặt với --flip-side (Muse vẽ hướng nghiêng quay TRÁI) → icon cũng lật cho quay phải như mọi mũ khác."""
    import re
    txt = (H / 'place_helmets.sh').read_text()
    return {f'{m[0]}_p{m[1]}' for m in re.findall(r'^\s*([a-z]+)(\d)\)\s*echo "[^"]*--flip-side', txt, re.M)}


def icon_piece(src, idx, dst, pad=6, S=128, flip=False):
    """mũ: chỉ giữ ĐÚNG hình thứ idx (3 khối lớn nhất trái → phải như muse_place.py, mảnh nhỏ gộp vào khối gần nhất) —
    cắt theo khung chữ nhật thì trâm / tua / lông của hình bên cạnh lọt vào icon (ảnh Muse 498 px, các hình sát nhau).
    flip: lật ngang (hình nghiêng Muse quay trái)."""
    rg = key(Image.open(src)); a = np.asarray(rg).copy()
    al = ndimage.binary_opening(a[..., 3] > 0, iterations=1)
    lab, k = ndimage.label(al, structure=np.ones((3, 3))); sz = ndimage.sum(al, lab, range(1, k + 1))
    big = [i + 1 for i in np.argsort(sz)[::-1][:3]]
    cx = {i: np.nonzero(lab == i)[1].mean() for i in big}; big.sort(key=lambda i: cx[i])
    keep = lab == big[idx]
    for i in range(1, k + 1):
        if i not in big and sz[i - 1] >= 30 and int(np.argmin([abs(np.nonzero(lab == i)[1].mean() - cx[b]) for b in big])) == idx:
            keep |= lab == i
    a[..., 3] = np.where(keep, a[..., 3], 0)
    c = Image.fromarray(a, 'RGBA'); c = c.crop(c.getbbox())
    if flip:
        c = c.transpose(Image.FLIP_LEFT_RIGHT)
    c.thumbnail((S - 2 * pad, S - 2 * pad), Image.LANCZOS)
    o = Image.new('RGBA', (S, S))
    o.alpha_composite(c, ((S - c.width) // 2, (S - c.height) // 2))
    o.save(dst)


def icon_acc(src, dst, pad=6, S=128):
    """phụ kiện (muse_acc.sh): bao tay = cả đôi; đai / dây chuyền = mặt trước (mảng trên cùng nếu Muse xếp cột, trái nhất nếu xếp hàng);
    ngọc bội = cả mặt dây."""
    rg = key(Image.open(src))
    al = np.asarray(rg)[..., 3] > 0
    lab, n = ndimage.label(ndimage.binary_dilation(al, iterations=6))
    sizes = ndimage.sum(al, lab, range(1, n + 1))
    objs = [o for o, s in zip(ndimage.find_objects(lab), sizes) if s > al.sum() * 0.03]
    if src.stem.startswith(('belt_', 'neck_')):
        cy = [(o[0].start + o[0].stop) / 2 for o in objs]; cx = [(o[1].start + o[1].stop) / 2 for o in objs]
        vert = np.ptp(cy) > np.ptp(cx)
        o0 = min(objs, key=lambda o: o[0].start if vert else o[1].start)
        objs = [o0]
    y0 = min(o[0].start for o in objs); y1 = max(o[0].stop for o in objs)
    x0 = min(o[1].start for o in objs); x1 = max(o[1].stop for o in objs)
    c = rg.crop((x0, y0, x1, y1))
    c.thumbnail((S - 2 * pad, S - 2 * pad), Image.LANCZOS)
    o = Image.new('RGBA', (S, S))
    o.alpha_composite(c, ((S - c.width) // 2, (S - c.height) // 2))
    o.save(dst)


if __name__ == '__main__':
    import sys
    if 'acc' in sys.argv[1:]:
        for f in sorted((H / 'raw/muse').glob('*.png')):
            if f.stem.startswith(('gloves_', 'belt_', 'neck_p', 'jade_p')):
                icon_acc(f, OUT / f'icon_{f.stem}.png')
        sys.exit(print('ok acc'))
    if 'helmet' in sys.argv[1:]:   # chỉ icon mũ (python muse_icons.py helmet [hệ_pN ...]: chỉ các mũ nêu tên)
        ks = [k for k in sys.argv[2:]] or [f'{c}_p{p}' for c in ('chien', 'cung', 'muu') for p in range(1, 7)]
        fl = flip_side_helmets()
        for k in ks:
            icon_piece(H / f'raw/muse/helmet_{k}.png', 1, OUT / f'icon_helmet_{k}.png', flip=k in fl)
        sys.exit(print('ok helmet', len(ks)))
    # áo giáp sinh lại bằng Muse (muse_armor.sh): icon = mặt trước
    for f in sorted((H / 'raw/muse').glob('armor_*_p*.png')):
        icon(f, 0, OUT / f'icon_{f.stem}.png', unpink=f.stem != 'armor_muu_p6')
    if 'armor' in sys.argv[1:]:
        sys.exit(print('ok armor'))
    fl = flip_side_helmets()
    for p in range(1, 7):
        icon(H / f'raw/muse/cape_p{p}.png', 2, OUT / f'icon_cape_p{p}.png')
        for c in ['chien', 'muu', 'cung']:
            icon_piece(H / f'raw/muse/helmet_{c}_p{p}.png', 1, OUT / f'icon_helmet_{c}_p{p}.png', flip=f'{c}_p{p}' in fl)
    print('ok')
