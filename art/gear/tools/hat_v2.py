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
Ra helm_<hệ>_p<n>_<dir>.png (nam) và helm_<hệ>_p<n>_nu_<dir>.png (nữ).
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
GRIDS = {"chien": [("hat_chien_v2.png", [1, 3, 4, 5, 6], True)], "muu": [("hat_muu_v2.png", [3, 4, 5, 6], True)],
         "cung": [("hat_cung_v2.png", [3, 4, 5, 6], True)]}
RIM_K = {"down": 1.06}
VIEW_K = {"down": 1.0, "side": 1.0, "up": 1.0}
RIM_DY = {"down": 3, "side": 3, "up": 3}
# chỉnh tay từng mũ (AD xem bảng review): (hệ, phẩm) → (tỉ lệ thêm, dời x hướng nghiêng, dời y)
TWEAK = {("chien", 1): (0.72, 0, 1), ("muu", 3): (0.8, 0, 1), ("cung", 3): (0.66, 0, 2), ("cung", 4): (0.62, 0, 3),
         ("cung", 5): (0.8, 0, 2), ("cung", 6): (0.8, 0, 2)}
# chỉnh riêng hướng nghiêng: (hệ, phẩm) → (tỉ lệ so với hướng thẳng, dời x về trước mặt, dời y)
SIDE_TWEAK = {("cung", 3): (0.8, 7, 3), ("cung", 4): (1.0, 4, 2)}
TOP_PAD = 4  # đỉnh mũ (cả lông vũ) cách mép trên ô ≥ TOP_PAD px ở khung idle#0 — chừa nhịp nhún, không cụt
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
    arm = np.asarray(Image.open(SPR / f"hero_{cls}_{g}_p1_{d}.png").convert("RGBA"))
    a0 = frame(arm, 0, 0)[..., 3] > 40
    col = a0[:, int(cx) - 4:int(cx) + 5].any(axis=1)
    cut = int(np.argmax(col)) if col.any() and d != "up" else None
    return hair, top, x1 - x0 + 1, cx, cut


def face_window(cls, g, d, y0):
    """Vùng da mặt (khung idle#0 của sheet giáp P1) từ hàng y0 trở xuống, nở 1 px."""
    a = frame(np.asarray(Image.open(SPR / f"hero_{cls}_{g}_p1_{d}.png").convert("RGBA")), 0, 0).astype(int)
    r, gg, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    skin = (al > 200) & (r > 170) & (gg > 105) & (b > 60) & (r > gg) & (gg > b)
    skin[:y0] = False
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


def over(dst, src):
    m = src[..., 3] > 0
    dst[m] = src[m]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for cls, fn, tiers, flip in [(c, *g) for c, gs in GRIDS.items() for g in gs]:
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
                hats[d] = a
            # vành đo trên hình nhìn thẳng (tin nhất); nghiêng / sau dùng cùng tỉ lệ + cùng vị trí vành tương đối
            ry_d, _, rw_d = rim(hats["down"])
            frac = ry_d / hats["down"].shape[0]
            tk, tdx, tdy = TWEAK.get((cls, tier), (1.0, 0, 0))
            for g in ["nam", "nu"]:
                # tỉ lệ chung 3 hướng = nhỏ nhất sau khi chặn đỉnh (mũ cao vượt mép trên ô thì co, cả 3 hướng cùng cỡ)
                hm = {d: head_metrics(cls, g, d) for d in DIRS}
                _, dtop, dhw, _, dcut = hm["down"]
                s_g = dhw * RIM_K["down"] / rw_d * tk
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
                    sk, sdx, sdy = SIDE_TWEAK.get((cls, tier), (1.0, 0, 0)) if d == "side" else (1.0, 0, 0)
                    s = s_g * VIEW_K[d] * sk
                    ry = min(a.shape[0] - 1, int(round(frac * a.shape[0])))
                    rcx = row_centre(a, ry)
                    rw = rw_d
                    im = Image.fromarray(a).resize((max(1, round(a.shape[1] * s)), max(1, round(a.shape[0] * s))), Image.LANCZOS)
                    h = np.asarray(im).copy()
                    h[..., 3] = np.where(h[..., 3] > 110, 255, 0)
                    hat0 = np.zeros((CELL, CELL, 4), np.uint8)
                    ox = int(round(hcx - rcx * s)) + (tdx if d == "side" else 0)
                    if d == "side":
                        # nghiêng: mép sau vành mũ áp vào gáy (lưỡi trai / vành trước không đẩy mũ nhô ra trán)
                        bx = back_of_head(cls, cut)
                        # hàng rộng nhất ở 60% dưới của chính hình nghiêng = thân mũ + vành (không phải mũi lưỡi trai / dải lụa)
                        wide = max(range(int(a.shape[0] * 0.4), a.shape[0]), key=lambda y: row_run(a, y)[1])
                        rs, _ = row_run(a, wide)
                        if bx is not None:
                            ox = int(round(bx - 1 - rs * s)) + tdx + sdx
                    oy = int(round(cut + RIM_DY[d] + tdy + sdy - ry * s))
                    ys0, xs0 = max(0, oy), max(0, ox)
                    ys1, xs1 = min(CELL, oy + h.shape[0]), min(CELL, ox + h.shape[1])
                    hat0[ys0:ys1, xs0:xs1] = h[ys0 - oy:ys1 - oy, xs0 - ox:xs1 - ox]
                    if d != "up":
                        win = face_window(cls, g, d, cut + BROW)
                        hat0[win, 3] = 0
                    rim_y = cut + RIM_DY[d] - 1
                    keep0 = np.zeros((CELL, CELL), bool)
                    keep0[rim_y:, :] = True
                    sheet = np.zeros_like(hair)
                    ref = frame(hair, 0, 0)[..., 3] > 40
                    ry0, rx0 = np.nonzero(ref)
                    c0 = (rx0.mean(), ry0.mean())
                    for r in range(hair.shape[0] // CELL):
                        for c in range(hair.shape[1] // CELL):
                            hf = frame(hair, r, c)
                            cur = hf[..., 3] > 40
                            if cur.sum() < 20:
                                continue
                            ang, dx, dy = register(ref, cur)
                            keep = rot_mask(keep0, ang, c0)
                            keep = np.roll(np.roll(keep, int(round(dy)), 0), int(round(dx)), 1)
                            out = hf.copy()
                            out[~keep, 3] = 0
                            over(out, place(hat0, ang, c0, (dx, dy)))
                            sheet[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL] = out
                    name = f"helm_{cls}_p{tier}_{d}.png" if g == "nam" else f"helm_{cls}_p{tier}_nu_{d}.png"
                    Image.fromarray(sheet).save(OUT / name)
                    print(name, f"scale {s:.3f}")


if __name__ == "__main__":
    main()
