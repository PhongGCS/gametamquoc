#!/usr/bin/env python3
"""spear_p6_head.py — thương P6: mũi + chắn vàng quá to (to hơn thân người, lấn át nhân vật ở mọi tư thế).
Thu nhỏ CỤM ĐẦU (lưỡi + chắn vàng + nút / dải lụa đỏ + lấp lánh) theo hệ số F quanh mũi giáo, kéo dài cán bạc
cho tổng chiều dài giữ nguyên, chuôi vàng giữ nguyên chỗ → cùng trục cán cũ nên điểm cầm (grip trong sprites.json)
không đổi. Giữ nguyên hình vẽ / màu (chỉ co giãn, không vẽ lại).

  python3 spear_p6_head.py [F=0.70]
Vào: out/weapon/thuong_p6_orig.png (bản gốc; lần đầu tự sao từ out/weapon/thuong_p6.png)
Ra:  out/weapon/thuong_p6.png (nguồn mới), client/assets/sprites/weapon_thuong_p6.png (80×112, dựng thẳng từ nguồn
     mới bằng phép khớp weapon_fit.json như recut_weapons.py), client/assets/sprites/icon_weapon_thuong_p6.png
     (128, lề 6 — cùng cách cắt icon vũ khí cũ). Chạy từ art/gear_v2. Cần Pillow, numpy, scipy."""
import json, os, shutil, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import recut_weapons as rw

HERE = os.path.dirname(os.path.abspath(__file__))
F = float(sys.argv[1]) if len(sys.argv) > 1 else 0.70
ORIG = os.path.join(HERE, 'out/weapon/thuong_p6_orig.png')
SRC = os.path.join(HERE, 'out/weapon/thuong_p6.png')
if not os.path.exists(ORIG):
    shutil.copy(SRC, ORIG)
LC, VB = 284, 378   # theo trục (px nguồn, tính từ mũi): đáy vòng vàng dưới nút lụa / đầu chuôi vàng


def warp(img, X, Y):
    """lấy mẫu song tuyến; img alpha thẳng → kết quả tiền nhân alpha"""
    pre = img.copy(); pre[..., :3] *= pre[..., 3:4]
    return np.stack([nd.map_coordinates(pre[..., k], [Y, X], order=1, cval=0) for k in range(4)], -1)


def unpre(o):
    a = o[..., 3:4]
    return np.concatenate([np.where(a > 1e-4, o[..., :3] / np.maximum(a, 1e-4), 0), a], -1)


S = np.asarray(Image.open(ORIG).convert('RGBA')).astype(np.float32) / 255
H0, W0 = S.shape[:2]
ys, xs = np.nonzero(S[..., 3] > 0.5)
i = np.argmax(xs - ys); T = np.array([xs[i], ys[i]], float)      # mũi giáo (trên-phải)
j = np.argmax(ys - xs); Bt = np.array([xs[j], ys[j]], float)     # đầu chuôi (dưới-trái)
L = np.linalg.norm(Bt - T); d = (Bt - T) / L; n = np.array([-d[1], d[0]])
U0, U1, V0, V1 = -200, 200, -12, int(L) + 12
us, vs = np.meshgrid(np.arange(U0, U1 + 1, dtype=np.float32), np.arange(V0, V1 + 1, dtype=np.float32))
A = warp(S, T[0] + us * n[0] + vs * d[0], T[1] + us * n[1] + vs * d[1])   # khung trục: cột u (ngang), hàng v (dọc cán)
al = A[..., 3]; rgb = unpre(A)[..., :3]; r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
V, Ua = vs, np.abs(us)
red = (al > 0.3) & (r > 0.25) & (g < 0.33 * r) & (b < 0.5 * r)
sil = (al > 0.3) & (rgb.max(-1) - rgb.min(-1) < 0.12) & (r > 0.55)        # bạc
gold = (al > 0.3) & (g > 0.4 * r) & (b < 0.75 * g) & ~sil
core = (V >= LC) & (Ua <= 16)                                              # lõi cán: nét viền cán sát lụa không phải lụa
rib = nd.binary_dilation(red, iterations=4) & (al > 0.02) & ~sil & ~gold & ~core | red
lab, k = nd.label(rib, structure=np.ones((3, 3)))
rib = np.isin(lab, 1 + np.nonzero(nd.sum(rib, lab, range(1, k + 1)) >= 150)[0])   # bỏ chấm nâu đỏ lẻ trong chuôi
corr = (V >= LC) & (V < VB) & (Ua <= 22)                                   # cán (+ viền mờ) → dựng lại
lab, k = nd.label((V >= VB - 4) & (Ua <= 24) & (al > 0.02) & ~rib)
butt = (lab == lab[VB + 20 - V0, -U0]) & (lab > 0)                                     # chuôi = mảng liền chứa trục
head = (V < LC) | rib | ((al > 0) & ~corr & (V < VB - 4))
# cán mới: dải sạch v 300..372 (không lụa) kéo dài từ dưới chắn mới tới chuôi
band = A[300 - V0:373 - V0].copy(); band[:, np.abs(np.arange(U0, U1 + 1)) > 17] = 0
top, bot = int(np.floor(F * LC - 10)), VB + 6
sh = np.stack([np.asarray(Image.fromarray(band[..., c]).resize((band.shape[1], bot - top), Image.BILINEAR)) for c in range(4)], -1)
B = np.zeros_like(A); B[top - V0:bot - V0] = sh
Bm = A * butt[..., None]; B = Bm + B * (1 - Bm[..., 3:4])                 # chuôi đè cán
Hd = unpre(A * head[..., None])
Hs = warp(Hd, us / F - U0, vs / F - V0)                                    # cụm đầu co F quanh mũi (u=0, v=0)
B = Hs + B * (1 - Hs[..., 3:4])                                            # đầu + lụa đè cán
Y, X = np.mgrid[0:H0, 0:W0].astype(np.float32)
O = unpre(warp(unpre(B), (X - T[0]) * n[0] + (Y - T[1]) * n[1] - U0, (X - T[0]) * d[0] + (Y - T[1]) * d[1] - V0))
out = (np.clip(O, 0, 1) * 255 + .5).astype(np.uint8); out[out[..., 3] < 4] = 0
Image.fromarray(out, 'RGBA').save(SRC)
# sprite 80×112: dựng thẳng từ nguồn mới bằng phép khớp cũ (cùng trục → grip giữ nguyên)
prm = json.load(open(rw.FIT))['thuong_p6']['prm']
spr = rw.render(rw.load(SRC), prm, rw.NEW_W, rw.H, rw.PAD)
spr = (np.clip(spr, 0, 1) * 255 + 0.5).astype(np.uint8); spr[spr[..., 3] < 8] = 0
Image.fromarray(spr, 'RGBA').save(os.path.join(rw.SPR, 'weapon_thuong_p6.png'))
# icon 128: cắt khít + lề 6, căn giữa (như icon vũ khí cũ)
im = Image.open(SRC).convert('RGBA'); c = im.crop(im.getbbox()); c.thumbnail((116, 116), Image.LANCZOS)
ic = Image.new('RGBA', (128, 128)); ic.alpha_composite(c, ((128 - c.width) // 2, (128 - c.height) // 2))
ic.save(os.path.join(rw.SPR, 'icon_weapon_thuong_p6.png'))
print('ok F=%.2f' % F)
