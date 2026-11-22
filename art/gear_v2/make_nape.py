"""make_nape.py: tóc "nape" (phần tóc lộ ra khi đội mũ) từ tóc "full" đã đặt (out/norm/hair2_<g>_full_<kiểu>_<dir>.png).
Giữ pixel tóc NẰM NGOÀI phần mà MỌI mũ v2 cùng giới/hướng đều che (giao các mặt nạ mũ, co vào ERODE px → mép cắt luôn
nằm dưới mũ, không lộ đường cắt), và chỉ dưới đường CUT × chiều cao sọ (mọi mũ đều trùm kín tới đó; đường ngang tai thì lộ mép cắt phẳng sau khăn quấn) → búi / chỏm trên đỉnh không chọc lên mũ.
Mảnh vụn < MIN px bỏ. Mép cắt ngang CUT mờ dần FADE px → mũ nhỏ (khăn quấn) không lộ mép cắt phẳng; mép theo giao các mũ cắt gọn.
Nam: tóc ngắn / búi nằm trong mũ → nape TRỐNG (lọn tóc mai thành mảnh vụn hai bên má). Đuôi ngựa (TAIL) giữ đuôi buông
sau mũ ở hướng nghiêng / lưng (không cắt ngang ở CUT hướng nghiêng nên không có mép phẳng; hướng lưng bỏ tóc hai bên đầu).
Nữ — bỏ tóc ở vùng MẶT (FACE): hướng trước = khung sọ từ đỉnh tới cổ (tóc mái / mép mờ trên trán lộ dưới mũ vải Mưu chỉ che tới
chân tóc), hướng nghiêng = mọi pixel trước tai (FRONT × bề rộng sọ, mặt quay phải: tóc mai che má hiện thành mảng tóc trong lỗ mặt /
khe mắt mũ có mặt nạ — Chiến P6, Xạ P6 — và lọn tóc trước vai lơ lửng dưới mũ hở tai). Mép bỏ mờ FACE_FADE px.
Dùng: python make_nape.py [kiểu...]"""
import glob, os, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
ERODE, CUT, MIN, FADE = 6, 0.30, 150, 22
FRONT, FACE_FADE = 0.44, 6
SIDE_NONE = {'nu_bui_tram', 'nu_bui_mai_bang'}
# tóc ngắn tới vai: hướng trước / lưng phần ngoài mũ chỉ là cung tóc mảnh hai bên đầu (lòi dưới vành mũ) → bỏ hẳn mọi hướng
ALL_NONE = {'nu_bui_tram', 'nu_bui_mai_bang'}
# búi nửa hướng trước: phần ngoài mũ chỉ còn hai lọn tóc mai mảnh buông cạnh má (kiểu tóc vẽ sẵn) → dưới mũ thành hai thanh
# mảnh ôm sát mép mũ từ tai xuống ngực, khe nền giữa lọn / mặt / giáp (tóc bạc / xanh như hai thanh kim loại). Hướng
# nghiêng đã bỏ lọn trước tai (FRONT) → hướng trước bỏ hẳn như vậy (tóc dài sau lưng không lộ ở hướng trước).
DOWN_NONE = {'nu_buoc_nua', 'nam_duoi_ngua'}
# Nam có đuôi tóc buông dưới mũ (user 2026-11-22: đội mũ vẫn lộ đuôi ngựa): giữ tóc ngoài giao các mũ như nữ
TAIL = {'nam_duoi_ngua'}
# Hướng nghiêng: KHÔNG cắt ngang ở CUT (mép ngang không nét viền lộ sau lưng mũ hẹp — Mũ Nho Mưu P4 lưng mũ thẳng đứng:
# mảng tóc buông sau gáy có đỉnh phẳng cắt chéo). Bỏ theo NÉT VẼ của tranh: mảng tóc sáng (ngăn bởi nét viền tối LINE)
# nằm trọn trên dòng CUT (búi tóc) bị bỏ cùng phần nét viền gần nó nhất; mảng đỉnh đầu + tóc buông sau gáy (một mảng liền
# qua dòng CUT) giữ nguyên nét viền của chính nó → đỉnh tóc lộ sau mũ là nét viền dưới búi (đường cong có viền), không phải
# mép cắt. Phần đỉnh đầu trong giao các mũ vẫn bị bỏ như cũ (luôn nằm dưới mọi mũ).
LINE = 100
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
        if g == 'nam' and s not in TAIL: keep[:] = False
        # nữ tóc ngắn tới vai (búi trâm, búi mái bằng), hướng nghiêng: phần tóc ngoài mũ chỉ là mảng tóc mai/bob lòi sau lưng mũ
        # (mũ nghiêng hẹp hơn bề ngang tóc) → mảng tối phẳng; cắt thấp hơn thì thành mảnh lơ lửng dưới mũ → bỏ hẳn (như nam).
        # Búi nửa (tóc dài quá lưng) giữ: đuôi tóc buông dưới mũ tự nhiên.
        if d == 'side' and s in SIDE_NONE: keep[:] = False
        if s in ALL_NONE: keep[:] = False
        if d == 'down' and s in DOWN_NONE: keep[:] = False
        cut_row = ex + t + int(CUT * hh)
        if d == 'side':
            al = full[..., 3] > 127
            # LINE đo trên tông GỐC: hair_tone.py đổi tông out/norm (giữ alpha), bản gốc ở out/norm_pretone
            pre = f'out/norm_pretone/hair2_{g}_full_{st}_{d}.png'
            tone = np.asarray(Image.open(pre)) if os.path.exists(pre) else full
            light = al & (tone[..., :3].astype(int).mean(-1) >= LINE)
            lab, k = nd.label(light)
            objs = nd.find_objects(lab)
            top = [i + 1 for i, o in enumerate(objs) if o is not None and o[0].stop <= cut_row]
            _, (iy, ix) = nd.distance_transform_edt(~light, return_indices=True)
            keep &= ~np.isin(lab[iy, ix], top)   # mảng trên CUT + nét viền / mép mờ gần nó nhất
        else:
            keep[:cut_row] = False
        # đuôi ngựa nam hướng lưng: tóc hai bên đầu (rộng hơn sọ) lòi ra ngoài MỌI mũ thành hai mảng xám mờ cạnh mũ →
        # ngang tầm đầu (trên cổ) chỉ giữ tóc trong bề ngang sọ; đuôi + tóc gáy buông dưới cổ giữ nguyên
        wing = np.zeros((H, W), bool)
        if d == 'up' and s in TAIL:
            wing[:ex + t + hh] = True
            wing[:, exx + x0:exx + x1 + 1] = False
            keep &= ~wing
        if g == 'nu' or s in TAIL: keep &= ~face
        lab, k = nd.label(keep)
        if k:
            sz = nd.sum(keep, lab, range(1, k + 1)); keep = np.isin(lab, 1 + np.nonzero(sz >= MIN)[0])
        # mờ dần chỉ theo đường CUT (mép ngang có thể lộ dưới mũ nhỏ); mép giao-mũ (inter co ERODE px) luôn nằm dưới MỌI mũ
        # → cắt gọn, không mờ (mờ ở đó = tóc nửa trong suốt lộ da đầu dưới vành mũ nào che ít hơn: vệt hồng sau gáy hướng lưng)
        rm = np.zeros((H, W), bool)
        if d != 'side': rm[:cut_row] = True
        ramp = np.clip(nd.distance_transform_edt(~rm) / FADE, 0, 1) if rm.any() else np.ones((H, W))
        if wing.any(): ramp = np.minimum(ramp, np.clip(nd.distance_transform_edt(~wing) / FACE_FADE, 0, 1))
        if (g == 'nu' or s in TAIL) and face.any(): ramp = np.minimum(ramp, np.clip(nd.distance_transform_edt(~face) / FACE_FADE, 0, 1))
        full[..., 3] = np.where(keep, full[..., 3] * ramp, 0).astype(np.uint8)
        Image.fromarray(full).save(f'out/norm/hair2_{g}_nape_{st}_{d}.png')
        print(s, d, int(keep.sum()))
