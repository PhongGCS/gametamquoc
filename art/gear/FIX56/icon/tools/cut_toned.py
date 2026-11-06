"""FIX56/icon/tools/cut_toned.py <phẩm> [hệ...] — icon giáp/mũ P5/P6 cắt lại từ ảnh nguồn ĐÃ CHỈNH TÔNG (0 credit).
Dùng nguyên hàm + toạ độ của gear/P56/icon/tools/cut_armor.py (khung ảnh pro gốc 896×1200), chỉ thay MÀU:
  ảnh toned = <job>/work/rgba/<hệ>_nam_p<n>_down_full.png (giáp + mũ, đã tone, khung rig đã căn — có thể lệch/co so với ảnh pro)
  -> tìm phép co + dời (khớp IoU mặt nạ) đưa ảnh toned về khung ảnh pro, rồi cắt như cũ.
  mặt nạ vật thể + da lấy từ ảnh pro (giữ nguyên dáng cắt), màu lấy từ ảnh toned; P5 KHÔNG `darken` nữa (tone đã đúng).
Ra: FIX56/icon/out/icon_{armor,helmet}_<hệ>_p<n>{,@2x}.png"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

H = Path(__file__).resolve().parents[1]
GEAR = H.parents[1]
sys.path.insert(0, str(GEAR / "P56/icon/tools"))
import cut_armor as ca  # noqa: E402

TONED = {  # (hệ, phẩm) -> ảnh nguồn đã chỉnh tông (đặt lại khi nhánh giáp ghi TONE P5 XONG)
    ("chien", 6): GEAR / "P56/chien/nam_p6/work/rgba/chien_nam_p6_down_full.png",
    ("muu", 6): GEAR / "P56/muu/nam/work/rgba/muu_nam_p6_down_full.png",
    ("cung", 6): GEAR / "P56/cung/work/rgba/cung_nam_p6_down_full.png",
    # P5: ảnh _full do nhánh FIX-<hệ> tách lại sau tone P5 mới (đen trung tính) — dùng khi STATUS ghi TONE P5 XONG <hệ>
    ("chien", 5): GEAR / "P56/chien/nam_p5/work/rgba/chien_nam_p5_down_full.png",
    ("muu", 5): GEAR / "P56/muu/nam/work/rgba/muu_nam_p5_down_full.png",
    ("cung", 5): GEAR / "P56/cung/work/rgba/cung_nam_p5_down_full.png",
}
_orig_load = ca.load


def fit(raw_fg, toned):
    """phép co s + dời (tx, ty): toned(x, y) = raw(s·x + tx, s·y + ty) — tìm theo hộp bao rồi dò IoU."""
    a = toned[..., 3] > 0
    ry, rx = np.nonzero(raw_fg)
    ty_, tx_ = np.nonzero(a)
    s0 = ((np.ptp(ty_) / np.ptp(ry)) + (np.ptp(tx_) / np.ptp(rx))) / 2
    best = (-1, None)
    small = raw_fg[::4, ::4]
    for s in np.arange(s0 - 0.015, s0 + 0.0151, 0.005):
        for dx in range(-8, 9, 2):
            for dy in range(-8, 9, 2):
                tx = tx_.min() - s * rx.min() + dx
                ty = ty_.min() - s * ry.min() + dy
                w = warp(toned, s, tx, ty, raw_fg.shape, 4)[..., 3] > 0
                iou = (w & small).sum() / max(1, (w | small).sum())
                if iou > best[0]:
                    best = (iou, (s, tx, ty))
    return best


def warp(toned, s, tx, ty, shape, step=1):
    """ảnh toned -> khung ảnh pro: điểm pro (x, y) lấy toned(s·x + tx, s·y + ty) (lân cận gần nhất)."""
    yy, xx = np.mgrid[:shape[0]:step, :shape[1]:step]
    Hh, W = yy.shape
    sx = np.round(s * xx + tx).astype(int)
    sy = np.round(s * yy + ty).astype(int)
    ok = (sx >= 0) & (sx < toned.shape[1]) & (sy >= 0) & (sy < toned.shape[0])
    out = np.zeros((Hh, W, 4), np.uint8)
    out[ok] = toned[sy[ok], sx[ok]]
    return out


LOG = []


def load_toned(k, n):
    rgb, fg, skin = _orig_load(k, n)
    toned = np.asarray(Image.open(TONED[(k, n)]).convert("RGBA"))
    if toned.shape[:2] == fg.shape and ((toned[..., 3] > 0) == fg).mean() > 0.995:
        w, info = toned, (1.0, 0, 0, 1.0)
    else:
        iou, (s, tx, ty) = fit(fg, toned)
        w, info = warp(toned, s, tx, ty, fg.shape), (s, tx, ty, iou)
    have = w[..., 3] > 0
    rgb = rgb.copy()
    rgb[have] = w[have, :3]           # màu toned; viền mép không có trong toned giữ màu pro (bị viền 2 px phủ)
    LOG.append(f"{k} p{n}: khớp s={info[0]:.3f} dời=({info[1]:.0f},{info[2]:.0f}) IoU={info[3]:.3f}, phủ {have[fg].mean()*100:.1f}% vật thể")
    return rgb, fg, skin


ca.load = load_toned


def main(n, ks):
    for k in ks:
        for slot, fn in (("armor", ca.armor), ("helmet", ca.helmet)):
            obj = ca.cm.despill(fn(k, n))
            cell = ca.add_outer_outline(ca.cm.place(obj, 128, 112), 2)
            c2, c1 = ca.cm.finish(cell, 64)
            name = f"icon_{slot}_{k}_p{n}"
            Image.fromarray(c2, "RGBA").save(H / "out" / f"{name}@2x.png")
            Image.fromarray(c1, "RGBA").save(H / "out" / f"{name}.png")
    print(*sorted(set(LOG)), sep="\n")


if __name__ == "__main__":
    n = int(sys.argv[1])
    main(n, sys.argv[2:] or ["chien", "muu", "cung"])
