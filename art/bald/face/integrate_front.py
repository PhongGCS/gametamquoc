"""art/bald/face/integrate_front.py — đầu trọc NHÌN THẲNG chính diện (lưới face/raw/front12_v1.png: hàng 1–2 trọc, 3–4 có tóc)
→ căn vào ảnh nguồn rig (khớp bóng đầu trọc cũ trên cổ), thay đầu ở MỌI phẩm (src/<hero>_<tier>_down_bald.png),
→ lớp tóc THUẦN (bản có tóc − bản trọc) ra face/hair_<hero>_down.png (cùng hệ toạ độ rig) cho bald_common.make_hair.
  uv run --python 3.12 --with pillow --with numpy --with scipy python art/bald/face/integrate_front.py"""
import sys, shutil
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
HERE = Path(__file__).resolve().parent
B = HERE.parent
sys.path.insert(0, str(B))
from align import key, neck_y
from make_src import load, poly_mask
H = ["chien_nam", "chien_nu", "muu_nam", "muu_nu", "cung_nam", "cung_nu"]
TIERS = ["p1", "p2", "p3", "p4", "p5", "p6"]
g = Image.open(HERE / "raw/front12_v1.png").convert("RGB")
cw, ch = g.width / 3, g.height / 4

def cell(r, c):
    a = key(np.asarray(g.crop((round(c * cw), round(r * ch), round((c + 1) * cw), round((r + 1) * ch))))).copy()
    lab, n = ndimage.label(a[..., 3] > 0)
    if n > 1:  # chỉ giữ mảng lớn nhất (bỏ mẩu ô bên cạnh) + mảng > 3% (búi tóc / trâm tách rời)
        sz = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        a[~np.isin(lab, [j + 1 for j, z in enumerate(sz) if z > 0.03 * sz.max()]), 3] = 0
    return a

def place(img, s, x, y, shape):
    """đặt img (RGBA) co theo s, góc trên trái tại (x, y) lên nền shape."""
    im = Image.fromarray(img).resize((max(1, round(img.shape[1] * s)), max(1, round(img.shape[0] * s))), Image.LANCZOS)
    out = Image.new("RGBA", (shape[1], shape[0]), (0, 0, 0, 0))
    out.alpha_composite(im, (0, 0)) if False else out.paste(im, (int(x), int(y)), im)
    a = np.asarray(out).copy(); a[..., 3] = np.where(a[..., 3] > 127, 255, 0)
    return a

for i, h in enumerate(H):
    r, c = divmod(i, 3)
    bald, hair = cell(r, c), cell(r + 2, c)
    base = load(B.parent / f"rig/specs/hero_{h}.py")
    D = base.DIRS["down"]; ny = neck_y(h, "down")
    head = next(p for p in D["parts"] if p["name"] == "head")
    sp = B / f"src/{h}_p1_down_bald.png"
    pre = HERE / f"src_prefront/{sp.name}"
    if not pre.exists():
        for t in TIERS:
            shutil.copy(B / f"src/{h}_{t}_down_bald.png", HERE / f"src_prefront/{h}_{t}_down_bald.png")
    o = np.asarray(Image.open(pre).convert("RGBA"))
    pm = poly_mask(o.shape, head["poly"]); pm[ny:] = False
    om = (o[..., 3] > 127) & pm
    om[ny - 30:] = False  # bỏ cổ / cằm sát cổ (ảnh mới có cổ ngắn khác)
    ys, xs = np.nonzero(om)
    # căn: cỡ theo bề ngang HỘP SỌ (hàng 25% chiều cao từ đỉnh), đỉnh trùng đỉnh cũ, tâm sọ trùng tâm sọ cũ
    bm = bald[..., 3] > 127
    bys, bxs = np.nonzero(bm)
    def cranium(m, t, hgt):
        y = int(t + 0.25 * hgt); xx = np.nonzero(m[y])[0]; return xx.min(), xx.max()
    def skinm(a):
        a = a.astype(int)
        return (a[..., 3] > 0) & (a[..., 0] > 170) & (a[..., 1] > 105) & (a[..., 2] > 60) & (a[..., 0] > a[..., 1]) & (a[..., 1] > a[..., 2])
    def chin(sk, t, ylim):
        """cằm: hàng cuối mà bề ngang da ≥ 55% bề ngang da lớn nhất (dưới đó là cổ hẹp / cổ áo)."""
        w = sk[:ylim].sum(1); mx = w[t:ylim].max()
        rows = [y for y in range(t, ylim) if w[y] >= 0.55 * mx]
        return rows[-1]
    oy0 = ys.min(); ox0, ox1 = cranium(om, oy0, ny - oy0)
    by0 = bys.min(); bx0, bx1 = cranium(bm, by0, bys.max() - by0)
    oc = chin(skinm(o) & pm, oy0, ny + 40)
    bc = chin(skinm(bald), by0, bald.shape[0])
    s = (oc - oy0) / (bc - by0)  # đỉnh → cằm khớp đầu cũ (cổ / cổ áo không che miệng); bề ngang để skull.py chuẩn hoá
    x = (ox0 + ox1) / 2 - (bx0 + bx1) / 2 * s
    y = oy0 - by0 * s
    m = place(bald, s, x, y, o.shape)[..., 3] > 0; m[ny - 30:] = False
    best = ((m & om).sum() / max(1, (m | om).sum()), s, x, y)
    iou, s, x, y = best
    nb = place(bald, s, x, y, o.shape)
    nh = place(hair, s, x, y, o.shape)
    # tóc thuần: điểm của bản có tóc mà bản trọc không có, hoặc khác màu rõ (mái / tóc mai đè lên trán)
    d = np.sqrt(((nh[..., :3].astype(int) - nb[..., :3].astype(int)) ** 2).sum(-1))
    hm = (nh[..., 3] > 0) & ((nb[..., 3] == 0) | (d > 70))
    # lòng mặt (từ lông mày xuống, trong bóng đầu trọc co 7%): không nhận là tóc (vệt mắt / má vẽ lệch), chỉ nhận mép
    sk = skinm(nb)
    brow = next(yy_ for yy_ in range(int(y), o.shape[0]) if (lambda xs_: len(xs_) >= 6 and (nb[yy_, xs_[0]:xs_[-1] + 1, 3] > 0).sum() - sk[yy_, xs_[0]:xs_[-1] + 1].sum() >= 3)(np.nonzero(sk[yy_])[0]))
    inner = ndimage.binary_erosion(nb[..., 3] > 0, np.ones((3, 3)), iterations=max(3, int(0.07 * (nb[..., 3] > 0).any(0).sum())))
    face = inner.copy(); face[:brow - 4] = False
    hm &= ~face
    low = hm.copy(); low[:brow] = False  # dưới lông mày: bỏ nét mảnh (quai hàm vẽ lệch), giữ tóc mai / bím dày
    hm = (hm & ~low) | ndimage.binary_opening(low, np.ones((9, 9)))
    hm = ndimage.binary_opening(hm, np.ones((3, 3)))
    lab, n = ndimage.label(hm)
    if n:
        sz = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        hm = np.isin(lab, [j + 1 for j, z in enumerate(sz) if z > 400])
    hair_only = np.zeros_like(nh); hair_only[hm] = nh[hm]
    Image.fromarray(hair_only).save(HERE / f"hair_{h}_down.png")
    # thay đầu ở mọi phẩm: xoá đầu cũ (đa giác head trên cổ − 30 + da cằm cũ tới cổ), dán đầu mới tới cằm;
    # dưới cổ − 30 chỉ dán vào chỗ trống / da (cổ áo, vai giáp vẫn đè lên cằm–cổ)
    yy = np.arange(o.shape[0])[:, None]
    oldp1 = B / f"redesign/src_old/{h}_p1_down_bald.png"  # nguồn P0 (giáp P1 cũ) cũng thay đầu
    if not (HERE / f"src_prefront/old_{h}_p1_down_bald.png").exists():
        shutil.copy(oldp1, HERE / f"src_prefront/old_{h}_p1_down_bald.png")
    for t in TIERS + ["old"]:
        srcp = HERE / (f"src_prefront/old_{h}_p1_down_bald.png" if t == "old" else f"src_prefront/{h}_{t}_down_bald.png")
        src = np.asarray(Image.open(srcp).convert("RGBA")).copy()
        sa = src.astype(int)
        sskin = (sa[..., 3] > 0) & (sa[..., 0] > 170) & (sa[..., 1] > 105) & (sa[..., 2] > 60) & (sa[..., 0] > sa[..., 1]) & (sa[..., 1] > sa[..., 2])
        top = pm & (yy < ny - 30)
        chin = pm & (yy >= ny - 30) & (yy < ny + 40) & sskin
        src[top | chin, 3] = 0
        newp = nb[..., 3] > 0
        put = newp & (top | ((yy >= ny - 30) & (yy < ny + 60) & ((src[..., 3] == 0) | chin)))
        src[put] = nb[put]
        Image.fromarray(src).save(oldp1 if t == "old" else B / f"src/{h}_{t}_down_bald.png")
    print(f"{h}: IoU đầu {iou:.3f} s {s:.3f} tóc {int(hm.sum())} px")
