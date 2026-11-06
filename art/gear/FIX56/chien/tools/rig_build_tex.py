"""FIX56/chien/tools/rig_build_tex.py <spec.py> [dir...] — chạy NGUYÊN art/rig/rig_build.py, chỉ bọc cut_parts.
Fill có khoá "texture": (x0, y0, x1, y1) (spec giáp job-local, thân sau tay hướng side) không còn là mảng phẳng màu
"sample" mà có hoa văn lấy từ chính ảnh nguồn:
  - hàng nào hai bên vùng tô (lưng sau tay | bụng trước tay) cùng là dải màu (dây lưng nâu, viền vàng, gấu đỏ)
    -> nối dải ngang qua (lấy màu điểm gần nhất bên trái / phải cùng hàng);
  - còn lại -> lát ô mẫu ngà + vân mây vàng (khung texture) soi gương lặp (không đường nối).
Không sửa rig_build.py (dùng chung các nhánh). Ra giống hệt nhau ở mọi biến thể (face/full/hair/mask) vì
vùng thân y ≥ 728 không đổi giữa các biến thể."""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage

A = Path(__file__).resolve().parents[4]   # art/
sys.path.insert(0, str(A / "rig"))
import rig_build as rb  # noqa: E402

_orig = rb.cut_parts


def _fam(c):
    """họ màu: ivory / brown (dây lưng) / red / gold / other."""
    import colorsys
    h, sa, v = colorsys.rgb_to_hsv(*(np.asarray(c, float) / 255))
    h *= 360
    if v > 150 / 255 and sa < 0.3:
        return "ivory"
    if (h < 15 or h > 340) and sa > 0.45:
        return "red"
    if 30 <= h <= 55 and sa > 0.45 and v > 0.55:
        return "gold"
    if 5 <= h <= 40 and v < 0.55:
        return "brown"
    return "other"


def mirror_tile(v, a, b):
    w = b - a
    t = (v - a) % (2 * w)
    return a + np.where(t < w, t, 2 * w - 1 - t)


def cut_parts(src, parts, line_px):
    out, owner = _orig(src, parts, line_px)
    H, W = src.shape[:2]
    opaque = src[..., 3] > 127
    for i, p in enumerate(parts):
        for f in p.get("fills", []):
            if not f.get("texture") or p["name"] not in out:
                continue
            rgba = out[p["name"]]
            fm = rb.poly_mask((H, W), f["poly"]) & (owner != i) & (rgba[..., 3] > 0) & opaque
            fm &= ~np.all(rgba[..., :3] == rb.OUTLINE, -1)                 # giữ nét viền cắt
            own = (owner == i) & opaque
            good = own & (ndimage.distance_transform_edt(own) > 6)
            lum = src[..., :3].astype(float).mean(-1)
            good &= lum > 60                                               # không lấy nét viền làm màu dải
            x0, y0, x1, y1 = f["texture"]                                  # khung mẫu vân mây vàng
            xl = min(q[0] for q in f["poly"]); xr = max(q[0] for q in f["poly"])
            ys_all = np.nonzero(fm)[0]
            ya, yb = ys_all.min(), ys_all.max()
            base = src[f["sample"][1], f["sample"][0], :3]
            # 1) họ màu mỗi hàng theo điểm lưng gần nhất (bên trái vùng tô)
            fams, cols = [], []
            for y in range(ya, yb + 1):
                L = np.nonzero(good[y, max(0, xl - 60):xl])[0]
                cl = src[y, max(0, xl - 60) + L[-1], :3] if len(L) else base
                fam = _fam(cl)
                low = y > ya + 0.6 * (yb - ya)
                if not (fam == "brown" or (low and fam in ("red", "gold"))):
                    fam, cl = "ivory", base
                fams.append(fam); cols.append(cl)
            # 2) lọc mốt (cửa sổ 13 hàng) -> dải liền, không sọc lẻ
            k = 6
            sm = [max(set(fams[max(0, i - k):i + k + 1]), key=fams[max(0, i - k):i + k + 1].count) for i in range(len(fams))]
            runs, st = [], 0
            for i in range(1, len(sm) + 1):
                if i == len(sm) or sm[i] != sm[st]:
                    runs.append([st, i, sm[st] if i - st >= 8 else "ivory"]); st = i      # dải < 8 hàng -> ngà
            mg = []
            for r_ in runs:                                    # gộp các đoạn liền cùng họ
                if mg and mg[-1][2] == r_[2]:
                    mg[-1][1] = r_[1]
                else:
                    mg.append(r_)
            runs = mg
            n_band = n_tex = 0
            th, tw = y1 - y0, x1 - x0
            psrc = rb.load_rgba(f["texture_src"]) if f.get("texture_src") else src   # ảnh mẫu khác (vd nữ lấy vân mây của nam cùng phẩm)
            patch = psrc[y0:y1, x0:x1]
            pc = patch[..., :3].astype(float)
            pmx, pmn = pc.max(-1), pc.min(-1)
            motif = (patch[..., 3] > 127) & ~((pmx > 150) & ((pmx - pmn) / np.maximum(pmx, 1) < 0.3))
            for a0, a1, fam in runs:
                rows = np.arange(ya + a0, ya + a1)
                if fam == "ivory":
                    col = base
                else:
                    cc = np.array([cols[i] for i in range(a0, a1) if _fam(cols[i]) == fam] or [base])
                    col = np.median(cc, 0).round().astype(np.uint8)
                m = fm.copy(); m[:ya + a0] = False; m[ya + a1:] = False
                rgba[m, :3] = col
                if fam != "ivory":
                    n_band += int(m.sum()); continue
                # 3) đóng dấu vân mây vàng (điểm không phải ngà trong khung mẫu), chỉ khi lọt trọn trong vùng tô
                py, px = np.nonzero(motif)
                n_st = max(1, (len(rows) - 6) // (th + 14))
                if len(rows) < th + 6:
                    continue
                for j in range(n_st):
                    oy = rows[0] + 3 + j * (len(rows) - th - 6) // max(n_st - 1, 1) if n_st > 1 else rows[0] + (len(rows) - th) // 2
                    ox = int((xl + xr) / 2 - tw / 2) + (0 if n_st == 1 else (-14 if j % 2 else 14))
                    yy, xx = py + oy, np.clip(px + ox, 0, W - 1)
                    if m[yy, xx].mean() < 0.97:
                        continue
                    ok = m[yy, xx]
                    rgba[yy[ok], xx[ok], :3] = patch[py[ok], px[ok], :3]
                    n_tex += int(ok.sum())
            print(f"   texture {p['name']}: dải {n_band}, vân mây {n_tex} điểm", file=sys.stderr)
    return out, owner


rb.cut_parts = cut_parts
if __name__ == "__main__":
    rb.main()
