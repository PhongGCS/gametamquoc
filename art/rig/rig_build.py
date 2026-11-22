"""
art/rig/rig_build.py — dựng rig cắt bộ phận (cutout) cho Godot Skeleton2D từ 1 file spec.

  uv run --python 3.12 --with pillow --with numpy --with scipy \
    python art/rig/rig_build.py art/rig/specs/hero_chien_nam.py

Sinh ra trong art/rig/godot/:
  parts/<code>_<dir>/<part>.png   texture bộ phận (độ phân giải render 4x: ô 512, người cao 368 px)
  <code>_<dir>.tscn               Node2D > Skeleton2D > Bone2D… > Sprite2D, + AnimationPlayer
  manifest_<code>.json            danh sách scene / animation / số frame / fps cho render.gd

Quy trình mỗi bộ phận (ảnh gốc độ phân giải cao, nền đã tách):
  1. Mỗi điểm ảnh thuộc bộ phận đầu tiên có đa giác chứa nó; phần còn lại thuộc bộ phận "rest" (thân).
  2. Vẽ bù vùng bị che: đa giác `fill` tô phẳng màu lấy mẫu tại 1 điểm (chỉ tô chỗ đang trống).
  3. Viền cắt: dọc mép bị cắt (chỗ giáp bộ phận khác) và mép vùng tô bù, vẽ nét #2A1A12 dày như viền gốc.
  4. Thu nhỏ về độ phân giải render (Lanczos, alpha premultiplied).
"""

import importlib.util
import json
import os
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
from process_sprite import resize_premult  # noqa: E402

OUTLINE = (0x2A, 0x1A, 0x12)
CELL4 = 512                      # ô render (4x của 128)
STROKE2 = 4                      # viền ngoài nới thêm ở @2x (giống process_sprite)
FEET4 = (256, CELL4 - 8 * 4 - STROKE2 * 2)   # gốc chân trong ô 4x
HEIGHT4 = (96 * 2 - 2 * STROKE2) * 2         # chiều cao người ở 4x (khớp ảnh chuẩn)
GODOT = Path(os.environ["RIG_GODOT"]).resolve() if os.environ.get("RIG_GODOT") else HERE / "godot"   # mỗi nhánh 1 project riêng


def poly_mask(shape, poly):
    im = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(im).polygon([tuple(p) for p in poly], fill=255)
    return np.asarray(im) > 0


def load_rgba(path):
    a = np.asarray(Image.open(path).convert("RGBA")).copy()
    return a


def pattern_period(src, cloth, fm):
    """Chu kỳ ngang của hoa văn vải quanh vùng fm: tự tương quan độ sáng theo từng hàng của điểm vải (cloth), độ trễ
    2–160 px ảnh gốc; chu kỳ = đỉnh cao nhất SAU điểm trũng đầu tiên. Trả (chu kỳ, độ cao đỉnh, độ nổi đỉnh so với điểm
    trũng) hoặc (None, 0, 0)."""
    ys, _ = np.nonzero(fm)
    y0, y1 = max(0, ys.min() - 20), min(fm.shape[0], ys.max() + 21)
    L = np.where(cloth[y0:y1], src[y0:y1, :, :3].astype(float).mean(-1), np.nan)
    cs = {}
    for lag in range(2, 161):
        a, b = L[:, :-lag], L[:, lag:]
        v = ~np.isnan(a) & ~np.isnan(b)
        if v.sum() < 800:
            break
        av, bv = a[v] - a[v].mean(), b[v] - b[v].mean()
        cs[lag] = (av * bv).sum() / (np.sqrt((av * av).sum() * (bv * bv).sum()) + 1e-6)
    lags = sorted(cs)
    for i in range(1, len(lags) - 1):
        if cs[lags[i]] <= cs[lags[i - 1]] and cs[lags[i]] <= cs[lags[i + 1]]:
            after = lags[i + 1:]
            if not after:
                break
            pk = max(after, key=lambda l: cs[l])
            return pk, cs[pk], cs[pk] - cs[lags[i]]
    return None, 0.0, 0.0


CLONE_PEAK, CLONE_PROM = 0.28, 0.28   # đỉnh tự tương quan đủ cao + đủ nổi mới coi là có hoa văn (áo trơn: nếp gấp lẻ → không)


MIRROR_GAP, MIRROR_MIN = 16, 6   # điểm nguồn đầu tiên cách mép vùng tô ≤ 16 px ảnh gốc; dải nguồn liền ≥ 6 px


def mirror_fill(src, srcm, fm, out, todo):
    """Tô các điểm todo của vùng fm bằng cách SOI GƯƠNG vải liền kề cùng hàng (không cần chu kỳ hoa văn): mỗi đoạn liền
    [a, b] của vùng tô trên một hàng lấy dải nguồn liền (srcm) bắt đầu ngay sau mép phải b (không có thì trước mép trái a),
    điểm cách mép d px chép điểm nguồn cách mép d px theo kiểu bóng bàn (phản xạ qua lại trong dải nguồn nếu dải ngắn hơn
    vùng tô) → liền mạch ở mép (điểm sát mép chép điểm sát mép), thắt lưng / dải ngang nối tiếp qua vùng tô, vảy / lá giáp
    / nếp vải soi đối xứng thay cho mảng phẳng. Hàng không có dải nguồn → chép điểm đã tô gần nhất (vài hàng sát vai / gấu).
    Trả số điểm còn lại không tô được (chỉ khi cả vùng không có nguồn)."""
    H, W = fm.shape
    ys, xs = np.nonzero(fm)
    pos = np.full((H, W), -1, int)
    pos[ys, xs] = np.arange(len(ys))
    for y in np.unique(ys):
        rx = np.nonzero(fm[y])[0]
        sr = srcm[y]
        for run in np.split(rx, np.nonzero(np.diff(rx) > 1)[0] + 1):
            a, b = int(run[0]), int(run[-1])
            ii = pos[y, run]
            t = todo[ii]
            if not t.any():
                continue
            for side in (1, -1):
                rng = range(b + 1, min(W, b + 1 + MIRROR_GAP)) if side == 1 else range(a - 1, max(-1, a - 1 - MIRROR_GAP), -1)
                st = next((x for x in rng if sr[x]), None)
                if st is None:
                    continue
                en = st
                while 0 <= en + side < W and sr[en + side]:
                    en += side
                L = abs(en - st) + 1
                if L < MIRROR_MIN:
                    continue
                p = ((b - run) if side == 1 else (run - a)) % (2 * L)
                p = np.where(p >= L, 2 * L - 1 - p, p)
                sx = st + side * p
                out[ii[t]] = src[y, sx[t], :3]
                todo[ii[t]] = False
                break
    if todo.any() and (~todo).any():
        got = np.zeros((H, W), bool)
        got[ys[~todo], xs[~todo]] = True
        val = np.zeros((H, W, 3))
        val[ys[~todo], xs[~todo]] = out[~todo]
        _, (iy, ix) = ndimage.distance_transform_edt(~got, return_indices=True)
        t = todo.copy()
        out[t] = val[iy[ys[t], xs[t]], ix[ys[t], xs[t]]]
        todo[:] = False
    return int(todo.sum())


def clone_fill(src, cloth, fm, per, fallback, srcm=None):
    """Vùng tô bù mang hoa văn của vải quanh đó ("đóng dấu nhân bản"): mỗi điểm cần tô chép điểm vải (cloth) cùng hàng
    dời ngang k × chu kỳ, k nhỏ nhất mà điểm nguồn là vải; dời đúng bội chu kỳ nên hàng vảy / ô lưới nối liền qua chỗ đổi
    k. per None (không dò được chu kỳ: áo trơn, vảy so le, lá giáp tối…) hoặc điểm không tìm được vải cùng hàng → soi
    gương vải liền kề (mirror_fill, nguồn srcm) thay cho màu phẳng fallback (trước đây: mảng phẳng sau tay khi vung — vàng
    mù tạt Xạ P6, xanh trơn Xạ P5 / P1, xám Chiến P2 / P4…). Trả mảng RGB cho các điểm fm, hoặc None khi không tô được
    điểm nào (gọi lan màu như cũ)."""
    H, W = fm.shape
    ys, xs = np.nonzero(fm)
    out = np.repeat(np.asarray(fallback, float)[None, :], len(ys), 0)
    todo = np.ones(len(ys), bool)
    for k in range(1, 12 if per else 1):
        for sgn in (1, -1):
            x2 = xs + sgn * k * per
            ok = todo & (x2 >= 0) & (x2 < W)
            ok[ok] = cloth[ys[ok], x2[ok]]
            out[ok] = src[ys[ok], x2[ok], :3]
            todo &= ~ok
        if not todo.any():
            break
    if todo.any() and srcm is not None:
        if mirror_fill(src, srcm, fm, out, todo) == len(ys):
            return None
    elif todo.all():
        return None
    return out


def clone_cloth(src, own, sample):
    """Nguồn chép hoa văn: vải của chính bộ phận cách mép bộ phận > 10 px (bỏ nét viền bao, giữ nét hoa văn bên trong),
    màu gần màu chủ đạo (điểm mẫu), bóng tối hơn của chính màu đó (cùng tỉ lệ r:g:b) hoặc nét tối gần màu viền (vạch hoa
    văn) — không chép viền vàng / thắt lưng / mảng da / phụ kiện."""
    rgbf = src[..., :3].astype(float)
    dom = src[sample[1], sample[0], :3].astype(float)
    chroma = lambda c: c / np.maximum(c.sum(-1, keepdims=True), 1)
    near = np.abs(rgbf - dom).sum(-1) < 90
    shade = (np.abs(chroma(rgbf) - chroma(dom)).max(-1) < 0.06) & (rgbf.mean(-1) < dom.mean())
    line = np.abs(rgbf - OUTLINE).sum(-1) < 110
    return (ndimage.distance_transform_edt(own & (src[..., 3] > 200)) > 10) & (near | shade | line)


def cut_parts(src, parts, line_px, frag_nearest=False, body=None):
    """src RGBA (gốc). parts: list dict(name, poly|None, fills). Trả {name: rgba full-size}.
    frag_nearest (lớp trang bị v2): mảnh rời nhỏ (nét viền vụn, đế giày tách) của BẤT KỲ bộ phận nào → nhập vào bộ phận
    có mảng lớn gần nhất, để mảnh đi theo đúng xương thay vì đứng yên / bay theo bộ phận khác khi cử động."""
    H, W = src.shape[:2]
    opaque = src[..., 3] > 127
    owner = np.full((H, W), -1, int)
    rest_idx = None
    for i, p in enumerate(parts):
        if p.get("image") or p.get("copy_of"):
            continue
        if p.get("poly") is None:
            rest_idx = i
            continue
        m = poly_mask((H, W), p["poly"]) & opaque & (owner < 0)
        owner[m] = i
    if rest_idx is not None:
        owner[(owner < 0) & opaque] = rest_idx
    if body is not None and rest_idx is not None:
        # body = mặt nạ hero gốc của rig (cùng khung). Thân (rest) = phần hero ngoài mọi đa giác. Điểm lớp trang bị
        # rơi vào đa giác TAY nhưng nằm trong bề ngang thân ở cùng hàng (vạt giáp hai bên hông) → thân
        anyp = np.zeros((H, W), bool)
        for p in parts:
            if p.get("poly") is not None and not (p.get("image") or p.get("copy_of")):
                anyp |= poly_mask((H, W), p["poly"])
        tb = body & ~anyp
        inr = np.zeros((H, W), bool)   # trong bề ngang thân trọc theo từng hàng
        for y in np.nonzero(tb.any(1))[0]:
            xs = np.nonzero(tb[y])[0]
            inr[y, xs.min():xs.max() + 1] = True
        arm_ids = [i for i, p in enumerate(parts) if p.get("name", "").startswith("arm") and p.get("poly") is not None]
        owner[np.isin(owner, arm_ids) & inr] = rest_idx
    if frag_nearest == "whole" and rest_idx is not None:
        owner[opaque] = rest_idx   # thắt lưng / dây cổ / ngọc bội: không cắt, cả lớp theo thân
    allow = frag_nearest if isinstance(frag_nearest, (list, tuple)) else None
    if allow:
        # món chỉ thuộc vài bộ phận (quần: thân + chân, bao tay: tay…). Xét theo MẢNG LIỀN của ảnh gốc:
        # - mảng nằm phần lớn (>50%) trong đa giác bộ phận KHÔNG được phép = rác tách lớp (nét viền tay trọc lẫn vào
        #   lớp quần) → bỏ;
        # - còn lại: điểm rơi vào bộ phận khác (vạt quần dưới bàn tay buông) → bộ phận hợp lệ gần nhất, không thì vạt
        #   quần bay theo tay khi vung.
        okset = [i for i, p in enumerate(parts) if any(p.get("name", "").startswith(a) for a in allow)]
        ok = np.isin(owner, okset) & opaque
        lab, n = ndimage.label(opaque, structure=np.ones((3, 3)))
        badp = np.zeros((H, W), bool)
        # quần (chỉ quần có 'torso' trong danh sách được phép): Muse vẽ sạch, không lẫn nét tay trọc; hướng nghiêng tay
        # buông che hông → cả mảng quần >50% trong đa giác tay → bị bỏ hết. Miễn luật rác này cho quần.
        skip_junk = "torso" in allow
        for i, p in enumerate(parts):
            if not skip_junk and i not in okset and p.get("name", "").startswith("arm") and p.get("poly") is not None:
                badp |= poly_mask((H, W), p["poly"])
        # chỉ xét đa giác TAY (rác hay gặp = nét viền tay trọc, nằm sát mép ngoài đa giác tay → nới 30 px); bao tay
        # (được phép = tay) không bỏ gì theo luật này
        badp = ndimage.binary_dilation(badp, iterations=30) if badp.any() else badp
        tot = ndimage.sum(opaque, lab, range(1, n + 1))
        inbad = ndimage.sum(opaque & badp, lab, range(1, n + 1))
        good = np.zeros(n + 1, bool)
        good[1:] = inbad <= 0.5 * tot
        owner[opaque & ~good[lab]] = -1
        fix = opaque & good[lab] & ~ok
        if fix.any() and ok.any():
            _, (iy, ix) = ndimage.distance_transform_edt(~ok, return_indices=True)
            owner[fix] = owner[iy[fix], ix[fix]]
        opaque = opaque & good[lab]
    if rest_idx is not None and not frag_nearest:   # lớp trang bị: bước frag_nearest bên dưới lo mảnh vụn
        # mảnh rời nhỏ (đa giác cắt dính mẩu của bộ phận khác) -> trả về thân, tránh mẩu vụn bay theo
        for i, p in enumerate(parts):
            if i == rest_idx or p.get("poly") is None:
                continue
            lab, n = ndimage.label(owner == i, structure=np.ones((3, 3)))
            if n > 1:
                sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
                for j, sz in enumerate(sizes):
                    if sz < 0.15 * sizes.max():
                        owner[lab == j + 1] = rest_idx
        # ngược lại: mẩu nhỏ của thân bị tách rời (đầu ngón tay, viền lọt ngoài đa giác) -> nhập vào
        # bộ phận chạm nó nhiều nhất, tránh mẩu vụn đứng yên khi bộ phận đó cử động
        lab, n = ndimage.label(owner == rest_idx, structure=np.ones((3, 3)))
        if n > 1:
            sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
            for j, sz in enumerate(sizes):
                if sz < 0.02 * sizes.max():
                    m = lab == j + 1
                    ring = ndimage.binary_dilation(m, iterations=2) & ~m & (owner >= 0) & (owner != rest_idx)
                    if ring.any():
                        owner[m] = np.bincount(owner[ring]).argmax()

    if frag_nearest:
        main = np.zeros((H, W), bool)
        lab0, n0 = ndimage.label(owner >= 0, structure=np.ones((3, 3)))
        big0 = ndimage.sum(np.ones_like(lab0), lab0, range(1, n0 + 1)).max() if n0 else 0
        MIN_MAIN = min(3000, 0.2 * big0)   # lớp nhỏ (bao tay: mỗi tay vài nghìn điểm) → ngưỡng theo mảng lớn nhất của lớp
        for i in np.unique(owner[owner >= 0]):
            lab, n = ndimage.label(owner == i, structure=np.ones((3, 3)))
            sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
            keep = [j + 1 for j, sz in enumerate(sizes) if sz >= MIN_MAIN and (sz == sizes.max() or sz >= 0.15 * sizes.max())]   # bộ phận chỉ dính mẩu viền (<3000 điểm gốc ≈ 25 px ô 1x: tay đầu trọc hướng lưng lệch đa giác) → không làm mảng chính, mẩu nhập bộ phận gần nhất
            main |= np.isin(lab, keep)
        frag = (owner >= 0) & ~main
        if frag.any() and main.any():
            _, (iy, ix) = ndimage.distance_transform_edt(~main, return_indices=True)
            lab, n = ndimage.label(frag, structure=np.ones((3, 3)))
            for j in range(1, n + 1):
                m = lab == j
                owner[m] = np.bincount(owner[iy[m], ix[m]]).argmax()
        # hạt vụn cô lập (vài điểm ảnh ở ô 1x) → bỏ
        lab, n = ndimage.label(owner >= 0, structure=np.ones((3, 3)))
        if n:
            sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
            owner[np.isin(lab, [j + 1 for j, sz in enumerate(sizes) if sz < 300])] = -1
    out = {}
    for i, p in enumerate(parts):
        if p.get("image") or p.get("copy_of"):
            continue
        own = owner == i
        rgba = np.zeros_like(src)
        rgba[own] = src[own]
        filled = np.zeros((H, W), bool)
        # lớp giáp v2 ("clone"): một chu kỳ hoa văn chung cho cả bộ phận = chu kỳ rõ nhất trong các vùng tô "clone" (không
        # để vùng trên có hoa văn, vùng dưới màu phẳng); không vùng nào đủ rõ → mọi vùng giữ màu phẳng của điểm mẫu
        per, best = None, 0.0
        for f in p.get("fills", []):
            fm0 = poly_mask((H, W), f["poly"]) & (rgba[..., 3] == 0) & opaque
            if f.get("clone") and own.any() and fm0.any():
                pk, hi, prom = pattern_period(src, clone_cloth(src, own, f["sample"]), fm0)
                if pk and hi >= CLONE_PEAK and prom >= CLONE_PROM and prom > best:
                    per, best = pk, prom
        for f in p.get("fills", []):
            # chỉ tô bù TRONG đường bao gốc (phần bị che luôn nằm trong đó), không lòi ra ngoài thân
            fm = poly_mask((H, W), f["poly"]) & (rgba[..., 3] == 0) & opaque
            if not fm.any():
                continue
            sx, sy = f.get("sample", (0, 0))
            cf = None
            if f.get("clone") and own.any():
                # lớp giáp v2: chép hoa văn vải quanh đó (chu kỳ per), còn lại soi gương vải liền kề của chính bộ phận
                # (trong hình, cách đường bao ngoài > 10 px: không chép nét viền bao); điểm mẫu = màu dự phòng
                srcm = own & (src[..., 3] > 200) & (ndimage.distance_transform_edt(src[..., 3] > 127) > 10)
                cf = clone_fill(src, clone_cloth(src, own, (sx, sy)), fm, per, src[sy, sx, :3], srcm=srcm)
            if cf is not None:
                rgba[fm, :3] = cf
            elif f.get("inpaint") or src[sy, sx, 3] < 128:   # điểm mẫu trong suốt (lớp trang bị) → lan màu, không ra ô đen
                if not own.any():
                    continue
                # lan màu: mỗi điểm lấy màu điểm gần nhất của chính bộ phận (bỏ nét viền tối),
                # để thắt lưng / giáp kéo dài liền mạch thay vì một mảng phẳng
                lum = rgba[..., :3].astype(float).mean(-1)
                good = own & (lum > 70)
                _, (iy, ix) = ndimage.distance_transform_edt(~good, return_indices=True)
                rgba[fm, :3] = rgba[iy[fm], ix[fm], :3]
            else:
                rgba[fm, :3] = src[sy, sx, :3]
            rgba[fm, 3] = 255
            filled |= fm
        alpha = rgba[..., 3] > 127
        # viền cắt: điểm của bộ phận gần chỗ gốc có màu nhưng thuộc bộ phận khác, hoặc mép vùng tô bù.
        # "no_cut_with" (tuỳ chọn): bộ phận cùng xương, không bao giờ tách ra → mép giáp chúng không kẻ viền
        cut = opaque & ~own & ~filled
        ncw = [j for j, q in enumerate(parts) if q.get("name") in p.get("no_cut_with", ())]
        if ncw:
            cut &= ~np.isin(owner, ncw)
        d_cut = ndimage.distance_transform_edt(~cut)
        d_in = ndimage.distance_transform_edt(alpha)
        band = alpha & (d_in <= line_px) & ((d_cut <= line_px + 2) | filled)
        if p.get("cut_outline", True):
            rgba[band, :3] = OUTLINE
        out[p["name"]] = rgba
    return out, owner


# ---------------- chân ngồi khi cưỡi (vẽ vector, dùng chung hình dáng cho mọi hero) ----------------

def _hex(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def _shade(rgb):
    import colorsys
    hh, ll, ss = colorsys.rgb_to_hls(*(rgb / 255))
    return np.array(colorsys.hls_to_rgb((hh - 15 / 360) % 1, ll * 0.75, ss)) * 255


# Hình dáng ở 1x, gốc = hông, y hướng xuống. Mỗi đoạn: (loại, tham số, vùng màu).
#   cap = đoạn tròn đầu (x0, y0, x1, y1, bề rộng) · box = hình chữ nhật bo góc (x0, y0, x1, y1, bán kính)
# Vùng màu: "pants" = đùi, "shin" = cẳng chân (không có thì lấy màu "pants"), "boot" = bàn chân / giày. Vùng không có màu
# (lớp trang bị v2 chỉ phủ một phần chân: giày chỉ có "boot", quần không có "boot") → không vẽ đoạn đó.
# Màu: "#RRGGBB" (tông bóng tính bằng _shade) hoặc "#lit/#bóng".
RIDE_LEG_SHAPES = {
    # hướng xuống / lên: đùi dạng chéo ra ngoài, gối gập, cẳng chân buông dọc sườn ngựa
    "front": [("cap", (0, 0, -8, 5, 7.5), "pants"),
              ("cap", (-8, 5, -8.5, 12.5, 6.5), "shin"),
              ("box", (-12, 11.5, -5, 17, 2.2), "boot")],
    # hướng ngang (nhìn sang phải): đùi chĩa ra trước, gối gập, cẳng chân buông, mũi giày hướng trước
    "side": [("cap", (0, 0, 9, 2, 7.5), "pants"),
             ("cap", (9, 2, 8, 10.5, 6.5), "shin"),
             ("box", (5, 9.5, 13.5, 14.5, 2.2), "boot")],
    # thân trọc v2 (gear_v2): ống quần / chân to hơn hero gốc (~13 px ô 1x mỗi ống) → đùi / cẳng to hơn, cùng độ hạ
    # (hông ở y 106 của ô 128: bàn chân + viền phải còn trong ô)
    "front_v2": [("cap", (0, 0, -8, 5.5, 10), "pants"),
                 ("cap", (-8.5, 5.5, -9, 12, 8.5), "shin"),
                 ("box", (-13.5, 11, -4.5, 17, 2.5), "boot")],
    "side_v2": [("cap", (0, 0, 9.5, 2, 10), "pants"),
                ("cap", (9.5, 2, 8.5, 10.5, 8.5), "shin"),
                ("box", (4.5, 10, 14.5, 16, 2.5), "boot")],
}


def ride_zone_color(colors, zone):
    c = colors.get(zone)
    if c is None and zone == "shin" and "shin" not in colors:
        c = colors.get("pants")
    return c


def draw_ride_leg(kind, mirror, colors, darken=1.0, scale=4, ss=3, line=4):
    """Vẽ 1 chân ngồi ở độ phân giải render (scale px / 1 px 1x). Trả (rgba, (px, py) hông trong ảnh)."""
    k = scale * ss
    shapes = RIDE_LEG_SHAPES[kind]
    pad = 6
    xs = [v for _, p, _ in shapes for v in (p[0], p[2])]
    ys = [v for _, p, _ in shapes for v in (p[1], p[3])]
    x0, x1 = min(xs) - pad, max(xs) + pad
    y0, y1 = min(ys) - pad, max(ys) + pad
    W, H = int((x1 - x0) * k), int((y1 - y0) * k)
    out = np.zeros((H, W, 4), float)
    T = lambda x, y: ((x - x0) * k, (y - y0) * k)

    def mask_of(t, p, grow):
        im = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(im)
        if t == "cap":
            ax, ay, bx, by, w = p
            r = (w / 2) * k + grow
            A, B = T(ax, ay), T(bx, by)
            d.line([A, B], fill=255, width=int(2 * r))
            for c in (A, B):
                d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=255)
        else:
            ax, ay, bx, by, rad = p
            A, B = T(ax, ay), T(bx, by)
            d.rounded_rectangle([A[0] - grow, A[1] - grow, B[0] + grow, B[1] + grow], radius=rad * k + grow, fill=255)
        return np.asarray(im) > 127

    off = int(0.38 * 6.5 * k)  # bề dày dải bóng (dưới-phải)
    for t, p, zone in shapes:
        col = ride_zone_color(colors, zone)
        if col is None:
            continue
        lit, _, dk = col.partition("/")   # "#lit/#bóng" (lớp v2: 2 tông lấy mẫu trên ảnh) hoặc "#lit" (bóng tính từ lit)
        base = _hex(lit) * darken
        sh = _hex(dk) * darken if dk else _shade(base)
        outer = mask_of(t, p, line * ss)
        inner = mask_of(t, p, 0)
        out[outer] = [*np.array([0x2A, 0x1A, 0x12], float), 255]
        lit = inner & np.roll(np.roll(inner, -off, 0), -off, 1)
        out[inner] = [*base, 255]
        out[inner & ~lit] = [*sh, 255]
    rgba = resize_premult(out.clip(0, 255).astype(np.uint8), (W // ss, H // ss))
    px, py = -x0 * scale, -y0 * scale
    if mirror:
        rgba = rgba[:, ::-1].copy()
        px = rgba.shape[1] - px
    return rgba, (px, py)


def crop_scale(rgba, s, origin, full=False):
    """Cắt sát + thu nhỏ theo s. Trả (ảnh, toạ độ góc trên-trái trong hệ rig 4x so với origin gốc).
    full=True (spec "crop_full", tuỳ chọn): không cắt sát, dùng nguyên khung ảnh gốc -> lưới lấy mẫu cố định,
    các biến thể ảnh gốc cùng khung (giáp có / không mũ) cho điểm ảnh thân GIỐNG HỆT nhau."""
    ys, xs = np.nonzero(rgba[..., 3] > 0)
    if len(ys) == 0:  # bộ phận trống (lớp trang bị v2 không phủ tới bộ phận này) → ô 1px trong suốt
        return np.zeros((1, 1, 4), np.uint8), (0.0, 0.0)
    pad = 4
    y0, y1 = max(0, ys.min() - pad), min(rgba.shape[0], ys.max() + pad + 1)
    x0, x1 = max(0, xs.min() - pad), min(rgba.shape[1], xs.max() + pad + 1)
    if full:
        y0, y1, x0, x1 = 0, rgba.shape[0], 0, rgba.shape[1]
    c = rgba[y0:y1, x0:x1]
    w, h = max(1, round(c.shape[1] * s)), max(1, round(c.shape[0] * s))
    small = resize_premult(c, (w, h))
    return small, ((x0 - origin[0]) * s, (y0 - origin[1]) * s)


# ---------------- .tscn ----------------

def fmt(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return f"{v:.5g}"
    if isinstance(v, tuple) and len(v) == 2:
        return f"Vector2({v[0]:.5g}, {v[1]:.5g})"
    raise TypeError(v)


def write_tscn(path, scene_name, bones, sprites, anims, tex_paths):
    """bones: list (name, parent|None, pos4). sprites: list (part, bone, pos4, z, visible).
    anims: {name: (frames, fps, loop, tracks)} ; tracks: {(nodepath, prop): [values per frame]}"""
    lines = []
    ext = {}
    for i, (part, tp) in enumerate(tex_paths.items()):
        ext[part] = f"t{i}"
    subs = []
    lib_entries = []
    for ai, (aname, (frames, fps, loop, tracks)) in enumerate(anims.items()):
        sid = f"anim_{aname}"
        body = [f'[sub_resource type="Animation" id="{sid}"]', f'resource_name = "{aname}"',
                f"length = {frames / fps:.5g}", f"loop_mode = {1 if loop else 0}", f"step = {1 / fps:.5g}"]
        for ti, ((np_, prop), vals) in enumerate(tracks.items()):
            times = ", ".join(f"{f / fps:.5g}" for f in range(frames))
            trans = ", ".join("1" for _ in range(frames))
            values = ", ".join(fmt(v) for v in vals)
            body += [f'tracks/{ti}/type = "value"', f"tracks/{ti}/imported = false", f"tracks/{ti}/enabled = true",
                     f'tracks/{ti}/path = NodePath("{np_}:{prop}")', f"tracks/{ti}/interp = 0",
                     f"tracks/{ti}/loop_wrap = true",
                     f'tracks/{ti}/keys = {{"times": PackedFloat32Array({times}), '
                     f'"transitions": PackedFloat32Array({trans}), "update": 1, "values": [{values}]}}']
        subs.append("\n".join(body))
        lib_entries.append(f'&"{aname}": SubResource("{sid}")')
    subs.append('[sub_resource type="AnimationLibrary" id="lib"]\n_data = {\n' + ",\n".join(lib_entries) + "\n}")

    load_steps = len(ext) + len(subs) + 1
    lines.append(f'[gd_scene load_steps={load_steps} format=3]\n')
    for part, tp in tex_paths.items():
        lines.append(f'[ext_resource type="Texture2D" path="res://{tp}" id="{ext[part]}"]')
    lines.append("")
    lines += subs
    lines.append("")
    lines.append(f'[node name="{scene_name}" type="Node2D"]')
    lines.append(f"position = Vector2({FEET4[0]}, {FEET4[1]})\n")
    lines.append('[node name="Skeleton" type="Skeleton2D" parent="."]\n')
    bone_path = {}
    for name, parent, pos in bones:
        ppath = "Skeleton" if parent is None else bone_path[parent]
        bone_path[name] = f"{ppath}/{name}"
        lines.append(f'[node name="{name}" type="Bone2D" parent="{ppath}"]')
        lines.append(f"position = {fmt(pos)}")
        lines.append(f"rest = Transform2D(1, 0, 0, 1, {pos[0]:.5g}, {pos[1]:.5g})")
        lines.append("auto_calculate_length_and_angle = false")
        lines.append("length = 1.0\n")
    for part, bone, pos, z, visible in sprites:
        lines.append(f'[node name="spr_{part}" type="Sprite2D" parent="{bone_path[bone]}"]')
        lines.append(f"z_index = {z}")
        if not visible:
            lines.append("visible = false")
        lines.append(f'texture = ExtResource("{ext[part]}")')
        lines.append("centered = false")
        lines.append(f"position = {fmt(pos)}\n")
    lines.append('[node name="AnimationPlayer" type="AnimationPlayer" parent="."]')
    lines.append('libraries = {\n&"": SubResource("lib")\n}\n')
    Path(path).write_text("\n".join(lines), encoding="utf-8")
    return bone_path


# ---------------- dựng 1 hướng ----------------

def mirror_spec(D, W):
    """Lật ngang ảnh gốc: mọi toạ độ trong spec ghi theo ảnh GỐC, đổi x -> W-1-x."""
    fx = lambda p: (W - 1 - p[0], p[1])
    D = dict(D)
    D["feet_x"] = W - 1 - D["feet_x"]
    D["bones"] = {b: (par, fx(p)) for b, (par, p) in D["bones"].items()}
    parts = []
    for p in D["parts"]:
        p = dict(p)
        if p.get("poly"):
            p["poly"] = [fx(q) for q in p["poly"]]
        if p.get("fills"):
            p["fills"] = [{"poly": [fx(q) for q in f["poly"]], "sample": fx(f["sample"])} for f in p["fills"]]
        parts.append(p)
    D["parts"] = parts
    return D


def build_direction(code, dname, D, common):
    src = load_rgba(D["src"])
    if D.get("mirror"):
        src = src[:, ::-1].copy()
        D = mirror_spec(D, src.shape[1])
    opaque = src[..., 3] > 127
    ys, xs = np.nonzero(opaque)
    # "fig_h" / "feet_y" (tuỳ chọn): khoá tỉ lệ và gốc chân theo ảnh gốc khác — dùng cho ảnh giáp vẽ lại
    # cùng khung (mũ cao hơn đầu cũ thì vẫn giữ đúng cỡ người và pivot như sheet cũ)
    fig_h = D.get("fig_h") or (ys.max() - ys.min() + 1)
    # chiều cao trong ô 1x (STYLE_GUIDE §3): người 96 px mặc định; quái nhỏ đặt "height_px" (thỏ ~44)
    h4 = (D["height_px"] * 2 - 2 * STROKE2) * 2 if D.get("height_px") else HEIGHT4
    s = h4 / fig_h
    origin = (D["feet_x"], D.get("feet_y") or ys.max())   # gốc chân trong ảnh gốc
    to4 = lambda p: ((p[0] - origin[0]) * s, (p[1] - origin[1]) * s)

    body = None
    if D.get("body_src"):
        body = load_rgba(D["body_src"])[..., 3] > 127
        if D.get("mirror"):
            body = body[:, ::-1].copy()
    parts, _ = cut_parts(src, D["parts"], line_px=D.get("line_px", 9), frag_nearest=D.get("frag_nearest", False), body=body)
    out_dir = GODOT / "parts" / f"{code}_{dname}"
    out_dir.mkdir(parents=True, exist_ok=True)

    # xương: vị trí tuyệt đối 4x -> vị trí cục bộ
    abs4 = {b: to4(p) for b, (parent, p) in D["bones"].items()}
    bones = []
    order = list(D["bones"].keys())
    for b in order:
        parent, _ = D["bones"][b]
        a = abs4[b]
        pa = (0.0, 0.0) if parent is None else abs4[parent]
        bones.append((b, parent, (a[0] - pa[0], a[1] - pa[1])))

    sprites, tex_paths = [], {}
    for p in D["parts"]:
        name = p["name"]
        if p.get("image"):                        # vũ khí / dụng cụ từ ảnh riêng
            img = load_rgba(p["image"])
            iy, ix = np.nonzero(img[..., 3] > 127)
            ih = iy.max() - iy.min() + 1
            ws = p["height_frac"] * fig_h * s / ih
            gy = iy.min() + p["grip_frac"] * ih
            row = np.nonzero(img[int(gy), :, 3] > 127)[0]
            gx = row.mean() if len(row) else ix.mean()
            if p.get("darken"):
                img[..., :3] = (img[..., :3] * p["darken"]).astype(np.uint8)
            if p.get("bake_rot"):                  # nghiêng sẵn quanh điểm cầm (độ, dương = chiều kim đồng hồ)
                pad = max(img.shape[:2])
                big = np.zeros((img.shape[0] + 2 * pad, img.shape[1] + 2 * pad, 4), np.uint8)
                big[pad:pad + img.shape[0], pad:pad + img.shape[1]] = img
                big = np.asarray(Image.fromarray(big).rotate(-p["bake_rot"], center=(gx + pad, gy + pad),
                                                             resample=Image.BICUBIC))
                img, gx, gy = big, gx + pad, gy + pad
            small, tl = crop_scale(img, ws, (gx, gy))
            if p.get("flip"):
                small = small[:, ::-1].copy()
                tl = (-(tl[0] + small.shape[1]), tl[1])
            pos = tl                               # bone đặt tại điểm cầm
        else:
            rgba = parts[name] if not p.get("copy_of") else parts[p["copy_of"]].copy()
            if p.get("darken"):
                rgba = rgba.copy()
                rgba[..., :3] = (rgba[..., :3] * p["darken"]).astype(np.uint8)
            small, tl = crop_scale(rgba, s, origin, full=D.get("crop_full", False))
            ba = abs4[p["bone"]]
            off = p.get("offset", (0, 0))
            pos = (tl[0] - ba[0] + off[0] * s, tl[1] - ba[1] + off[1] * s)
        f = out_dir / f"{name}.png"
        Image.fromarray(small, "RGBA").save(f)
        tex_paths[name] = str(f.relative_to(GODOT))
        sprites.append((name, p["bone"], pos, p["z"], p.get("visible", True)))

    # Hướng ngang: ảnh gốc vẽ sẵn 1 bước sải -> kéo 2 chân lại gần nhau quanh điểm giữa hông
    # (đứng yên 2 bàn chân nằm dưới thân, không dạng xa). Điểm xoay (hông) giữ nguyên.
    if D["role"]["dir"] == "side" and len(D["role"].get("legs", ())) == 2:
        k = D.get("leg_squeeze", 0.45)
        l1, l2 = D["role"]["legs"]
        mid = (abs4[l1][0] + abs4[l2][0]) / 2
        sprites = [(n, b, ((p0 + (mid - abs4[b][0]) * k) if n in (l1, l2) else p0, p1), z, v)
                   for n, b, (p0, p1), z, v in sprites]

    # Lớp trang bị v2 (spec D["ride"], art/gear_v2/make_spec.py): "bones" = chân -> xương hông cưỡi (hông thật của thân
    # trọc v2, gốc root); "cut" + "cut_parts" = ở hàng ride_* các bộ phận này đổi sang bản bỏ hết điểm ảnh dưới đường hông
    # (ống quần / chân đứng của thân trọc, quần), mép cắt kẻ viền như cut_parts. Chỉ hiện ở hàng ride_*.
    RD = D.get("ride") or {}
    rbones = RD.get("bones", {})
    ride_vis = {}
    if RD.get("cut") is not None:
        lp = D.get("line_px", 9)
        for p in D["parts"]:
            name = p["name"]
            if name not in RD.get("cut_parts", ()) or name not in parts:
                continue
            rgba = parts[name].copy()
            below = np.zeros(rgba.shape[:2], bool)
            below[int(round(RD["cut"])):] = True
            gone = (rgba[..., 3] > 0) & below
            if not gone.any():
                continue
            rgba[below] = 0
            alpha = rgba[..., 3] > 127
            band = alpha & (ndimage.distance_transform_edt(alpha) <= lp) & (ndimage.distance_transform_edt(~gone) <= lp + 2)
            rgba[band, :3] = OUTLINE
            small, tl = crop_scale(rgba, s, origin, full=D.get("crop_full", False))
            ba = abs4[p["bone"]]
            off = p.get("offset", (0, 0))
            rname = f"{name}_ride"
            f = out_dir / f"{rname}.png"
            Image.fromarray(small, "RGBA").save(f)
            tex_paths[rname] = str(f.relative_to(GODOT))
            sprites.append((rname, p["bone"], (tl[0] - ba[0] + off[0] * s, tl[1] - ba[1] + off[1] * s), p["z"], False))
            ride_vis[name], ride_vis[rname] = False, True

    # Chân ngồi khi cưỡi: cùng hình dáng cho mọi hero, màu quần / giày theo hero (common["ride_colors"]; lớp v2: màu của
    # chính lớp, None = lớp không có chân). Gắn vào bone chân sẵn có (điểm xoay = hông) hoặc xương hông cưỡi v2;
    # chỉ hiện ở hàng ride_*.
    rc = common.get("ride_colors")
    if rc:
        legs = D["role"]["legs"]
        sfx = RD.get("shape", "")
        if D["role"]["dir"] == "side":
            zn, zf = RD.get("z_side", (1, 0))
            specs = [(legs[0], "side" + sfx, False, 1.0, zn), (legs[1], "side" + sfx, False, 0.78, zf)]
        else:
            specs = [(lg, "front" + sfx, lg.endswith("_r"), 1.0, RD.get("z_front", 1)) for lg in legs]
        for leg, kind, mir, dark, z in specs:
            img, (px, py) = draw_ride_leg(kind, mir, rc, darken=dark)
            name = f"r{leg}"
            f = out_dir / f"{name}.png"
            Image.fromarray(img, "RGBA").save(f)
            tex_paths[name] = str(f.relative_to(GODOT))
            off = (-1.5 * 4, -1 * 4) if dark < 1 else (0, 0)   # chân xa lùi lại một chút
            sprites.append((name, rbones.get(leg, leg), (-px + off[0], -py + off[1]), z, False))

    # animation
    bone_path = {}
    acc = "Skeleton"
    for b, parent, _ in bones:
        bone_path[b] = (bone_path[parent] if parent else "Skeleton") + "/" + b
    anims = {}
    rest = {b: pos for b, _, pos in bones}
    spr_rest = {name: (bone, z, vis) for name, bone, _, z, vis in sprites}
    px4 = 4.0  # 1 px ở 1x = 4 px ở ô render
    # hông = trung bình điểm xoay 2 chân, toạ độ trong ô 128 (gốc chân ở (64, 118) trước khi nới viền)
    # (lớp v2: hông = xương hông cưỡi D["ride"]["bones"], không phải xương chân rig gốc)
    legs = list(dict.fromkeys(rbones.values())) or [b for b in abs4 if b.startswith("leg")]
    role = dict(D["role"])
    role["hip_cell"] = ((64 + sum(abs4[b][0] for b in legs) / len(legs) / 4,
                         118 + sum(abs4[b][1] for b in legs) / len(legs) / 4) if legs else (64, 118))
    if rbones:
        role["ride_bones"] = dict(rbones)
    if ride_vis:
        role["ride_vis"] = ride_vis
    for aname, (nf, fps, loop, fn) in common["anims"].items():
        frames = [fn(i, nf, role) for i in range(nf)]
        tracks = {}
        used_b = sorted({b for fr in frames for b in fr.get("bones", {})})
        for b in used_b:
            rots, poss, scls = [], [], []
            for fr in frames:
                t = fr.get("bones", {}).get(b, {})
                rots.append(math.radians(t.get("r", 0.0)))
                poss.append((rest[b][0] + t.get("x", 0.0) * px4, rest[b][1] + t.get("y", 0.0) * px4))
                scls.append((t.get("sx", 1.0), t.get("sy", 1.0)))
            tracks[(bone_path[b], "rotation")] = rots
            tracks[(bone_path[b], "position")] = poss
            tracks[(bone_path[b], "scale")] = scls
        # các bone không dùng: giữ nguyên tư thế nghỉ (tránh rò rỉ giữa animation)
        for b in rest:
            if b not in used_b:
                tracks[(bone_path[b], "rotation")] = [0.0] * nf
                tracks[(bone_path[b], "position")] = [rest[b]] * nf
                tracks[(bone_path[b], "scale")] = [(1.0, 1.0)] * nf
        for name, (bone, z, vis) in spr_rest.items():
            sp = f"{bone_path[bone]}/spr_{name}"
            tracks[(sp, "z_index")] = [int(fr.get("z", {}).get(name, z)) for fr in frames]
            tracks[(sp, "visible")] = [bool(fr.get("vis", {}).get(name, vis)) for fr in frames]
        anims[aname] = (nf, fps, loop, tracks)

    # Ghép thử tư thế nghỉ (kiểm tra cắt / ráp, không cần Godot)
    canvas = Image.new("RGBA", (CELL4, CELL4), (125, 179, 90, 255))
    for name, bone, pos, z, vis in sorted(sprites, key=lambda t: t[3]):
        if not vis:
            continue
        ba = abs4[bone]
        canvas.alpha_composite(Image.open(out_dir / f"{name}.png"),
                               (round(FEET4[0] + ba[0] + pos[0]), round(FEET4[1] + ba[1] + pos[1])))
    canvas.save(out_dir.parent.parent / f"rest_{code}_{dname}.png")

    scene = f"{code}_{dname}"
    (GODOT / f"rigdata_{scene}.json").write_text(json.dumps({
        "feet4": FEET4, "bones": bones, "bone_path": bone_path,
        "sprites": [{"part": n, "bone": b, "pos": p, "z": z, "visible": v, "tex": tex_paths[n]}
                    for n, b, p, z, v in sprites],
        "anims": {a: {"frames": v[0], "fps": v[1],
                      "tracks": {f"{k[0]}:{k[1]}": vals for k, vals in v[3].items()}}
                  for a, v in anims.items()},
    }), encoding="utf-8")
    write_tscn(GODOT / f"{scene}.tscn", scene, bones, sprites, anims, tex_paths)
    return {"scene": f"{scene}.tscn", "name": scene,
            "anims": [{"name": a, "frames": v[0], "fps": v[1]} for a, v in common["anims"].items()],
            "scale_raw_to_4x": s,
            "bones_1x": {b: (round(abs4[b][0] / 4, 2), round(abs4[b][1] / 4, 2)) for b in abs4}}


def main():
    spec_path = Path(sys.argv[1])
    spec = importlib.util.spec_from_file_location("spec", spec_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    only = sys.argv[2:] or list(mod.DIRS)
    manifest = []
    for dname in only:
        info = build_direction(mod.CODE, dname, mod.DIRS[dname], {"anims": mod.ANIMS[dname], "ride_colors": getattr(mod, "RIDE_COLORS", None)})
        manifest.append(info)
        print(f"{info['name']}: scale {info['scale_raw_to_4x']:.4f}, {len(info['anims'])} animation")
    (GODOT / f"manifest_{mod.CODE}.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
