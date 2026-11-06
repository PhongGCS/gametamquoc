"""
gear/D/muu_nu/tools/split.py — tách khăn vấn (lớp "mũ" P1) khỏi mặt cho muu_nu (tổng quát từ gear/tools/split_helm.py, M0).

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/D/muu_nu/tools/split.py p1 down side up

Ra work/rgba: <hero>_<p>_<dir>_{full,face,hair,helmonly}.png (cùng khung ảnh rig gốc 896×1200).
Khác M0:
  - Lớp "mũ" P1 = khăn vấn + phần tóc lộ dưới khăn (+ tai nếu không dính mặt): tức mọi thứ trong đa giác
    `head` trên đường cổ HELM_CUT trừ vùng mặt (da liền khối + mắt/lông mày).
  - Đuôi khăn thò ra ngoài đa giác `head` (hướng side): điểm màu khăn (lam) nối liền với khăn trong vùng TAILS -> mũ.
  - Không thu khăn (HELM_SCALE = 1).
  - Chỉnh tông (tools/tone.py): chỉ tăng màu nhận diện hệ muu (lam), không dùng dải thép.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

B = Path(__file__).resolve().parents[1]
A = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(Path(__file__).parent))
from tone import tone, tone_p5  # noqa: E402

HERO, KLASS = "muu_nu", "muu"
_s = importlib.util.spec_from_file_location("s", A / f"rig/specs/hero_{HERO}.py")
SPEC = importlib.util.module_from_spec(_s)
_s.loader.exec_module(SPEC)

# P3/P4 (mũ cứng): dải thép lạnh + thu mũ như chien_nam P3 (AD 2026-11-05): neo giữa đáy mũ
GAMMA = {"p3": 0.45, "p4": 0.40}
HELM_SCALE = {"down": 1.0, "side": 0.92, "up": 0.85}
HELM_CUT = {"down": 548, "side": 542, "up": 548}
KEEP_Y = {"down": 548, "side": 542, "up": 548}          # đầu gốc (tóc búi + trâm ngọc) trên đường này
FACE_FROM_RIG = ("side",)
TAILS = {"side": (150, 380, 600), "down": (250, 700, 562)}  # (x0, x1, y1): vùng đuôi khăn ngoài đa giác head (nữ: down có 2 đuôi bên má)


def poly_mask(shape, poly):
    im = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(im).polygon([tuple(map(float, p)) for p in poly], fill=255)
    return np.asarray(im) > 0


def scale_about(rgba, k, about):
    """thu ảnh RGBA hệ số k quanh điểm about (nhân alpha trước khi nội suy) — như gear/tools/split_helm.py."""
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
        src = np.asarray(Image.open(B / f"work/rgba/{HERO}_{tier}_{d}_v1.png").convert("RGBA"))
        if tier == "p5":      # P5 Long Văn: đen tuyền (AD), viền lam hệ tách khỏi giáp
            src, n_steel, n_trim, info = tone_p5(src, cuts=(0.66, 0.95))   # nữ: ảnh pro vải sáng hơn -> nâng tỉ lệ đen để 1x ~60 % đen
            print(f"   tone P5: ngưỡng vải / tỉ lệ đen-#4A5A78-#9AA3AD {info}")
        else:                 # P6 Thiên Tướng: trắng ngà + vàng giữ nguyên, chỉ tăng viền lam hệ
            src, n_steel, n_trim = tone(src, KLASS, steel=False)
        old = np.asarray(Image.open(A / f"buoc2/work/rgba/{HERO}_{d}_rig_v1.png").convert("RGBA"))
        H, W = src.shape[:2]
        head = poly_mask(src.shape, next(p for p in SPEC.DIRS[d]["parts"] if p["name"] == "head")["poly"])
        rgb = src[..., :3].astype(float)
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        mx, mn = rgb.max(-1), rgb.min(-1)
        op = src[..., 3] > 0
        yy = np.arange(H)[:, None].repeat(W, 1)
        xx = np.arange(W)[None, :].repeat(H, 0)
        zone = head & op & (yy < HELM_CUT[d])
        dark = mx < 95
        sat = (mx - mn) / np.maximum(mx, 1)
        skin = (r > 165) & (g > 95) & (b > 85) & (r - b > 40) & (sat > 0.18)
        eye_white = mn > 215
        lab, n = ndimage.label(zone & (skin | eye_white))
        face = np.zeros_like(zone)
        if n:
            sizes = ndimage.sum(lab > 0, lab, range(1, n + 1))
            big = 1 + np.argmax(sizes)
            if sizes[big - 1] > 12000:                     # hướng up: chỉ thấy tai / gáy -> không có mặt
                face = lab == big
                face = ndimage.binary_closing(face, structure=np.ones((3, 3)), iterations=14)
                face = ndimage.binary_fill_holes(face) & zone
        if d == "up":            # nhìn từ sau: không có mặt (mái mũ thép sáng dễ bị nhận nhầm là lòng trắng mắt)
            face[:] = False
        core = zone & ~face & ~dark
        dh = ndimage.distance_transform_edt(~core)
        df = ndimage.distance_transform_edt(~face) if face.any() else np.full((H, W), 1e9)
        helm = zone & ~face & (~dark | (dh <= df) | (df > 14))
        if d in TAILS:                                     # đuôi khăn thò ra ngoài đa giác head
            x0, x1, y1 = TAILS[d]
            blue = (b > r + 15) & (b > 70)
            reg = op & ~head & (xx >= x0) & (xx < x1) & (yy < y1) & (blue | dark)
            grow = ndimage.binary_propagation(helm & ndimage.binary_dilation(reg, iterations=2) | (reg & helm),
                                              mask=reg | helm)
            helm |= grow & reg
        lab, n = ndimage.label(helm)
        if n:
            sizes = ndimage.sum(helm, lab, range(1, n + 1))
            helm = np.isin(lab, 1 + np.nonzero(sizes > 300)[0])
        # mép dưới khăn / đuôi khăn thò quá đường cổ vài px: nhận điểm tối hoặc lam sát khăn (≤ 6 px), lặp để lan dọc đuôi
        blue_or_dark = dark | ((b > r + 15) & (b > 70))
        below = op & ((yy >= HELM_CUT[d]) | ~head) & (yy < HELM_CUT[d] + 25) & blue_or_dark
        if d == "up":    # nữ hướng up: ngay dưới gáy là dải viền lam cổ áo -> chỉ nhận nét tối sát gáy (≤ 10 px)
            below = op & ((yy >= HELM_CUT[d]) | ~head) & (yy < HELM_CUT[d] + 10) & dark
        for _ in range(4):
            helm |= below & ndimage.binary_dilation(helm, iterations=6)
        out = B / "work/rgba"
        helm_rgba = src.copy()
        helm_rgba[~helm, 3] = 0
        face_img = src.copy()
        face_img[helm, 3] = 0
        if d in FACE_FROM_RIG and face.any():
            # P56 nữ side: ảnh pro vẽ đầu lệch tỉ lệ (prep 0,94) -> mặt không trùng mặt rig P1 mà lớp tóc chung bám theo
            # -> thay vùng mặt bằng mặt ảnh rig gốc (cùng nhận diện da + mắt), điểm mặt mới ngoài mặt gốc bỏ đi.
            orb = old[..., :3].astype(float)
            o_r, o_g, o_b = orb[..., 0], orb[..., 1], orb[..., 2]
            omx, omn = orb.max(-1), orb.min(-1)
            osat = (omx - omn) / np.maximum(omx, 1)
            ozone = head & (old[..., 3] > 0) & (yy < HELM_CUT[d])
            oskin = (o_r > 165) & (o_g > 95) & (o_b > 85) & (o_r - o_b > 40) & (osat > 0.18)
            lab2, n2 = ndimage.label(ozone & (oskin | (omn > 215)))
            if n2:
                sz2 = ndimage.sum(lab2 > 0, lab2, range(1, n2 + 1))
                of = lab2 == 1 + np.argmax(sz2)
                of = ndimage.binary_closing(of, structure=np.ones((3, 3)), iterations=14)
                of = ndimage.binary_fill_holes(of) & ozone
                of = ndimage.binary_dilation(of, iterations=10) & ozone & ~helm     # lấy cả nét viền mặt gốc (mũi, cằm)
                face_img[face & ~of & ~helm, 3] = 0
                face_img[of] = old[of]
                print(f"   mặt lấy từ rig gốc: {int(of.sum())} px (bỏ {int((face & ~of & ~helm).sum())} px mặt mới)")
        k = HELM_SCALE[d]
        if d in FACE_FROM_RIG:
            # lỗ kín trong đầu (giữa mũ đã thu / mặt gốc / cổ) -> lấp bằng điểm ảnh rig gốc (tóc gốc), chỉ khi rig có
            sc = scale_about(np.where(helm[..., None], src, 0).astype(np.uint8), k, ((np.nonzero(helm)[1].min() + np.nonzero(helm)[1].max()) / 2, np.nonzero(helm)[0].max())) if k != 1.0 else np.where(helm[..., None], src, 0)
            opq = (face_img[..., 3] > 127) | (sc[..., 3] > 127)
            hole = ndimage.binary_fill_holes(opq) & ~opq & head & (old[..., 3] > 0)
            hole = ndimage.binary_dilation(hole, iterations=2) & head & (old[..., 3] > 0) & (face_img[..., 3] < 255)
            face_img[hole] = old[hole]
            print(f"   lấp lỗ trong đầu bằng rig gốc: {int(hole.sum())} px")
        if k != 1.0 and helm.any():
            hy, hx = np.nonzero(helm)
            helm_rgba = scale_about(helm_rgba, k, ((hx.min() + hx.max()) / 2, hy.max()))
            print(f"   thu mũ {k}: rộng {hx.max() - hx.min() + 1} -> {np.ptp(np.nonzero((helm_rgba[..., 3] > 127).any(0))[0]) + 1} px")
        full_img = Image.fromarray(face_img)
        full_img.alpha_composite(Image.fromarray(helm_rgba))
        full_img.save(out / f"{HERO}_{tier}_{d}_full.png")
        Image.fromarray(face_img).save(out / f"{HERO}_{tier}_{d}_face.png")
        Image.fromarray(helm_rgba).save(out / f"{HERO}_{tier}_{d}_helmonly.png")
        keep = head & (yy < KEEP_Y[d])
        oh = old.copy()
        oh[~keep, 3] = 0
        hair = Image.fromarray(face_img)
        hair.alpha_composite(Image.fromarray(oh))
        hair.save(out / f"{HERO}_{tier}_{d}_hair.png")
        print(f"{d}: mũ {helm.sum()} px, mặt {face.sum()} px; chỉnh tông thép {n_steel} / viền lam {n_trim} px")


if __name__ == "__main__":
    main()
