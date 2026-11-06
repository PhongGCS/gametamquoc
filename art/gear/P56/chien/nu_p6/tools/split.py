"""
gear/P56/chien/nu_p6/tools/split.py (bản P4 của gear/tools/split_helm.py) — tách khăn vấn khỏi ảnh gốc giáp đã căn (gear/work/rgba/chien_nu_<p>_<dir>_v1.png).

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/tools/split_helm.py <phẩm> <dir>...

Ra 3 ảnh nguồn cho rig (cùng khung 896×1200 với ảnh gốc rig cũ, đa giác spec dùng nguyên):
  _full : giáp + mũ (nguyên ảnh)                        -> chỉ để đối chiếu
  _face : giáp, đầu đã bỏ mũ (mặt + cổ áo)              -> sheet giáp hero_chien_nu_<p>
  _hair : _face + đầu gốc không mũ (tóc búi, khăn, tai)  -> để lấy lớp tóc
Mũ = điểm ảnh trong đa giác `head`, trên đường cổ HELM_CUT, có màu mũ (xám thép / đồng / tua đỏ);
nét viền tối chia cho vùng gần nhất (mũ hay mặt).
Đầu gốc = điểm ảnh của ảnh rig cũ trong đa giác KEEP (bỏ cổ áo giáp đỏ cũ).
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from tone56 import tone  # noqa: E402

A = Path(__file__).resolve().parents[5]          # art/
_s = importlib.util.spec_from_file_location("s", A / "rig/specs/hero_chien_nu.py")
SPEC = importlib.util.module_from_spec(_s)
_s.loader.exec_module(SPEC)

# thu mũ theo AD (2026-11-05): neo giữa đáy mũ (đáy khớp đầu / vai giữ nguyên)
HELM_SCALE = {"down": 1.0, "side": 0.92, "up": 0.85}   # mũ cứng P3/P4 (AD)
# vùng lộ ra khi thu mũ: lấp bằng tóc gốc, trừ phần đỉnh đầu (búi tóc) — tỉ lệ chiều cao mũ mới tính từ đỉnh
HAIR_FILL_FROM = 0.45
# chien_nu P4: khăn chỉ là dải quấn -> lớp "mũ" = khăn + TOÀN BỘ tóc lộ (đuôi ngựa). Vùng thêm dưới đường cổ
# (đuôi tóc, đuôi khăn) chỉ nhận điểm tóc tối / đỏ khăn, không nhận cổ áo.
HELM_EXTRA = {
    "down": [(600, 440), (770, 440), (770, 615), (650, 615), (650, 560), (600, 540)],
    "side": [(100, 60), (345, 60), (345, 640), (100, 640)],
    "up": [(425, 480), (575, 480), (575, 690), (425, 690)],
}
HELM_CUT = {"down": 548, "side": 545, "up": 520}


def poly_mask(shape, poly):
    im = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(im).polygon([tuple(map(float, p)) for p in poly], fill=255)
    return np.asarray(im) > 0


def scale_about(rgba, k, about):
    """thu / phóng ảnh RGBA hệ số k quanh điểm about (nhân alpha trước khi nội suy)."""
    H, W = rgba.shape[:2]
    cx, cy = about
    co = (1 / k, 0, cx - cx / k, 0, 1 / k, cy - cy / k)
    pm = rgba.astype(np.float32)
    pm[..., :3] *= pm[..., 3:4] / 255
    ch = [np.asarray(Image.fromarray(pm[..., i], "F").transform((W, H), Image.AFFINE, co, resample=Image.BICUBIC))
          for i in range(4)]
    o = np.dstack(ch).clip(0, 255)
    a = o[..., 3:4]
    o[..., :3] = np.where(a > 0, o[..., :3] * 255 / np.maximum(a, 1e-6), 0)
    return o.clip(0, 255).astype(np.uint8)


def main():
    tier, dirs = sys.argv[1], sys.argv[2:]
    for d in dirs:
        src = np.asarray(Image.open(A / f"gear/P56/chien/nu_p6/work/rgba/chien_nu_{tier}_{d}_v1.png").convert("RGBA"))
        src0 = src                                   # phân loại mũ/mặt trên ảnh CHƯA chỉnh tông (thép P4 sáng gần trắng)
        old = np.asarray(Image.open(A / f"buoc2/work/rgba/chien_nu_{d}_rig_{'v2' if d == 'up' else 'v1'}.png").convert("RGBA"))
        src, n_steel, n_trim = tone(src, tier, helm_y=HELM_CUT[d], skin_ref=old)   # P5 đen tuyền / P6 trắng ngà (tone56)
        H, W = src.shape[:2]
        head = poly_mask(src.shape, next(p for p in SPEC.DIRS[d]["parts"] if p["name"] == "head")["poly"])
        rgb = src0[..., :3].astype(float)
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        mx, mn = rgb.max(-1), rgb.min(-1)
        sat = (mx - mn) / np.maximum(mx, 1)
        op = src[..., 3] > 0
        yy = np.arange(H)[:, None].repeat(W, 1)
        zone = head & op & (yy < HELM_CUT[d])
        if d in HELM_EXTRA:
            hairish = ((mx < 150) & (sat < 0.45)) | (mx < 70)                 # tóc (bão hoà thấp) — vải nâu bão hoà cao
            if d == "side":
                hairish |= (r > 90) & (r > 1.5 * g)                             # đuôi khăn đỏ sau gáy
            zone |= op & poly_mask(src.shape, HELM_EXTRA[d]) & hairish     # kể cả tóc ngoài đa giác head (rig: thân)
        if d == "side":   # đuôi khăn đỏ thò ra ngoài đa giác head (rig tính vào thân) -> vẫn thuộc lớp khăn
            zone |= op & poly_mask(src.shape, [(290, 520), (400, 520), (400, 625), (290, 625)]) & (r > 90) & (r > 1.5 * g)
        dark = mx < 95
        # da sáng + da tối (bóng má, cổ); đồng của vành mũ có b thấp hơn nhiều
        skin = (r > 165) & (g > 95) & (b > 85) & (r - b > 40) & ~(sat < 0.18)
        eye_white = mn > 215
        # mặt P3/P4 nằm đúng chỗ mặt ảnh rig gốc (tư thế khoá) -> chỉ nhận da / lòng trắng gần da / mắt của ảnh gốc
        # (vành / tấm che trán bằng đồng sáng có màu trùng da trán; thép bóng có điểm trắng như lòng trắng mắt)
        _o = old[..., :3].astype(float)
        _omx, _omn = _o.max(-1), _o.min(-1)
        _osat = (_omx - _omn) / np.maximum(_omx, 1)
        _oskin = (old[..., 3] > 0) & (_o[..., 0] > 165) & (_o[..., 1] > 95) & (_o[..., 2] > 85) & (_o[..., 0] - _o[..., 2] > 40) & ~(_osat < 0.18)
        _oface = ndimage.binary_dilation(_oskin | ((old[..., 3] > 0) & (_omn > 215)), iterations=8)
        skin &= _oface
        eye_white &= _oface
        lab, n = ndimage.label(zone & (skin | eye_white))
        face = np.zeros_like(zone)
        if n:
            sizes = ndimage.sum(lab > 0, lab, range(1, n + 1))
            ids = 1 + np.nonzero(sizes > 1500)[0]          # P4: mọi mảng da lớn (mặt + 2 tai)
            if len(ids):
                face = np.isin(lab, ids)
                face = ndimage.binary_closing(face, structure=np.ones((3, 3)), iterations=14)
                face = ndimage.binary_fill_holes(face) & zone
        if d == "up":     # nhìn từ sau: chỉ thấy 2 tai rời -> cả đầu (tai) thuộc lớp khăn, sheet giáp không có mảnh rời
            face[:] = False
        # nét viền tối ngoài mặt -> theo vùng gần nhất (mũ hay mặt)
        core = zone & ~face & ~dark
        dh = ndimage.distance_transform_edt(~core)
        df = ndimage.distance_transform_edt(~face) if face.any() else np.full((H, W), 1e9)
        helm = zone & ~face & (~dark | (dh <= df) | (df > 14))
        face_m = face.copy()
        lab, n = ndimage.label(helm)
        if n:
            sizes = ndimage.sum(helm, lab, range(1, n + 1))
            helm = np.isin(lab, 1 + np.nonzero(sizes > 300)[0])
        # đáy tai mũ thò quá đường cổ vài px: nhận các điểm tối / xám sát mũ (≤ 8 px) dưới đường cổ
        below = op & ((yy >= HELM_CUT[d]) | ~head) & (yy < HELM_CUT[d] + 25) & (dark | (sat < 0.22))
        helm |= below & ndimage.binary_dilation(helm, iterations=8)
        # nét viền mũ lẻ (không thuộc mặt) sát mũ -> về mũ, để thu mũ không để lại vệt ngoài mũ mới
        near = ndimage.binary_dilation(helm, iterations=8) & ~ndimage.binary_dilation(face, iterations=4) & op & ~helm
        stray = near & (yy < HELM_CUT[d])                                   # kể cả ngoài đa giác head (viền đỉnh mũ)
        stray |= near & (yy < HELM_CUT[d] + 40) & ((mx < 95) | ((mx < 150) & (sat < 0.45)))   # vụn tóc / viền tối dưới cổ
        helm |= stray
        out = Path(A / "gear/P56/chien/nu_p6/work/rgba")
        # P56: phần MẢNH của mũ sát mặt (≤ 12 px; nét viền mặt / mũi / cằm, viền trong má mũ) ở lại lớp mặt tại chỗ:
        # nếu theo mũ thì khi thu mũ (side 92%, up 85%) nét viền dời vào trong mặt -> vệt tối đứt khúc trên má, khe hở mặt / má mũ
        thin = helm & ndimage.binary_dilation(face_m, iterations=12) & ~ndimage.binary_opening(helm, iterations=6)
        helm &= ~thin
        helm_rgba = src.copy()
        helm_rgba[~helm, 3] = 0
        face = src.copy()
        face[helm, 3] = 0
        k = HELM_SCALE[d]
        if k != 1.0:
            hy, hx = np.nonzero(helm & (yy < HELM_CUT[d]) & head)
            cx, cy = (hx.min() + hx.max()) / 2, hy.max()
            # chỉ thu phần mũ TRÊN đường cổ; đuôi ngựa / đuôi khăn dưới cổ giữ nguyên (thu theo sẽ hở lưng áo)
            low = helm_rgba.copy(); low[yy < HELM_CUT[d], 3] = 0
            top = helm_rgba.copy(); top[yy >= HELM_CUT[d], 3] = 0
            hl = Image.fromarray(low); hl.alpha_composite(Image.fromarray(scale_about(top, k, (cx, cy))))
            helm_rgba = np.asarray(hl).copy()
            _l, _n = ndimage.label(helm_rgba[..., 3] > 0, structure=np.ones((3, 3)))   # P56: vụn mũ rời (viền mũi / cằm dời vào mặt) -> bỏ
            if _n > 1:
                _sz = ndimage.sum(np.ones_like(_l), _l, range(1, _n + 1))
                helm_rgba[np.isin(_l, 1 + np.nonzero(_sz < 1500)[0])] = 0
            new = helm_rgba[..., 3] > 127
            ny = np.nonzero(new.any(1))[0]
            lim = ny.min() + HAIR_FILL_FROM * (ny.max() - ny.min())
            expose = helm & ~new & (yy > lim)
            orgb = old[..., :3].astype(int)
            ored = (orgb[..., 0] > 110) & (orgb[..., 0] > 1.5 * orgb[..., 1])        # khăn đỏ gốc: không lấp
            fill = expose & (old[..., 3] > 0) & ~ored
            if d == "side":          # sau gáy hướng ngang chỉ có dải khăn gốc (không có tóc) -> không lấp
                fill[:] = False
            else:                    # hướng up: tai gốc chỉ lộ một bên (bên kia trong bóng) -> không lấp, mũ gọn trên vai
                fill[:] = False
            lab, n = ndimage.label(fill)
            if n:
                sz = ndimage.sum(fill, lab, range(1, n + 1))
                fill = np.isin(lab, 1 + np.nonzero(sz > 400)[0])                   # bỏ mảnh lẻ
            # bỏ nét viền tóc gốc mảnh nằm rời (co 3 px là mất), chỉ giữ mảng tóc / tai dày
            thick = ndimage.binary_dilation(ndimage.binary_erosion(fill, iterations=3), iterations=5) & fill
            lab, n = ndimage.label(fill)
            keep_ids = np.unique(lab[thick])
            fill = np.isin(lab, keep_ids[keep_ids > 0])
            face[expose & ~fill & ~(helm_rgba[..., 3] > 0), 3] = 0     # phần mũ cũ lộ ra: xoá sạch trừ chỗ lấp
            # P56: nét viền quanh mặt (mũi, cằm, khe mặt / má mũ) bị gán cho mũ rồi dời đi khi thu mũ -> viền mặt đứt.
            # Trả lại cho lớp mặt các điểm tối + nâu khử răng cưa (max < 170, không lấy vàng mũ) của ảnh gốc sát mặt (≤ 12 px) mà mũ mới không phủ.
            back = (src[..., 3] > 0) & (mx < 170) & ndimage.binary_dilation(face_m, iterations=12) & ~face_m \
                & ~(helm_rgba[..., 3] > 0) & (face[..., 3] == 0)
            face[back] = src[back]
            face[fill] = old[fill]
            # nét viền mũ cũ còn sót, nay nằm rời ngoài mũ mới: mảnh mảnh (co 3 px là mất) trong vùng mũ cũ -> bỏ
            zone_old = ndimage.binary_dilation(helm, iterations=6) & ~(helm_rgba[..., 3] > 0)
            lab, n = ndimage.label(face[..., 3] > 0)
            for i in range(1, n + 1):
                c = lab == i
                if (c & zone_old).sum() == c.sum() or (c.sum() < 4000 and not ndimage.binary_erosion(c, iterations=3).any()):
                    if (c & zone_old).any():
                        face[c, 3] = 0
            print(f"   thu mũ {k}: rộng {hx.max() - hx.min() + 1} -> {np.ptp(np.nonzero(new.any(0))[0]) + 1} px, "
                  f"lấp tóc gốc {fill.sum()} px")
        full = Image.fromarray(face)
        full.alpha_composite(Image.fromarray(helm_rgba))
        full.save(out / f"chien_nu_{tier}_{d}_full.png")
        Image.fromarray(face).save(out / f"chien_nu_{tier}_{d}_face.png")
        # đầu gốc nữ: đa giác head; dưới đường cổ chỉ giữ tóc tối (đuôi ngựa), bỏ nét viền mảnh rời
        o3 = old[..., :3].astype(float)
        omx, omn = o3.max(-1), o3.min(-1)
        osat = (omx - omn) / np.maximum(omx, 1)
        keep = head & ((yy < HELM_CUT[d]) | ((omx < 150) & (osat < 0.45)) | (omx < 70))
        lab, n = ndimage.label(keep & (old[..., 3] > 0))
        thick = ndimage.binary_erosion(keep & (old[..., 3] > 0), iterations=4)
        ids = np.unique(lab[thick]); keep = np.isin(lab, ids[ids > 0])
        oh = old.copy()
        oh[~keep, 3] = 0
        hair = Image.fromarray(face)
        hair.alpha_composite(Image.fromarray(oh))
        hair.save(out / f"chien_nu_{tier}_{d}_hair.png")
        Image.fromarray(helm_rgba).save(out / f"chien_nu_{tier}_{d}_helmonly.png")
        print(f"   chỉnh tông: thép {n_steel} px, viền đỏ {n_trim} px")
        print(f"{d}: mũ {helm.sum()} px, mặt còn lại trong đầu {(zone & ~helm).sum()} px")


if __name__ == "__main__":
    main()
