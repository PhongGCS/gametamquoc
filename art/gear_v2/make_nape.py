"""make_nape.py: tóc "nape" (phần tóc lộ ra khi đội mũ) từ tóc "full" đã đặt (out/norm/hair2_<g>_full_<kiểu>_<dir>.png).
Giữ pixel tóc NẰM NGOÀI phần mà MỌI mũ v2 cùng giới/hướng đều che (giao các mặt nạ mũ, co vào ERODE px → mép cắt luôn
nằm dưới mũ, không lộ đường cắt), và chỉ dưới đường CUT × chiều cao sọ (mọi mũ đều trùm kín tới đó; đường ngang tai thì lộ mép cắt phẳng sau khăn quấn) → búi / chỏm trên đỉnh không chọc lên mũ.
Mảnh vụn < MIN px bỏ. Mép cắt mờ dần FADE px (theo khoảng cách tới vùng bỏ) → mũ nhỏ (khăn quấn) không lộ mép cắt phẳng.
Nam: tóc ngắn / búi / đuôi ngựa buộc cao đều nằm trong mũ → nape TRỐNG (cắt đuôi ngựa tạo mép phẳng lơ lửng sau mũ,
lọn tóc mai thành mảnh vụn hai bên má). Dùng: python make_nape.py [kiểu...]"""
import glob, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
ERODE, CUT, MIN, FADE = 6, 0.30, 150, 22
SIDE_NONE = {'nu_bui_tram', 'nu_bui_mai_bang'}
# tóc ngắn tới vai: hướng trước / lưng phần ngoài mũ chỉ là cung tóc mảnh hai bên đầu (lòi dưới vành mũ) → bỏ hẳn mọi hướng
ALL_NONE = {'nu_bui_tram', 'nu_bui_mai_bang'}
STY = sys.argv[1:] or ['nam_bui_lech', 'nam_duoi_ngua', 'nam_ngan_roi', 'nu_bui_tram', 'nu_bui_mai_bang', 'nu_buoc_nua']


def skull_top_h(g, d):
    al = np.asarray(Image.open(f'out/norm/body_{g}_{d}.png'))[..., 3] > 0
    ys = np.nonzero(al.any(1))[0]; t, b = ys[0], ys[-1]; H = b - t; w = al.sum(1)
    lo, hi = t + int(H * 0.25), t + int(H * 0.55)
    return t, lo + int(np.argmin(w[lo:hi])) - t


for s in STY:
    g, st = s.split('_', 1)
    for d in ('down', 'side', 'up'):
        full = np.asarray(Image.open(f'out/norm/hair2_{g}_full_{st}_{d}.png')).copy()
        H, W = full.shape[:2]
        inter = np.ones((H, W), bool)
        for f in glob.glob(f'out/norm/helmet_*_{g}_p*_{d}.png'):
            m = np.asarray(Image.open(f))[..., 3] > 127
            inter &= nd.binary_fill_holes(m) if d == 'up' else m
        inter = nd.binary_erosion(inter, iterations=ERODE)
        t, hh = skull_top_h(g, d)
        ex = H - Image.open(f'out/norm/body_{g}_{d}.png').height   # EXTRA phía trên (muse_place)
        keep = (full[..., 3] > 0) & ~inter
        if g == 'nam': keep[:] = False
        # nữ tóc ngắn tới vai (búi trâm, búi mái bằng), hướng nghiêng: phần tóc ngoài mũ chỉ là mảng tóc mai/bob lòi sau lưng mũ
        # (mũ nghiêng hẹp hơn bề ngang tóc) → mảng tối phẳng; cắt thấp hơn thì thành mảnh lơ lửng dưới mũ → bỏ hẳn (như nam).
        # Búi nửa (tóc dài quá lưng) giữ: đuôi tóc buông dưới mũ tự nhiên.
        if d == 'side' and s in SIDE_NONE: keep[:] = False
        if s in ALL_NONE: keep[:] = False
        keep[:ex + t + int(CUT * hh)] = False
        lab, k = nd.label(keep)
        if k:
            sz = nd.sum(keep, lab, range(1, k + 1)); keep = np.isin(lab, 1 + np.nonzero(sz >= MIN)[0])
        rm = np.ones((H, W), bool); rm[ex + t + int(CUT * hh):] = False; rm |= inter
        ramp = np.clip(nd.distance_transform_edt(~rm) / FADE, 0, 1)
        full[..., 3] = np.where(keep, full[..., 3] * ramp, 0).astype(np.uint8)
        Image.fromarray(full).save(f'out/norm/hair2_{g}_nape_{st}_{d}.png')
        print(s, d, int(keep.sum()))
