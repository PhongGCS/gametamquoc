"""
gear/tools/hat_v2.py — mũ đợt 2 (nhận diện hệ ở phẩm cao): từ lưới GPT Image (mỗi hàng 1 mũ, 3 cột thẳng / nghiêng / sau)
dựng sheet mũ 6×9 khung (128 px) cho game, KHÔNG cần rig:

  uv run --with pillow --with numpy python art/gear/tools/hat_v2.py [out_dir]

0. Mặt: khoét "cửa sổ mặt" (da mặt dưới trán) khỏi mũ hướng thẳng / nghiêng.
1. Tách mũ trong từng ô lưới (xoá nền magenta, giữ mọi mảng > 6% mảng lớn nhất), cột nghiêng lật ngang (GPT vẽ quay trái).
2. Vành mũ: bề rộng = đoạn alpha liền ở bách phân vị 90 của nửa dưới mũ; hàng vành = hàng thấp nhất đạt 90% bề rộng đó
   (bỏ qua nét cong đáy, tua / dải / vạt cổ thòng xuống).
   Co để vành rộng = bề ngang đầu × RIM_K; đặt giữa vành ở giữa đầu, đáy vành ở đường cắt trán của sheet giáp + RIM_DY.
3. Mỗi khung: đo phép quay + dời của đầu (lớp tóc hair_<hệ>_<giới>) so với khung idle#0 (dò góc theo IoU),
   áp cùng phép đó cho mũ. Khung = tóc (bỏ phần trên vành, khỏi lòi búi) + mũ → đầu không bao giờ cụt, nữ lộ đuôi tóc.
Ra helm_<hệ>_p<n>_<dir>.png (nam) và helm_<hệ>_p<n>_nu_<dir>.png (nữ) — CHỈ mũ (chuẩn ghép lớp 2026-11-13:
thân đầu trọc, đội mũ thì không vẽ lớp tóc). Soát từng bộ: art/gear/tools/hat_review.py.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
SPR = ROOT / "client/assets/sprites"
RAW = ROOT / "art/gear/source/raw"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else SPR
CELL = 128
DIRS = ["down", "side", "up"]
# lưới → phẩm của từng hàng (None = bỏ hàng đó, đã có lưới mới hơn), lật cột nghiêng (GPT vẽ quay trái)
GRIDS = {"chien": [("hat_chien_v2.png", [None, 3, None, 5, None], True), ("hat_chien_p12_v3.png", [1, 2], False),
                   ("hat_fix5_v1.png", [None, 4, 6, None, None], False)],
         "muu": [("hat_muu_v2.png", [None, 4, 5, 6], True), ("hat_muu_p12_v3.png", [1, 2], False),
                 ("hat_fix5_v1.png", [3, None, None, None, None], False)],
         "cung": [("hat_cung_v2.png", [None, None, 5, None], True), ("hat_cung_p12_v3.png", [1, 2], False),
                  ("hat_cung_p3_v3.png", [3], True),  # mũ da ôm sọ thay mũ loe
                  ("hat_fix5_v1.png", [None, None, None, 4, 6], False)]}
# hat_fix5_v1 (2026-11-13): vẽ lại sâu, ôm kín sọ chuẩn — Mưu P3, Chiến P4/P6, Xạ Thủ P4/P6 (nhìn nghiêng quay phải)
def NEWG(fn):
    """lưới vẽ theo đầu trọc chuẩn (bỏ lòng mũ, cửa sổ mặt gồm mắt, tóc dưới vành không lấn mặt)."""
    return any(k in fn for k in ("p12", "fix5", "p3_v3"))


RIM_K = {"down": 1.06}
VIEW_K = {"down": 1.0, "side": 1.0, "up": 1.0}
RIM_DY = {"down": 3, "side": 3, "up": 3}
# chỉnh tay từng mũ (AD xem bảng review): (hệ, phẩm) → (tỉ lệ thêm, dời x hướng nghiêng, dời y)
TWEAK = {("cung", 1): (0.9, 0, 0), ("cung", 5): (0.8, 0, 2), ("chien", 4): (1.0, 0, 12), ("cung", 3): (1.0, 0, 4), ("chien", 5): (1.0, 0, 3)}  # Chiến P4: vành dò nhầm mép che má → hạ 12; Xạ Thủ P3 hạ 4; Chiến P5 hạ 3 (AD: thấp như P6)
# chỉnh riêng TỪNG BỘ (soát bằng art/gear/tools/hat_review.py): (hệ, phẩm, giới, hướng) → (tỉ lệ thêm, dời x, dời y)
# dời x hướng nghiêng: + = về phía mặt; dời y: + = xuống; [tỉ lệ dọc] (mặc định 1). Áp sau TWEAK của (hệ, phẩm).
FIT = {
    ("muu", 6, "nam", "side"): (1.3, 0, 0), ("muu", 6, "nu", "side"): (1.3, 0, 0),  # mũ sen nghiêng quá nhỏ so với thẳng
    ("chien", 1, "nu", "side"): (1.0, 0, -2), ("chien", 2, "nu", "side"): (1.0, 0, -2),
}
# nghiêng: bề ngang thân mũ = bề ngang đầu CHÍNH GIỚI ĐÓ ở đường trán (gáy → trán) × SIDE_COVER;
# chiều cao trên vành ≤ chiều cao hướng thẳng × SIDE_H_MAX (nón / chóp không vổng cao hơn khi quay nghiêng)
SIDE_COVER = 0.9
SIDE_H_MAX = 1.08
ONLY = set(filter(None, __import__("os").environ.get("ONLY", "").split(",")))  # ONLY=cung → chỉ dựng hệ đó
TOP_PAD = 4  # đỉnh mũ (cả lông vũ) cách mép trên ô ≥ TOP_PAD px ở khung idle#0 — chừa nhịp nhún, không cụt
SKULL_OK = 3  # số điểm sọ trọc được phép lộ phía trên vành (mép khử răng cưa)
NAPE_HAIR = __import__("os").environ.get("NAPE_HAIR", "1") == "1"  # giữ tóc gáy DƯỚI vành (AD: "hiện tóc che cũng được"); 0 = ẩn hẳn
BROW = 5  # cửa sổ mặt: bỏ điểm ảnh mũ trên da mặt từ đường cắt trán + BROW trở xuống (lòng mũ / hàm rồng không che mắt)


def key(im):
    a = np.asarray(im.convert("RGBA")).copy()
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    bg = (r > 170) & (b > 170) & (g < 120) & (abs(r - b) < 80)
    a[bg, 3] = 0
    fringe = (a[..., 3] > 0) & (r > 140) & (b > 110) & (g < r - 50) & ~(b > r + 25)
    a[fringe, :3] = (59, 36, 22)
    return a


def components(mask):
    from collections import deque
    h, w = mask.shape
    lab = np.zeros((h, w), np.int32)
    n = 0
    sizes = []
    for y in range(h):
        for x in range(w):
            if mask[y, x] and not lab[y, x]:
                n += 1
                q = deque([(y, x)])
                lab[y, x] = n
                c = 0
                while q:
                    cy, cx = q.popleft()
                    c += 1
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        yy, xx = cy + dy, cx + dx
                        if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not lab[yy, xx]:
                            lab[yy, xx] = n
                            q.append((yy, xx))
                sizes.append(c)
    return lab, sizes


def cut_hat(a, keep_frac=0.06):
    """RGBA ô lưới (đã xoá nền) → cắt sát, giữ mảng chính + mảng phụ ≥ keep_frac mảng chính."""
    small = a[::4, ::4, 3] > 0
    lab, sizes = components(small)
    if not sizes:
        return None
    big = max(sizes)
    # mảnh phụ chạm mép ô = phần của ô bên cạnh lấn sang (sừng / lông của hình kế bên) → bỏ
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s == big or (s >= big * keep_frac and (i + 1) not in edge)])
    keep = np.kron(keep, np.ones((4, 4), bool))[: a.shape[0], : a.shape[1]]
    a = a.copy()
    a[~keep, 3] = 0
    ys, xs = np.nonzero(a[..., 3] > 0)
    return a[ys.min(): ys.max() + 1, xs.min(): xs.max() + 1]


def rim(a):
    """(hàng vành, x giữa vành, bề rộng vành) theo đoạn alpha liền dài nhất mỗi hàng."""
    m = a[..., 3] > 0
    runs = []
    for row in m:
        best, cur, bs, s = 0, 0, 0, 0
        for x, v in enumerate(row):
            if v:
                if cur == 0:
                    s = x
                cur += 1
                if cur > best:
                    best, bs = cur, s
            else:
                cur = 0
        runs.append((best, bs))
    lower = sorted(r[0] for r in runs[len(runs) // 2:])
    rw = lower[int(len(lower) * 0.9)] if lower else max(r[0] for r in runs)
    for y in range(len(runs) - 1, -1, -1):
        if runs[y][0] >= rw * 0.9:
            return y, runs[y][1] + runs[y][0] / 2, runs[y][0]
    return len(runs) - 1, a.shape[1] / 2, a.shape[1]


def row_run(a, y):
    """(x đầu, bề dài) đoạn alpha liền dài nhất quanh hàng y (±6 hàng)."""
    m = a[..., 3] > 0
    best = (0, 0)
    for yy in range(max(0, y - 6), min(a.shape[0], y + 7)):
        cur, s0 = 0, 0
        for x, v in enumerate(m[yy]):
            if v:
                if cur == 0:
                    s0 = x
                cur += 1
                if cur > best[1]:
                    best = (s0, cur)
            else:
                cur = 0
    return best


def back_of_head(cls, cut):
    """x gáy (mép trái lớp tóc nam, hướng nghiêng nhìn sang phải) quanh đường trán — nữ có đuôi tóc nên đo trên nam."""
    hair = frame(np.asarray(Image.open(SPR / f"hair_{cls}_nam_side.png").convert("RGBA")), 0, 0)[..., 3] > 40
    xs = [np.argmax(hair[y]) for y in range(max(0, cut - 8), cut + 1) if hair[y].any()]
    return int(np.median(xs)) if xs else None


def row_centre(a, y):
    """x giữa đoạn alpha liền dài nhất quanh hàng y (±6 hàng) — giữa vòm mũ, bỏ tua / lông vũ hai bên."""
    m = a[..., 3] > 0
    best = (0, a.shape[1] / 2)
    for yy in range(max(0, y - 6), min(a.shape[0], y + 7)):
        cur, s0 = 0, 0
        for x, v in enumerate(m[yy]):
            if v:
                if cur == 0:
                    s0 = x
                cur += 1
                if cur > best[0]:
                    best = (cur, s0 + cur / 2)
            else:
                cur = 0
    return best[1]


def frame(sheet, r, c):
    return sheet[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL]


def head_metrics(cls, g, d):
    hair = np.asarray(Image.open(SPR / f"hair_{cls}_{g}_{d}.png").convert("RGBA"))
    f0 = frame(hair, 0, 0)
    ys, xs = np.nonzero(f0[..., 3] > 40)
    top, x0, x1 = ys.min(), xs.min(), xs.max()
    cx = (x0 + x1) / 2
    # thân P1 đầu TRỌC + lớp tóc = dáng gốc; đường trán = mép trên da mặt − 2 (đo trên thân trọc sẽ ra đỉnh sọ)
    arm = Image.fromarray(frame(np.asarray(Image.open(SPR / f"hero_{cls}_{g}_p1_{d}.png").convert("RGBA")), 0, 0))
    arm.alpha_composite(Image.fromarray(np.ascontiguousarray(f0)))
    arm = np.asarray(arm)
    # tâm theo SỌ TRỌC (thân P1, 10 hàng đầu), không theo khung lớp tóc (đuôi ngựa / búi kéo lệch tâm)
    body = frame(np.asarray(Image.open(SPR / f"hero_{cls}_{g}_p1_{d}.png").convert("RGBA")), 0, 0)[..., 3] > 40
    bt = int(np.nonzero(body.any(1))[0][0])
    cx = float(np.nonzero(body[bt:bt + 10])[1].mean())
    a = arm.astype(int)
    skin = (a[..., 3] > 200) & (a[..., 0] > 170) & (a[..., 1] > 105) & (a[..., 2] > 60) & (a[..., 0] > a[..., 1]) & (a[..., 1] > a[..., 2])
    # đường trán = lông mày − 2, đo trên MẶT TRỌC (thân P1): hàng đầu tiên có ≥ 3 điểm không-da kẹp giữa da mặt.
    # Không đo chân tóc (tóc rẽ ngôi / mái làm trán nữ "cao" hơn → mũ bị đẩy lên, trông to hơn).
    bb = frame(np.asarray(Image.open(SPR / f"hero_{cls}_{g}_p1_{d}.png").convert("RGBA")), 0, 0).astype(int)
    bal = bb[..., 3] > 0
    bskin = bal & (bb[..., 0] > 170) & (bb[..., 1] > 105) & (bb[..., 2] > 60) & (bb[..., 0] > bb[..., 1]) & (bb[..., 1] > bb[..., 2])
    brow = None
    for y in range(bt + 8, bt + 40):
        xs_ = np.nonzero(bskin[y])[0]
        if len(xs_) >= 6 and (bal[y, xs_[0]:xs_[-1] + 1] & ~bskin[y, xs_[0]:xs_[-1] + 1]).sum() >= 3:
            brow = y
            break
    if d == "down":  # nhìn thẳng: chính diện là MẶT — tâm mũ = tâm hai mắt (đầu vẽ hơi quay → mặt lệch khỏi tâm sọ 1–2 px)
        ex = []
        for y in range(bt + 14, bt + 26):
            xs_ = np.nonzero(bskin[y])[0]
            if len(xs_) >= 6:
                ex += list(np.nonzero(bal[y, xs_[0]:xs_[-1] + 1] & ~bskin[y, xs_[0]:xs_[-1] + 1])[0] + xs_[0])
        if ex:
            cx = float(np.mean(ex))
    col = skin[:, int(cx) - 6:int(cx) + 7].any(axis=1)
    if d != "up" and brow is not None:
        cut = brow - 2
    elif d != "up" and col.any():
        cut = int(np.argmax(col)) - 2
    else:
        col = (arm[..., 3] > 40)[:, int(cx) - 4:int(cx) + 5].any(axis=1)
        cut = int(np.argmax(col)) if col.any() and d != "up" else None
    return hair, bt, x1 - x0 + 1, cx, cut  # đỉnh = đỉnh SỌ TRỌC (hướng sau suy đường trán từ đây)


def skull_w(cls, g, d):
    """bề ngang SỌ TRỌC (thân P1 đầu trọc, hàng rộng nhất từ đỉnh tới trán) — mũ đội lên sọ, không lên tóc."""
    b = frame(np.asarray(Image.open(SPR / f"hero_{cls}_{g}_p1_{d}.png").convert("RGBA")), 0, 0)[..., 3] > 40
    t = int(np.nonzero(b.any(1))[0][0])
    cut = head_metrics(cls, g, d)[4] or t + 16
    return max(int(b[y].sum()) for y in range(t, cut))


def face_window(cls, g, d, y0, eyes=False):
    """Vùng da mặt (khung idle#0: thân P1 + lớp tóc — da còn lộ khi có tóc, KHÔNG tính da đầu trọc) từ hàng y0, nở 1 px."""
    arm = Image.fromarray(frame(np.asarray(Image.open(SPR / f"hero_{cls}_{g}_p1_{d}.png").convert("RGBA")), 0, 0))
    hair = frame(np.asarray(Image.open(SPR / f"hair_{cls}_{g}_{d}.png").convert("RGBA")), 0, 0)
    arm.alpha_composite(Image.fromarray(np.ascontiguousarray(hair)))
    a = np.asarray(arm).astype(int)
    r, gg, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    skin = (al > 200) & (r > 170) & (gg > 105) & (b > 60) & (r > gg) & (gg > b)
    skin[:y0] = False
    if eyes:  # mắt / lông mày nằm giữa da (khe ≤ 7 px theo hàng) cũng là mặt — vành không được che mắt
        for y in range(y0, skin.shape[0]):
            xs = np.where(skin[y])[0]
            for x0_, x1_ in zip(xs[:-1], xs[1:]):
                if 1 < x1_ - x0_ <= 8:
                    skin[y, x0_:x1_] = True
    grow = skin.copy()
    grow[1:] |= skin[:-1]
    grow[:-1] |= skin[1:]
    grow[:, 1:] |= skin[:, :-1]
    grow[:, :-1] |= skin[:, 1:]
    grow[:y0] = False
    return grow


def rot_mask(m, ang, c):
    return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).rotate(ang, resample=Image.NEAREST, center=c)) > 127


def register(ref, cur):
    """phép (góc, dx, dy) đưa đầu khung idle#0 → khung hiện tại (quay quanh trọng tâm rồi dời trọng tâm)."""
    if cur.sum() < 20:
        return 0.0, 0.0, 0.0
    ry, rx = np.nonzero(ref)
    cy, cx = np.nonzero(cur)
    c0 = (rx.mean(), ry.mean())
    d = (cx.mean() - c0[0], cy.mean() - c0[1])

    def score(ang):
        rm = rot_mask(ref, ang, c0)
        sh = np.roll(np.roll(rm, int(round(d[1])), 0), int(round(d[0])), 1)
        inter = (sh & cur).sum()
        return inter / max(1, (sh | cur).sum())
    best = max(range(-120, 121, 4), key=score)
    best = max([best + k * 0.5 for k in range(-8, 9)], key=score)
    return best, d[0], d[1]


def place(img, ang, c0, d):
    im = Image.fromarray(img).rotate(ang, resample=Image.BILINEAR, center=c0, translate=(d[0], d[1]))
    a = np.asarray(im).copy()
    a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    return a


def place_fit(img, ang, c0, d, pad=64):
    """như place nhưng trên nền rộng: khung nào mũ chìa ra ngoài ô 128 (nhún khi niệm phép, nằm ngang khi ngã)
    thì co riêng khung đó quanh tâm đầu tới khi lọt hẳn trong ô (không cụt mũ)."""
    n = img.shape[0] + 2 * pad
    big = np.zeros((n, n, 4), np.uint8)
    big[pad:pad + img.shape[0], pad:pad + img.shape[1]] = img
    c = (c0[0] + pad, c0[1] + pad)
    base = np.asarray(Image.fromarray(big).rotate(ang, resample=Image.BILINEAR, center=c, translate=(d[0], d[1])))
    anc = (c[0] + d[0], c[1] + d[1])  # tâm đầu ở khung này
    k = 1.0
    while True:
        if k < 1.0:
            inv = 1.0 / k
            im = Image.fromarray(base).transform((n, n), Image.AFFINE,
                                                 (inv, 0, anc[0] - anc[0] * inv, 0, inv, anc[1] - anc[1] * inv), resample=Image.BILINEAR)
            a = np.asarray(im).copy()
        else:
            a = base.copy()
        a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
        m = a[..., 3] > 0
        inside = m[pad + 1:pad + CELL - 1, pad + 1:pad + CELL - 1].sum()
        if m.sum() - inside == 0 or k <= 0.6:
            return a[pad:pad + CELL, pad:pad + CELL].copy()
        k -= 0.02


def despeck(a, minpx=15):
    """bỏ mảnh rời nhỏ (< minpx điểm) không dính khối mũ — chấm vụn khi co / quay."""
    from scipy import ndimage
    m = a[..., 3] > 0
    lab, n = ndimage.label(m, np.ones((3, 3)))
    if n > 1:
        sz = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        for j, z in enumerate(sz):
            if z < minpx:
                a[lab == j + 1, 3] = 0
    return a


# tắt tóc gáy dưới vành cho bộ đuôi tóc thò ra sau mũ trông rối (AD 2026-11-13)
NO_NAPE = {("chien", 1, "nu", "side"), ("chien", 2, "nu", "side")}


def strip_lining(a, d):
    """bỏ lòng mũ tối (mặt dưới / miệng mũ GPT vẽ) dưới vành: mỗi cột giữa, từ đáy alpha đi lên, bỏ điểm tối
    tới khi gặp vành sáng; điểm đáy mới tô nét viền. Hướng thẳng: 80% giữa; nghiêng: nửa phía mặt (phải)."""
    a = a.copy()
    al = a[..., 3] > 0
    if not al.any():
        return a
    lum = a[..., :3].astype(float) @ [0.3, 0.59, 0.11]
    ref = np.median(lum[al])
    xs = np.where(al.any(0))[0]
    x0, x1 = xs[0], xs[-1]
    w = x1 - x0
    lo, hi = (x0 + int(w * 0.1), x1 - int(w * 0.1)) if d == "down" else (x0 + int(w * 0.5), x1 - int(w * 0.05))
    bot = {}
    for x in range(lo, hi + 1):
        ys = np.where(al[:, x])[0]
        if not len(ys):
            continue
        y = ys[-1]
        n = 0
        while y > ys[0] and al[y, x] and lum[y, x] < ref * 0.75 and n < a.shape[0] // 6:
            y -= 1
            n += 1
        bot[x] = y
    if not bot:
        return a
    # đáy mới làm mượt theo trung vị 5 cột (khỏi răng cưa / chấm đen lẻ dưới vành), rồi tô nét viền đáy
    xs_ = sorted(bot)
    for x in xs_:
        win = [bot[k] for k in range(x - 2, x + 3) if k in bot]
        yb = int(np.median(win))
        col = np.where(al[:, x])[0]
        a[yb + 1:, x, 3] = 0
        if yb >= col[0]:
            a[yb, x, :3] = (59, 36, 22)
            a[yb, x, 3] = 255
    return a


def strip_inner_front(a):
    """nhìn thẳng: bỏ LÒNG MŨ (mặt trong vành sau / lớp lót) lộ dưới vành trước — đội lên thì trán che, không thấy được.
    Bảng màu lòng mũ = điểm ở 10% đáy, 50% giữa (bỏ nét viền), gom 4 màu; mỗi cột giữa đi từ đáy lên, bỏ điểm gần bảng màu
    (≤ 40) hoặc nét viền tối, tối đa 30% chiều cao. Cắt bằng MỘT đường thẳng = trung vị các cột (không răng cưa),
    chỉ khi ≥ 60% cột cùng thấy lòng mũ; mép cắt tô nét viền."""
    a = a.copy()
    al = a[..., 3] > 0
    if not al.any():
        return a
    rgb = a[..., :3].astype(float)
    lum = rgb @ [0.3, 0.59, 0.11]
    ys, xs = np.nonzero(al)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    H, W = y1 - y0 + 1, x1 - x0 + 1
    samp = []
    for x in range(x0 + int(W * 0.25), x1 - int(W * 0.25) + 1):
        col = np.nonzero(al[:, x])[0]
        if len(col) < 6:
            continue
        for y in range(col[-1] - 1, max(col[-1] - int(H * 0.10), col[0]), -1):
            if lum[y, x] > 60:
                samp.append(rgb[y, x])
    if len(samp) < 20:
        return a
    samp = np.array(samp)
    cen = samp[np.linspace(0, len(samp) - 1, 4).astype(int)].copy()
    for _ in range(8):
        lab = np.argmin(((samp[:, None] - cen[None]) ** 2).sum(-1), 1)
        for k in range(4):
            if (lab == k).any():
                cen[k] = samp[lab == k].mean(0)
    bot, ybot = {}, {}
    for x in range(x0 + int(W * 0.08), x1 - int(W * 0.08) + 1):
        col = np.nonzero(al[:, x])[0]
        if len(col) < 4:
            continue
        y = col[-1]
        lim = max(col[-1] - int(H * 0.30), col[0])
        while y > lim and al[y, x] and (lum[y, x] < 60 or np.sqrt(((cen - rgb[y, x]) ** 2).sum(-1)).min() <= 40):
            y -= 1
        bot[x], ybot[x] = y, col[-1]
    if len(bot) < 6 or np.mean([ybot[x] - bot[x] >= 2 for x in bot]) < 0.6:
        return a
    yc = int(np.median(list(bot.values())))
    for x in bot:
        if ybot[x] > yc:
            a[yc + 1:, x, 3] = 0
            if al[yc, x]:
                a[yc, x, :3] = (59, 36, 22)
    return a


# LÒNG MŨ nhìn thẳng (mặt trong vành sau / lớp lót lộ dưới vành trước — đội lên thì trán che): hàng cắt đo TAY trên ảnh
# có thước (% chiều cao mũ tính từ đỉnh, sau cut_hat), chỉ cắt 70% giữa bề ngang (tấm che má / dải lụa hai bên giữ).
# Dò tự động (strip_inner_front) ăn vào vành / chóp cùng tông → không dùng.
INNER_CUT = {("chien", 3): 74, ("chien", 4): 83, ("chien", 5): 82, ("chien", 6): 88,
             ("muu", 2): 84, ("muu", 3): 80, ("muu", 4): 57, ("muu", 5): 68, ("muu", 6): 56,
             ("cung", 3): 70, ("cung", 5): 80, ("cung", 6): 87}


INNER_CUT_UP = {("muu", 5): 68, ("muu", 6): 58}  # nhìn sau: lòng mũ lộ dưới vành sau


def cut_inner(a, pct):
    a = a.copy()
    ys, xs = np.nonzero(a[..., 3] > 0)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    yc = int(round(y0 + (y1 - y0) * pct / 100))
    xa, xb = x0 + int((x1 - x0) * 0.15), x1 - int((x1 - x0) * 0.15)
    a[yc + 1:, xa:xb + 1, 3] = 0
    edge = a[yc, xa:xb + 1, 3] > 0
    a[yc, xa:xb + 1][edge, :3] = (59, 36, 22)  # mép cắt = nét viền
    return a


def over(dst, src):
    m = src[..., 3] > 0
    dst[m] = src[m]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for cls, fn, tiers, flip in [(c, *g) for c, gs in GRIDS.items() for g in gs if not ONLY or c in ONLY]:
        grid = Image.open(RAW / fn)
        cw, chh = grid.width / 3, grid.height / len(tiers)
        for ri, tier in enumerate(tiers):
            if tier is None:
                continue
            hats = {}
            for ci, d in enumerate(DIRS):
                box = (int(ci * cw), int(ri * chh), int((ci + 1) * cw), int((ri + 1) * chh))
                a = cut_hat(key(grid.crop(box)))
                if d == "side" and flip:
                    a = a[:, ::-1]
                if d != "up" and NEWG(fn):  # lưới vẽ theo đầu chuẩn: bỏ lót tối dưới vành
                    a = strip_lining(a, d)
                if d == "down" and (cls, tier) in INNER_CUT:
                    a = cut_inner(a, INNER_CUT[(cls, tier)])
                if d == "up" and (cls, tier) in INNER_CUT_UP:
                    a = cut_inner(a, INNER_CUT_UP[(cls, tier)])
                hats[d] = a
            # vành đo trên hình nhìn thẳng (tin nhất); nghiêng / sau dùng cùng tỉ lệ + cùng vị trí vành tương đối
            ry_d, _, rw_d = rim(hats["down"])
            frac = ry_d / hats["down"].shape[0]
            tk, tdx, tdy = TWEAK.get((cls, tier), (1.0, 0, 0))
            for g in ["nam", "nu"]:
                # tỉ lệ chung 3 hướng = nhỏ nhất sau khi chặn đỉnh (mũ cao vượt mép trên ô thì co, cả 3 hướng cùng cỡ)
                hm = {d: head_metrics(cls, g, d) for d in DIRS}
                _, dtop, dhw, _, dcut = hm["down"]
                nam_hw = head_metrics(cls, "nam", "down")[2]
                s_g = nam_hw * RIM_K["down"] / rw_d * tk  # sọ một bản (art/bald/skull.json) → nam / nữ cùng cỡ mũ
                for d in DIRS:
                    cut = hm[d][4] if hm[d][4] is not None else hm[d][1] + (dcut - dtop)
                    ry = min(hats[d].shape[0] - 1, int(round(frac * hats[d].shape[0])))
                    room = cut + RIM_DY[d] + tdy - TOP_PAD
                    if ry * s_g * VIEW_K[d] > room > 0:
                        s_g = room / (ry * VIEW_K[d])
                down_top_cut = (dtop, dcut)
                for d in DIRS:
                    hair, top, hw, hcx, cut = hm[d]
                    if cut is None:  # hướng up: cùng khoảng đỉnh đầu → trán như hướng down
                        cut = top + (down_top_cut[1] - down_top_cut[0])
                    a = hats[d]
                    fit = FIT.get((cls, tier, g, d), ())
                    sk, sdx, sdy, syk = (tuple(fit) + (1.0, 0, 0, 1.0)[len(fit):])
                    ry = min(a.shape[0] - 1, int(round(frac * a.shape[0])))
                    room = cut + RIM_DY[d] + tdy + sdy - TOP_PAD
                    sy = syk
                    if d == "side":
                        # nghiêng: thân mũ (hàng rộng nhất ở 60% dưới — không tính mũi lưỡi trai / dải lụa) phủ gáy → trán
                        # đo trên SỌ TRỌC (thân P1), không đo tóc: sọ một bản → nam / nữ cùng bề ngang, khỏi chỉnh riêng nữ
                        hf0 = frame(np.asarray(Image.open(SPR / f"hero_{cls}_{g}_p1_{d}.png").convert("RGBA")), 0, 0)[..., 3] > 40
                        rows = [y for y in range(max(0, cut - 6), cut + 1) if hf0[y].any()]
                        hx0 = min(int(np.argmax(hf0[y])) for y in rows)
                        hx1 = max(CELL - 1 - int(np.argmax(hf0[y][::-1])) for y in rows)
                        wide = max(range(int(a.shape[0] * 0.4), a.shape[0]), key=lambda y: row_run(a, y)[1])
                        rstart, rlen = row_run(a, wide)
                        s = (hx1 - hx0 + 1) * SIDE_COVER / max(1, rlen) * sk
                        if ry * s * sy > h_down * SIDE_H_MAX:
                            sy *= h_down * SIDE_H_MAX / (ry * s * sy)
                    else:
                        s = s_g * VIEW_K[d] * sk
                    if ry * s * sy > room > 0:  # không cho vượt mép trên ô
                        if d == "side":
                            sy = room / (ry * s)
                        else:
                            s = room / (ry * sy)
                    if d == "down":
                        h_down = ry * s * sy
                    rcx = row_centre(a, ry)
                    # sọ trọc phía trên vành (thân P1, quanh bóng đầu) — mũ phải che kín (đội mũ là ẩn tóc, không lộ sọ)
                    body0 = frame(np.asarray(Image.open(SPR / f"hero_{cls}_{g}_p1_{d}.png").convert("RGBA")), 0, 0)[..., 3] > 0
                    hm0 = frame(hair, 0, 0)[..., 3] > 40
                    near = hm0.copy()
                    for _ in range(3):
                        near[1:] |= near[:-1]; near[:-1] |= near[1:]; near[:, 1:] |= near[:, :-1]; near[:, :-1] |= near[:, 1:]
                    skull = body0 & near
                    skull[cut + RIM_DY[d]:] = False

                    def build(k):
                        sk2 = s * k
                        im = Image.fromarray(a).resize((max(1, round(a.shape[1] * sk2)), max(1, round(a.shape[0] * sk2 * sy))), Image.LANCZOS)
                        hh = np.asarray(im).copy()
                        hh[..., 3] = np.where(hh[..., 3] > 110, 255, 0)
                        if d == "side":
                            x = int(round(hx0 - 1 - rstart * sk2)) + tdx + sdx
                        else:
                            x = int(round(hcx - rcx * sk2)) + sdx
                        y = int(round(cut + RIM_DY[d] + tdy + sdy - ry * sk2 * sy))
                        return hh, x, y

                    def paste(hh, x, y):
                        out = np.zeros((CELL, CELL, 4), np.uint8)
                        ys0, xs0 = max(0, y), max(0, x)
                        ys1, xs1 = min(CELL, y + hh.shape[0]), min(CELL, x + hh.shape[1])
                        if ys1 > ys0 and xs1 > xs0:
                            out[ys0:ys1, xs0:xs1] = hh[ys0 - y:ys1 - y, xs0 - x:xs1 - x]
                        return out

                    # dò từng bộ: cỡ nhỏ nhất (k ≥ 1) + dời ít nhất để sọ lộ ≤ SKULL_OK px; đỉnh mũ không vượt mép trên ô
                    best = None
                    for k in np.arange(1.0, 1.51, 0.03):
                        hh, x, y = build(k)
                        for ddy in range(0, 7):
                            if y + ddy < 1:
                                continue
                            for ddx in range(-4, 5):
                                m = paste(hh, x + ddx, y + ddy)[..., 3] > 0
                                exp = int((skull & ~m).sum())
                                rank = (max(exp, SKULL_OK), k, abs(ddx) + abs(ddy))
                                if best is None or rank < best[0]:
                                    best = (rank, k, ddx, ddy, exp)
                    _, kbest, ddx, ddy, exposed = best
                    hh, x, y = build(kbest)
                    s = s * kbest
                    ox, oy = x + ddx, y + ddy
                    hat0 = paste(hh, ox, oy)
                    if d != "up":
                        win = face_window(cls, g, d, cut + BROW, eyes=NEWG(fn))
                        hat0[win, 3] = 0
                    winh = face_window(cls, g, d, cut, eyes=True) if (d != "up" and NEWG(fn)) else None
                    # chuẩn ghép lớp: sheet mũ CHỈ có mũ (đội mũ = không vẽ lớp tóc; thân là đầu trọc).
                    # Mỗi khung: phép quay + dời của đầu (đo trên lớp tóc) áp cho mũ.
                    sheet = np.zeros_like(hair)
                    ref = frame(hair, 0, 0)[..., 3] > 40
                    ry0, rx0 = np.nonzero(ref)
                    c0 = (rx0.mean(), ry0.mean())
                    for r in range(hair.shape[0] // CELL):
                        for c in range(hair.shape[1] // CELL):
                            cur = frame(hair, r, c)[..., 3] > 40
                            if cur.sum() < 20:
                                continue
                            ang, dx, dy = register(ref, cur)
                            hatf = despeck(place_fit(hat0, ang, c0, (dx, dy)))
                            if NAPE_HAIR and (cls, tier, g, d) not in NO_NAPE:  # tóc gáy dưới vành (đường vành theo đầu), mũ đè lên
                                keep = np.zeros((CELL, CELL), bool)
                                keep[cut + RIM_DY[d]:] = True
                                keep = rot_mask(keep, ang, c0)
                                if winh is not None:  # tóc không lấn lên trán / mặt (khung nhún lệch lộ mảng tóc mái)
                                    keep &= ~rot_mask(winh, ang, c0)
                                keep = np.roll(np.roll(keep, int(round(dy)), 0), int(round(dx)), 1)
                                hf = frame(hair, r, c).copy()
                                hf[~keep, 3] = 0
                                over(hf, hatf)
                                hatf = hf
                            sheet[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL] = despeck(hatf)
                    name = f"helm_{cls}_p{tier}_{d}.png" if g == "nam" else f"helm_{cls}_p{tier}_nu_{d}.png"
                    Image.fromarray(sheet).save(OUT / name)
                    print(name, f"cut {cut} oy {oy} ry {ry} scale {s:.3f} (k {kbest:.2f}, dời {ddx},{ddy}) sy {sy:.2f} sọ lộ {exposed}")


if __name__ == "__main__":
    main()
