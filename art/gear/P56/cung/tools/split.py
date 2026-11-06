"""
P56/cung/tools/split.py — tách MŨ (P3 / P4) khỏi đầu cho cung_nam / cung_nu; tổng quát từ gear/D/cung_nu/tools/split.py
(P1 khăn) + gear/tools/split_helm.py (M0: thu mũ).

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/P56/cung/tools/split.py <hero> <phẩm>

- chỉnh tông theo phẩm (tone_tier: thép P3 lạnh sáng / P4 bóng, viền xanh lá hệ cung);
- mặt = mọi điểm da + mắt (vùng da lớn nhất đóng lỗ), nét tối chỉ thuộc mũ khi sát lõi mũ ≤ DARK_NEAR px
  -> tóc / bím đen ở lại lớp nền;
- mũ thò ra ngoài đa giác `head` (vành, tai mũ): nhận các điểm thép / đồng liền với lõi mũ trong dải trên cổ (GROW);
- thu mũ quanh giữa đáy mũ: side 92 %, up 85 % (AD); phần mũ cũ lộ ra xoá sạch, không lấp.
Ra work/rgba/<hero>_<p>_<dir>_{full,face,helmonly}.png  (lớp tóc dùng chung hair_<hero>_<dir> đã có — không làm lại).
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
A = HERE.parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from tone import tone_tier  # noqa: E402

HELM_CUT = {"down": 548, "side": 545, "up": 552}
FEET_Y = {"cung_nam": {"down": 1127, "side": 1111, "up": 1117}, "cung_nu": {"down": 1127, "side": 1117, "up": 1094}}
HELM_SCALE = {"down": 1.0, "side": 0.92, "up": 0.85}
# đầu gốc (không mũ) cho biến thể 'hair' — đa giác KEEP như nhánh B-cung / D-cung_nu (bỏ cổ áo cũ)
SRC = {"cung_nam": {"down": "cung_nam_down_rig_v1", "side": "cung_nam_side_rig_v1", "up": "cung_nam_up_rig_v2"},
       "cung_nu": {"down": "cung_nu_down_rig_v1", "side": "cung_nu_side_rig_v1", "up": "cung_nu_up_rig_v1"}}
KEEP = {
    "cung_nam": {
        "down": [(300, 40), (760, 40), (760, 410), (735, 470), (700, 525), (620, 553), (380, 553), (310, 520)],
        "side": [(280, 40), (760, 40), (760, 430), (740, 470), (700, 540), (600, 552), (400, 552), (280, 520)],
        "up": [(300, 40), (740, 40), (740, 540), (300, 540)]},
    "cung_nu": {
        "down": [(300, 40), (760, 40), (760, 410), (735, 470), (700, 525), (620, 558), (380, 558), (310, 520)],
        "side": [(250, 50), (810, 50), (810, 555), (640, 560), (560, 570), (470, 565), (380, 560), (250, 560)],
        "up": [(170, 40), (770, 40), (770, 552), (170, 552)]},
}
DARK_NEAR = 8


def poly_mask(shape, poly):
    im = Image.new("L", (shape[1], shape[0]), 0)
    if poly:
        ImageDraw.Draw(im).polygon([tuple(map(float, p)) for p in poly], fill=255)
    return np.asarray(im) > 0


def scale_about(rgba, k, about):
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
    hero, tier = sys.argv[1], sys.argv[2]
    _s = importlib.util.spec_from_file_location("s", A / f"rig/specs/hero_{hero}.py")
    spec = importlib.util.module_from_spec(_s)
    _s.loader.exec_module(spec)
    for d in ("down", "side", "up"):
        src = np.asarray(Image.open(HERE / f"work/rgba/{hero}_{tier}_{d}_v1.png").convert("RGBA"))
        raw = src
        src, n_steel, n_trim = tone_tier(src, tier, "cung", d=d)
        feet_y = FEET_Y[hero][d]
        bot = int(np.nonzero((src[..., 3] > 127).any(1))[0].max())
        if bot > feet_y:
            src = np.roll(src, feet_y - bot, axis=0)
            raw = np.roll(raw, feet_y - bot, axis=0)
            print(f"   {d}: dời lên {bot - feet_y} px cho đáy = {feet_y}")
        H, W = src.shape[:2]
        head = poly_mask(src.shape, next(p for p in spec.DIRS[d]["parts"] if p["name"] == "head")["poly"])
        # P56: tách mũ trên ảnh TRƯỚC khi chỉnh tông (giáp / mũ P5 ép đen #2B2A30 sẽ lẫn với tóc / nét viền)
        rgb = raw[..., :3].astype(float)
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        mx, mn = rgb.max(-1), rgb.min(-1)
        sat = (mx - mn) / np.maximum(mx, 1)
        op = src[..., 3] > 0
        yy = np.arange(H)[:, None].repeat(W, 1)
        zone = head & op & (yy < HELM_CUT[d])
        dark = mx < 95
        skin = (r > 165) & (g > 95) & (b > 85) & (r - b > 40) & (r - g > 35) & (mx >= 200) & ~(sat < 0.18) & ~(sat > 0.62)
        skin &= (g - b < 65)                 # P56: loại vàng kim sáng (g - b lớn), da g - b ≈ 30
        # KHÔNG dùng "điểm trắng = lòng trắng mắt": thép bóng P4 cũng gần trắng. Mắt nằm trong vùng da -> lấp lỗ là có.
        eye_white = np.zeros_like(zone)
        sk = zone & skin
        lab, n = ndimage.label(sk)
        face = sk & (yy > HELM_CUT[d] - 60)     # P56: không có mảng mặt lớn (hướng up) -> chỉ da sát cổ
        if n:
            sizes = ndimage.sum(sk, lab, range(1, n + 1))
            big = lab == 1 + np.argmax(sizes)
            if big.sum() > 3000:
                # P56: vàng kim sáng của mũ trùng dải màu da -> chỉ nhận mảng da lớn nhất + mảnh da sát nó (tai)
                face = sk & ndimage.binary_dilation(big, iterations=30)
                big = ndimage.binary_closing(face, structure=np.ones((3, 3)), iterations=14)
                face |= ndimage.binary_fill_holes(big) & zone
                # vành vàng kim của mũ dính vào mép mặt sau khi đóng lỗ -> trả về mũ
                gold = (r > 150) & (g - b > 60)
                face &= ~(gold & ~ndimage.binary_erosion(face, iterations=8))
        core = zone & ~face & ~dark
        lab, n = ndimage.label(core)
        if n:
            sizes = ndimage.sum(core, lab, range(1, n + 1))
            core = np.isin(lab, 1 + np.nonzero(sizes > 400)[0])
        cand = zone & ~face & ~dark          # mọi mảnh có thể là mũ (cả núm chóp / tua nhỏ)
        if core.any():                      # chỉ giữ mảng mũ lớn (bỏ lông tên ống tên lọt vào vùng đầu)
            lab, n = ndimage.label(ndimage.binary_dilation(core, iterations=6))
            sizes = ndimage.sum(core, lab, range(1, n + 1))
            core &= np.isin(lab, 1 + np.nonzero(sizes >= 0.05 * sizes.max())[0])
            # nhận lại các mảnh nhỏ (núm chóp, tua) nằm trong 60 px quanh mũ chính
            near = ndimage.binary_dilation(core, iterations=60)
            cy = np.nonzero(core)[0].mean()           # chỉ nửa trên mũ (núm, tua) — bỏ lông tên ở dưới hai bên
            lab2, n2 = ndimage.label(cand)
            for i in np.unique(lab2[near & cand]):
                if i and np.nonzero(lab2 == i)[0].mean() < cy:
                    core |= lab2 == i
        # mũ thò ra ngoài đa giác head: lan lõi mũ qua điểm thép (xám) / đồng / lông xanh liền kề, trên đường cổ
        metal = op & ~dark & ((sat < 0.25) | ((b > r + 8) & (sat < 0.5)) | ((r > 150) & (r - b > 60) & (b < 120)) | ((g > r + 20) & (g > b)))
        grow_zone = op & ~head & (yy < HELM_CUT[d] + 10) & metal & ~(skin | eye_white)
        grown = ndimage.binary_propagation(core, mask=core | grow_zone) & ~core
        core |= grown
        dh = ndimage.distance_transform_edt(~core)
        dbg = ndimage.distance_transform_edt(op)
        zone2 = zone | (op & ~head & (yy < HELM_CUT[d] + 10))
        helm = core | (zone2 & ~face & dark & ((dh <= DARK_NEAR) | ((dbg <= 16) & (dh <= 30))))
        below = op & ((yy >= HELM_CUT[d]) | ~head) & (yy < HELM_CUT[d] + 25) & (dark | (sat < 0.22))
        helm |= below & ndimage.binary_dilation(helm, iterations=8) & ~face
        # mảnh nhỏ của mặt nạ mũ ở nửa dưới (đầu mũi tên / lông tên sát tai mũ) -> trả về nền
        lab, n = ndimage.label(helm)
        if n:
            hc = np.nonzero(helm)[0].mean()
            sizes = ndimage.sum(helm, lab, range(1, n + 1))
            for i in 1 + np.nonzero(sizes < 1500)[0]:
                if np.nonzero(lab == i)[0].mean() > hc:
                    helm[lab == i] = False
        helm_rgba = src.copy()
        helm_rgba[~helm, 3] = 0
        face_img = src.copy()
        face_img[helm, 3] = 0
        # P56: mảnh mũ sót (lưới gáy tối, nét viền, tua) nằm trong bao mũ, trên đường cắt, không phải mặt -> bỏ khỏi lớp nền
        hull = ndimage.binary_fill_holes(ndimage.binary_closing(np.pad(helm, 20), iterations=18))[20:-20, 20:-20]
        rem = hull & (yy < HELM_CUT[d]) & ~ndimage.binary_dilation(face, iterations=4) & (face_img[..., 3] > 0)
        face_img[rem, 3] = 0
        # nét vàng / xanh / lam của mũ còn dính trong đa giác đầu (ngoài mặt) -> bỏ (tóc tối, ống tên nâu / trắng giữ)
        hc = ((r > 150) & (r - b > 60)) | ((g > r + 20) & (g > b)) | ((b > r + 8) & ~dark)
        rem2 = head & (yy < HELM_CUT[d]) & ~ndimage.binary_dilation(face, iterations=3) & hc & (face_img[..., 3] > 0)
        hy_, hx_ = np.nonzero(helm)
        bb = np.zeros_like(helm)
        bb[:HELM_CUT[d] - 80, max(hx_.min() - 10, 0):hx_.max() + 10] = True
        rem2 |= bb & hc & ~ndimage.binary_dilation(face, iterations=3) & (face_img[..., 3] > 0)
        face_img[rem2, 3] = 0
        rem |= rem2
        # mảnh trôi trên đường cắt (không chứa mặt, không nối xuống thân / ống tên ở dòng HELM_CUT) -> bỏ
        top = (face_img[..., 3] > 0) & (yy < HELM_CUT[d])
        lab, n = ndimage.label(top, structure=np.ones((3, 3)))
        for i in range(1, n + 1):
            ci = lab == i
            if not (ci & face).any() and not ci[HELM_CUT[d] - 1].any():
                face_img[ci, 3] = 0
                rem |= ci
        n_rem = int(rem.sum())
        k = HELM_SCALE[d]
        msg = ""
        if k != 1.0 and helm.any():
            hy, hx = np.nonzero(helm)
            about = ((hx.min() + hx.max()) / 2, hy.max())
            helm_rgba = scale_about(helm_rgba, k, about)
            newm = helm_rgba[..., 3] > 0
            # chỗ mũ cũ lộ ra: xoá sạch (không lấp tóc gốc), trừ chỗ mũ mới phủ
            face_img[helm & ~newm, 3] = 0
            # nét viền mảnh của mũ cũ còn sót (không vào mặt nạ mũ) nằm ngoài mũ mới: bỏ (mảnh = mất khi mở 3 px)
            fa = face_img[..., 3] > 0
            thin = fa & ~ndimage.binary_opening(fa, iterations=3)
            ring = ndimage.binary_dilation(helm, iterations=12) & ~newm & (yy < HELM_CUT[d])
            faint = fa & (face_img[..., 3] < 200)
            face_img[(thin | faint) & ring & ~ndimage.binary_dilation(face, iterations=3), 3] = 0
            nx = np.nonzero(newm.any(0))[0]
            msg = f", thu mũ {k}: rộng {hx.max() - hx.min() + 1} -> {nx.max() - nx.min() + 1} px"
        # P56 (nữ): bím / tóc buộc cao mọc từ đỉnh mũ, nằm ngoài đa giác đầu trên đường cắt -> thuộc lớp mũ
        # (để tóc thì tóc chung đã có bím gốc; giữ ở nền sẽ thành bím thứ hai lơ lửng). Chỉ khối tóc dày (mở 5 px).
        fa = face_img[..., 3] > 0
        hd = fa & (mx < 75) & ~ndimage.binary_dilation(face, iterations=3)
        thick = ndimage.binary_opening(hd, iterations=5)
        thick = ndimage.binary_propagation(thick, mask=hd & ndimage.binary_dilation(thick, iterations=6))
        orig_a = np.asarray(Image.open(A / f"buoc2/work/rgba/{SRC[hero][d]}.png").convert("RGBA"))[..., 3] > 0
        orig_a = ndimage.binary_dilation(orig_a, iterations=5)
        braid = thick & ~orig_a & (yy < HELM_CUT[d]) if hero.endswith("_nu") else np.zeros_like(fa)
        lab, n = ndimage.label(braid)
        if n:
            sizes = ndimage.sum(braid, lab, range(1, n + 1))
            braid = np.isin(lab, 1 + np.nonzero(sizes > 1500)[0])
        if braid.any():
            ring = ndimage.binary_dilation(braid, iterations=3) & fa & (mx < 120) & ~orig_a & (yy < HELM_CUT[d])
            mvb = braid | ring
            helm_rgba[mvb] = face_img[mvb]
            face_img[mvb, 3] = 0
            # mảnh bím còn lại trôi trên đường cắt (không có mặt, không chạm dòng HELM_CUT) -> cũng sang lớp mũ
            top = (face_img[..., 3] > 0) & (yy < HELM_CUT[d])
            lab, n = ndimage.label(top, structure=np.ones((3, 3)))
            for i in range(1, n + 1):
                ci = lab == i
                if not (ci & face).any() and not ci[HELM_CUT[d] - 1].any():
                    helm_rgba[ci] = face_img[ci]
                    face_img[ci, 3] = 0
                    mvb |= ci
            msg += f", bím trên đường cắt -> mũ {int(mvb.sum())} px"
        # đốm / nét mờ còn sót trong vùng mũ cũ trên lớp nền: bỏ mảng nhỏ (< 300 px) gần vùng đầu
        lab, n = ndimage.label(face_img[..., 3] > 0)
        if n:
            sizes = ndimage.sum(face_img[..., 3] > 0, lab, range(1, n + 1))
            small = np.isin(lab, 1 + np.nonzero(sizes < 300)[0]) & ndimage.binary_dilation(head, iterations=40)
            face_img[small, 3] = 0
        helm_rgba[helm_rgba[..., 3] < 64, 3] = 0          # quầng alpha thấp quanh mũ (sau khi thu) -> bỏ
        full = Image.fromarray(face_img)
        full.alpha_composite(Image.fromarray(helm_rgba))
        out = HERE / "work/rgba"
        full.save(out / f"{hero}_{tier}_{d}_full.png")
        Image.fromarray(face_img).save(out / f"{hero}_{tier}_{d}_face.png")
        Image.fromarray(helm_rgba).save(out / f"{hero}_{tier}_{d}_helmonly.png")
        # biến thể 'hair': giáp này + đầu gốc không mũ -> lớp tóc RIÊNG theo giáp (lớp tóc chung là hiệu ảnh so với sheet
        # P1 nên thủng lỗ khi ghép lên giáp khác)
        old = np.asarray(Image.open(A / f"buoc2/work/rgba/{SRC[hero][d]}.png").convert("RGBA")).copy()
        old[~poly_mask(src.shape, KEEP[hero][d]), 3] = 0
        hair = Image.fromarray(face_img)
        hair.alpha_composite(Image.fromarray(old))
        hair.save(out / f"{hero}_{tier}_{d}_hair.png")
        # vai: bề ngang thân ở dải ngay dưới cổ (để kiểm "mũ up không rộng hơn vai")
        body = (face_img[..., 3] > 127)
        sh = [np.ptp(np.nonzero(body[y])[0]) + 1 for y in range(HELM_CUT[d] + 40, HELM_CUT[d] + 140, 10)
              if body[y].any()]
        print(f"{hero} {tier} {d}: sót trong bao mũ bỏ {n_rem} px; mũ {helm.sum()} px (lan ngoài đầu {grown.sum()}){msg}; vai max {max(sh)} px; "
              f"thép {n_steel}, viền {n_trim}")


if __name__ == "__main__":
    main()
