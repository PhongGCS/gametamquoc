"""make_nape.py: tóc "nape" (phần tóc lộ ra khi đội mũ) từ tóc "full" đã đặt (out/norm/hair2_<g>_full_<kiểu>_<dir>.png).
Giữ pixel tóc NẰM NGOÀI phần mà MỌI mũ v2 cùng giới/hướng đều che (giao các mặt nạ mũ, co vào ERODE px → mép cắt luôn
nằm dưới mũ, không lộ đường cắt), và chỉ dưới đường CUT × chiều cao sọ (mọi mũ đều trùm kín tới đó; đường ngang tai thì lộ mép cắt phẳng sau khăn quấn) → búi / chỏm trên đỉnh không chọc lên mũ.
Mảnh vụn < MIN px bỏ. Mép cắt ngang CUT mờ dần FADE px → mũ nhỏ (khăn quấn) không lộ mép cắt phẳng; mép theo giao các mũ cắt gọn.
Nam: tóc ngắn / búi / đuôi ngựa buộc cao đều nằm trong mũ → nape TRỐNG (cắt đuôi ngựa tạo mép phẳng lơ lửng sau mũ,
lọn tóc mai thành mảnh vụn hai bên má).
Nữ — bỏ tóc ở vùng MẶT (FACE): hướng trước = khung sọ từ đỉnh tới cổ (tóc mái / mép mờ trên trán lộ dưới mũ vải Mưu chỉ che tới
chân tóc), hướng nghiêng = mọi pixel trước tai (FRONT × bề rộng sọ, mặt quay phải: tóc mai che má hiện thành mảng tóc trong lỗ mặt /
khe mắt mũ có mặt nạ — Chiến P6, Xạ P6 — và lọn tóc trước vai lơ lửng dưới mũ hở tai). Mép bỏ mờ FACE_FADE px.
Dùng: python make_nape.py [kiểu...]"""
import glob, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
ERODE, CUT, MIN, FADE = 6, 0.30, 150, 22
FRONT, FACE_FADE = 0.44, 6
SIDE_NONE = {'nu_bui_tram', 'nu_bui_mai_bang'}
# tóc ngắn tới vai: hướng trước / lưng phần ngoài mũ chỉ là cung tóc mảnh hai bên đầu (lòi dưới vành mũ) → bỏ hẳn mọi hướng
ALL_NONE = {'nu_bui_tram', 'nu_bui_mai_bang'}
STY = sys.argv[1:] or ['nam_bui_lech', 'nam_duoi_ngua', 'nam_ngan_roi', 'nu_bui_tram', 'nu_bui_mai_bang', 'nu_buoc_nua']


def skull_top_h(g, d):
    """(đỉnh, chiều cao đầu tới cổ, x0, x1 sọ) — như muse_place.skull."""
    al = np.asarray(Image.open(f'out/norm/body_{g}_{d}.png'))[..., 3] > 0
    ys = np.nonzero(al.any(1))[0]; t, b = ys[0], ys[-1]; H = b - t; w = al.sum(1)
    lo, hi = t + int(H * 0.25), t + int(H * 0.55)
    hh = lo + int(np.argmin(w[lo:hi])) - t
    cols = np.nonzero(al[t + int(hh * 0.15):t + int(hh * 0.40)].any(0))[0]
    return t, hh, cols[0], cols[-1]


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
        t, hh, x0, x1 = skull_top_h(g, d)
        bw, bh = Image.open(f'out/norm/body_{g}_{d}.png').size
        ex = H - bh                 # EXTRA phía trên (muse_place)
        exx = (W - bw) // 2         # EXTRA_X mỗi bên
        face = np.zeros((H, W), bool)
        if d == 'down': face[:ex + t + hh, exx + x0:exx + x1 + 1] = True
        if d == 'side': face[:, exx + x0 + int(FRONT * (x1 - x0)):] = True
        keep = (full[..., 3] > 0) & ~inter
        if g == 'nam': keep[:] = False
        # nữ tóc ngắn tới vai (búi trâm, búi mái bằng), hướng nghiêng: phần tóc ngoài mũ chỉ là mảng tóc mai/bob lòi sau lưng mũ
        # (mũ nghiêng hẹp hơn bề ngang tóc) → mảng tối phẳng; cắt thấp hơn thì thành mảnh lơ lửng dưới mũ → bỏ hẳn (như nam).
        # Búi nửa (tóc dài quá lưng) giữ: đuôi tóc buông dưới mũ tự nhiên.
        if d == 'side' and s in SIDE_NONE: keep[:] = False
        if s in ALL_NONE: keep[:] = False
        keep[:ex + t + int(CUT * hh)] = False
        if g == 'nu': keep &= ~face
        lab, k = nd.label(keep)
        if k:
            sz = nd.sum(keep, lab, range(1, k + 1)); keep = np.isin(lab, 1 + np.nonzero(sz >= MIN)[0])
        # mờ dần chỉ theo đường CUT (mép ngang có thể lộ dưới mũ nhỏ); mép giao-mũ (inter co ERODE px) luôn nằm dưới MỌI mũ
        # → cắt gọn, không mờ (mờ ở đó = tóc nửa trong suốt lộ da đầu dưới vành mũ nào che ít hơn: vệt hồng sau gáy hướng lưng)
        rm = np.ones((H, W), bool); rm[ex + t + int(CUT * hh):] = False
        ramp = np.clip(nd.distance_transform_edt(~rm) / FADE, 0, 1)
        if g == 'nu' and face.any(): ramp = np.minimum(ramp, np.clip(nd.distance_transform_edt(~face) / FACE_FADE, 0, 1))
        full[..., 3] = np.where(keep, full[..., 3] * ramp, 0).astype(np.uint8)
        Image.fromarray(full).save(f'out/norm/hair2_{g}_nape_{st}_{d}.png')
        print(s, d, int(keep.sum()))
