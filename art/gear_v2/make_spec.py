"""make_spec.py <code> <name_down> <name_side> <name_up> → art/rig/specs/g2/<code>.py dựa trên hero_chien_nam:
src = out/rigsrc/<name>.png, khoá fig_h/feet_y/feet_x theo ảnh rig Nam gốc, bỏ bộ phận vũ khí/công cụ (image)."""
import sys, os, numpy as np
from PIL import Image
from ride_hip import RIDE_HIP_Y, RIDE_SOLE, SPEC_LOOP, ride_hip
code, *names = sys.argv[1:]
os.makedirs('../rig/specs/g2', exist_ok=True)
G = os.path.abspath('out/rigsrc')
FIX = {}
for d in ('down', 'side', 'up'):
    a = np.asarray(Image.open(f'../buoc2/work/rgba/chien_nam_{d}_rig_v1.png'))[..., 3] > 127; ys = np.nonzero(a)[0]
    FIX[d] = (int(ys.max() - ys.min() + 1), int(ys.max()))
head_only = 'hair2' in code or 'helmet' in code
PAD_TOP = 480 if head_only else 0   # = to_rig.py PAD_TOP: khung rig tóc / mũ cao thêm phía trên (lông mũ / búi tóc cao không bị cắt)
# mũ: cả lớp vẽ thấp xuống HEAD_SHIFT px (ô 1x) trong ô 128 → thêm chỗ phía trên cho lông mũ / tua cao (ô thân chỉ còn
# ~14 px trên đỉnh đầu ở khung "cast" cao nhất); client (gear_draw.gd V2_HEAD_SHIFT) vẽ lớp mũ cao lên đúng chừng ấy.
# Riêng hàng "die" từ khung DIE_LIE (đã nằm xuống: đầu sát đáy, lông mũ ngả sang trái ra ngoài ô): thay vì dời xuống thì
# dời sang PHẢI HEAD_SHIFT px (bù bằng xương gốc); client dời ngược lại đúng khung đó.
# Tóc: búi / đuôi đã vừa ô, tóc dài chạm đáy nếu dời → không dời.
HEAD_SHIFT = 24 if 'helmet' in code else 0
DIE_LIE = 3   # = gear_draw.gd V2_DIE_LIE
DIE_X = 24 if head_only else 0   # tóc dài / đuôi ngựa cũng ngả ra ngoài ô khi nằm → mọi lớp đầu dời phải ở khung nằm
# hướng "down": xác ngã đầu về bên PHẢI ô → dời sang TRÁI. Mọi hướng: nâng thêm DIE_UP px (đuôi ngựa nằm chạm đáy ô).
DIE_UP = 12   # = gear_draw.gd V2_DIE_UP
# bộ phận được phép của từng món (rig_build.cut_parts frag_nearest). Thắt lưng / dây cổ / ngọc bội: cả lớp đi theo thân
# ('whole'); quần / giày / bao tay: mảng liền phải chạm đa giác chân / tay (thân không có đa giác → không làm mốc được)
ALLOW = {'pants': ['torso', 'leg'], 'boots': ['leg'], 'belt': 'whole', 'neck': 'whole', 'jade': 'whole', 'gloves': ['arm']}
src = dict(zip(('down', 'side', 'up'), names))
# Tay thân trọc v2 (hướng trước / lưng) không trùng đa giác tay của rig hero_chien_nam (tay hero gốc dang xa thân hơn):
# cast hướng lưng tay nữ không giơ, còn "tay ma" đứng yên cạnh hông. Đa giác + xương vai đo trên body_<giới>_<hướng>.png
# (cẳng tay từ dưới mép tay áo tới bàn tay; bắp tay dưới tay áo vẫn thuộc thân như rig gốc). Dùng cho MỌI lớp không phải đầu
# → mọi lớp cùng giới cắt tay giống thân trọc, đi đúng xương tay.
ARM_FIX = {
    ('nu', 'down'): {'arm_l': ([(372, 662), (437, 662), (432, 695), (407, 790), (402, 900), (340, 900), (350, 790)], (400, 662)),
                     'arm_r': ([(620, 670), (705, 650), (735, 900), (675, 900), (662, 805), (632, 700)], (665, 664))},
    ('nam', 'down'): {'arm_l': ([(335, 645), (402, 685), (395, 710), (367, 795), (360, 900), (280, 900), (290, 795)], (362, 660)),
                      'arm_r': ([(640, 695), (735, 665), (760, 900), (690, 900), (665, 800), (645, 710)], (690, 672))},
    ('nu', 'up'): {'arm_l': ([(345, 680), (285, 655), (235, 900), (295, 900), (305, 805), (338, 730)], (315, 662)),
                   'arm_r': ([(560, 680), (620, 655), (670, 900), (610, 900), (600, 805), (567, 730)], (590, 662))},
    ('nam', 'up'): {'arm_l': ([(325, 675), (235, 635), (195, 880), (260, 880), (285, 780), (315, 710)], (280, 650)),
                    'arm_r': ([(585, 675), (675, 635), (715, 880), (650, 880), (625, 780), (595, 710)], (630, 650))},
    # nghiêng: tay gần (arm_n) của rig gốc trùm từ khuỷu xuống tận ống quần, còn tay thân trọc v2 cao hơn (cẳng tay từ mép
    # tay áo ~y645 tới bàn tay ~y880) → vung tay (atk / cast / gather) bê theo cả một khối quần / áo hình chữ nhật.
    # Đa giác ôm sát cẳng tay + bàn tay v2, xương ở vai (dưới tay áo). arm_f vẫn là copy_of arm_n.
    # Đa giác dò tự động trên body_<giới>_side (vùng da liền của cẳng tay + bàn tay, nới 11 px = nét viền ~9 px + 2 px,
    # mép trái / phải từng hàng, rút gọn): bản tay vẽ trước đó cắt QUA nét viền mép sau cẳng tay (x ~370) → một dải nét
    # viền ở lại trên thân, vung tay (walk khung 4–5) thành viền kép mờ sau cánh tay; mép trước lấn ~8 px vạt áo.
    ('nam', 'side'): {'arm_n': ([(365, 644), (362, 668), (362, 703), (368, 739), (371, 750), (374, 751), (374, 762), (380, 781), (380, 827), (386, 854), (391, 864), (397, 868), (441, 872), (443, 874), (469, 874), (471, 872), (470, 836), (478, 835), (478, 830), (484, 829), (484, 802), (476, 780), (460, 762), (456, 754), (452, 691), (448, 669), (437, 662), (418, 656), (387, 654), (387, 644)], (414, 628))},
    ('nu', 'side'): {'arm_n': ([(380, 640), (378, 726), (389, 798), (385, 812), (385, 861), (387, 875), (391, 884), (398, 886), (407, 899), (428, 902), (454, 902), (454, 878), (468, 876), (468, 826), (461, 806), (450, 788), (454, 741), (453, 690), (456, 675), (456, 646), (440, 642), (403, 640)], (416, 623))},
}
# Chân nghiêng thân trọc NỮ: tranh vẽ hai chân khép sát, bàn chân sau che gần hết bàn chân trước (chỉ lộ mũi chân), toàn bộ
# cụm chân nằm trong x 358–543 (khung rig). Đa giác chân rig hero_chien_nam là thế đứng dạng (leg_b x 338–488, leg_f x
# 518–672, xương hông x 420 / 575, rig_build còn kéo 2 chân lại "leg_squeeze") → leg_f của nữ chỉ còn MŨI CHÂN / mũi giày,
# quay quanh hông x 575 nằm ngoài chân: đi / chém / ngã thì mũi giày tách thành cục tròn trước bàn chân (giày P2 / P4 /
# P5), mũi chân trần lòi ra trước / gót lòi sau giày (P1 / P3 / P6). Giày nam vừa vì chân nam vẽ dạng đúng đa giác.
# Sửa (mọi lớp không phải đầu của nữ — chỉ thân / quần / giày có điểm ảnh dưới y 1000): cả cụm chân vẽ sẵn = leg_b (một
# khối, không mảnh nào tách), quay quanh hông thật (x 455 = giữa bề ngang quần ngang hông, y 952 như rig gốc);
# leg_f = bản sao leg_b tô tối nằm SAU (như arm_f), cùng điểm xoay → đứng yên trùng khít, bị che hết (tranh giữ nguyên);
# bước đi / chém / ngã thì chân sau lộ ra phía đối diện như chân thứ hai. Mọi lớp cùng cắt + cùng xương → giày / quần
# luôn trùm đúng bàn chân thân trọc.
LEG_FIX = {('nu', 'side'): {'main': 'leg_b', 'copy': 'leg_f', 'bone': (455, 952), 'darken': 0.78, 'z': 0,
                            'poly': [(250, 1000), (700, 1000), (700, 1260), (250, 1260)],
                            'fills': [{'poly': [(372, 945), (532, 945), (532, 1004), (372, 1004)], 'sample': (455, 1015)}]}}
# chỗ trống sau tay (nghiêng) khi tay vung đi: tô phẳng màu áo (trên vạt áo) / màu quần (dưới) lấy mẫu trên thân.
# Không "inpaint": lan màu kéo theo viền hồng tím ở mép ảnh thân → vệt tím trên hông.
# Vùng tô phải TRÙM HẾT đa giác arm_n: chỗ nào của tay không được tô thì thân thủng một lỗ, rig_build kẻ viền quanh lỗ
# → vạch tối dọc ngắn ngang eo sau cổ tay khi tay vung đi (walk khung 1–3; trước đây góc x 478–486, y 780–805 hở).
TORSO_FILL = {('nam', 'side'): [{"poly": [(356, 636), (490, 636), (490, 805), (356, 805)], "sample": (500, 760)},
                                {"poly": [(356, 805), (490, 805), (490, 882), (356, 882)], "sample": (530, 850)}],
              ('nu', 'side'): [{"poly": [(372, 632), (474, 632), (474, 810), (372, 810)], "sample": (495, 720)},
                               {"poly": [(372, 810), (474, 810), (474, 908), (372, 908)], "sample": (520, 870)}]}
# Đầu / cổ / vai. Đa giác "head" kế thừa từ hero_chien_nam có mép dưới chạy QUA VAI thân trọc v2 (hướng trước: qua cổ áo
# + dốc vai phải; nghiêng: ngang đỉnh tay áo; lưng: khoét chữ U vào lưng áo) → rig_build kẻ viền cắt thành vệt nâu đậm
# ngang vai, dốc vai đi theo xương đầu (bị xén phẳng). Đo trên out/rigsrc/body_<giới>_<hướng>.png: mép dưới đa giác đầu
# bám ngay DƯỚI nét viền cằm (trước), gáy → dưới quai hàm (nghiêng), chân gáy (lưng), nằm TRÊN cổ áo; bề ngang = bề
# ngang đầu (cả tai) ± 25 px → vai, cổ áo, lưng áo, giáp vai thuộc thân. Mép cắt không kẻ viền (cut_outline False): nét
# cằm có sẵn trong tranh; qua da cổ (nghiêng / lưng) thì liền mạch.
#   "fill": thân tô màu da cổ (lấy mẫu dưới mép cắt) vào dải ngay TRÊN mép cắt, nằm sau đầu → đầu nhún / nghiêng (idle,
#           walk, cast, hurt) không hở khe ở cổ.
#   "pad" (nghiêng): bộ phận "pad" của rig gốc (vai, z trên tay gần) phủ x 340–540, y 560–728: cắt ngang tay áo v2 và lấy
#           mất đầu cẳng tay (dưới gấu tay áo, phải đi theo arm_n). Thay bằng đúng ống tay áo v2 (vai → gấu tay áo).
#           pad / thân cùng xương "body", không bao giờ tách → mép giáp không kẻ viền (rig_build "no_cut_with").
HEAD_FIX = {
    ('nam', 'down'): {
        'head': [(310, -2000), (745, -2000), (745, 468), (640, 468), (630, 471), (615, 482), (600, 490), (585, 499),
                 (565, 501), (545, 506), (520, 509), (490, 506), (470, 500), (460, 495), (445, 490), (430, 479), (415, 468),
                 (310, 468)],
        'fill': {'poly': [(415, 440), (640, 440), (640, 468), (630, 471), (615, 482), (600, 490), (585, 499), (565, 501),
                          (545, 506), (520, 509), (490, 506), (470, 500), (460, 495), (445, 490), (430, 479), (415, 468)],
                 'sample': (525, 525)}},
    ('nu', 'down'): {
        'head': [(334, -2000), (755, -2000), (755, 470), (610, 470), (600, 473), (585, 479), (565, 485), (550, 489),
                 (535, 491), (520, 489), (500, 483), (480, 476), (465, 470), (334, 470)],
        'fill': {'poly': [(465, 440), (610, 440), (610, 470), (600, 473), (585, 479), (565, 485), (550, 489), (535, 491),
                          (520, 489), (500, 483), (480, 476), (465, 470)], 'sample': (540, 505)}},
    ('nam', 'up'): {
        'head': [(220, -2000), (702, -2000), (702, 471), (220, 471)],
        'fill': {'poly': [(385, 440), (540, 440), (540, 471), (385, 471)], 'sample': (460, 478)}},
    ('nu', 'up'): {
        'head': [(233, -2000), (693, -2000), (693, 478), (233, 478)],
        'fill': {'poly': [(400, 445), (525, 445), (525, 478), (400, 478)], 'sample': (460, 488)}},
    ('nam', 'side'): {
        'head': [(265, -2000), (684, -2000), (684, 450), (630, 450), (615, 465), (600, 475), (580, 481), (560, 485),
                 (540, 486), (520, 481), (500, 476), (424, 462), (415, 458), (405, 454), (395, 450), (265, 450)],
        'fill': {'poly': [(424, 430), (630, 430), (630, 450), (615, 465), (600, 475), (580, 481), (560, 485), (540, 486),
                          (520, 481), (500, 476), (424, 462)], 'sample': (480, 478)},
        'pad': [(320, 470), (450, 470), (465, 530), (482, 600), (476, 640), (468, 680), (440, 670), (397, 661),
                (353, 655), (320, 655)]},
    ('nu', 'side'): {
        'head': [(264, -2000), (670, -2000), (670, 450), (612, 450), (605, 462), (595, 474), (585, 481), (560, 481),
                 (540, 480), (520, 476), (500, 471), (488, 466), (418, 456), (412, 450), (264, 450)],
        'fill': {'poly': [(418, 430), (612, 430), (612, 450), (605, 462), (595, 474), (585, 481), (560, 481), (540, 480),
                          (520, 476), (500, 471), (488, 466), (418, 456)], 'sample': (455, 472)},
        'pad': [(330, 470), (440, 470), (460, 525), (478, 570), (482, 612), (474, 668), (447, 662), (413, 652),
                (370, 648), (330, 648)]},
}
gender = 'nu' if ('_nu_' in code or code.endswith('_nu')) else 'nam'
ARM = {} if head_only else {d: v for (g, d), v in ARM_FIX.items() if g == gender}
TFILL = {} if head_only else {d: v for (g, d), v in TORSO_FILL.items() if g == gender}
HEADFIX = {} if head_only else {d: v for (g, d), v in HEAD_FIX.items() if g == gender}
LEGS = {} if head_only else {d: v for (g, d), v in LEG_FIX.items() if g == gender}
# Cưỡi ngựa (hàng ride_*): hông cưỡi = hông thật thân trọc v2 (ride_hip.py), mọi lớp cùng xương hông.
RIDE_HIP = ride_hip(gender)
slot = code.split('_')[1]
# Chân ngồi (rig_build.draw_ride_leg) CHỈ ở lớp có chân: thân trọc (quần đùi + cẳng + bàn chân trần), quần (đùi + cẳng,
# không giày), giày (chỉ bàn chân). Màu lấy trên điểm ảnh chân của chính lớp (ảnh rigsrc hướng trước), theo dải dọc
# của chân thân trọc: đùi = 0–40 % từ hông xuống đế, cẳng = 55–78 %, bàn chân = 18 % cuối. Lớp khác (mũ, tóc, áo
# choàng, giáp, đai, bao tay, dây cổ, ngọc bội): None → không có chân ngồi (trước đây mọi lớp đều vẽ cặp chân đỏ của
# hero_chien_nam). Thân trọc / quần: phần ống đứng dưới hông (nằm trong bộ phận thân) bỏ ở hàng ride_* (rig_build "cut").


def _dominant(px):
    """"#sáng/#bóng" của vùng (bỏ nét viền #2A1A12 và điểm gần màu viền — không lọc theo độ sáng: giày đen cũng là màu):
    sáng = ô màu (8 mức/kênh) nhiều điểm nhất, lấy trung bình; bóng = như thế trong các điểm tối hơn rõ mà cùng sắc
    (tỉ lệ r:g:b gần nhau) — không có thì bóng = sáng × 0,8 (rig_build._shade xoay sắc: da / vải nhạt thành cam)."""
    px = px[:, :3].astype(int)
    px = px[np.abs(px - (0x2A, 0x1A, 0x12)).sum(1) > 45]
    if len(px) < 200:
        return None
    def top(p):
        q = p >> 5
        key = q[:, 0] * 64 + q[:, 1] * 8 + q[:, 2]
        return p[key == np.bincount(key).argmax()].mean(0)
    hx = lambda m: '#%02X%02X%02X' % tuple(int(round(v)) for v in m)
    lit = top(px)
    ch = lambda p: p / np.maximum(p.sum(-1, keepdims=True), 1)
    dk = px[(px.mean(1) < lit.mean() - 25) & (np.abs(ch(px) - ch(lit)).max(-1) < 0.05)]
    return hx(lit) + '/' + hx(top(dk) if len(dk) >= 0.08 * len(px) else lit * 0.8)


def _ride_colors():
    if slot not in ('body', 'pants', 'boots'):
        return None
    a = np.asarray(Image.open(f'{G}/{names[0]}.png').convert('RGBA'))
    # chỉ điểm bên trong hình (cách nền trong suốt > 12 px ảnh gốc): bỏ nét viền ngoài (~9 px) và viền khử răng cưa
    m = a[..., 3] > 200
    for _ in range(12):
        m = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
    a = np.where(m[..., None], a, 0)
    sole = RIDE_SOLE[gender]; L = sole - RIDE_HIP_Y
    def band(t0, t1):
        y0, y1 = int(RIDE_HIP_Y + t0 * L), int(RIDE_HIP_Y + t1 * L)
        blk = a[y0:y1, 330:720].reshape(-1, 4)
        return blk[blk[:, 3] > 200]
    if slot == 'boots':
        px = a.reshape(-1, 4)
        return {'boot': _dominant(px[px[:, 3] > 200])}
    thigh, shin, foot = band(0, 0.40), band(0.55, 0.78), band(0.82, 1.0)
    if slot == 'body':
        return {'pants': _dominant(thigh), 'shin': _dominant(shin), 'boot': _dominant(foot)}
    # quần ngắn / không phủ cẳng → cẳng không vẽ (lộ cẳng thân trọc / giày)
    # mật độ điểm ảnh mỗi hàng ở dải cẳng < 30 % dải đùi
    return {'pants': _dominant(thigh), 'shin': _dominant(shin) if len(shin) / 0.23 >= 0.3 * len(thigh) / 0.40 else None}


RIDE_COLORS = _ride_colors()
RIDE_CUT = RIDE_HIP_Y if slot in ('body', 'pants') else None


def _gear_fill(f):
    """Vùng tô sau tay (TORSO_FILL, nghiêng) của lớp giáp. Điểm mẫu cố định đo trên thân trọc (áo (500,760), quần
    (530,850)) rơi vào nét viền gấu áo dài → cả mảng tô màu viền (khấc tối ở mép dưới vạt áo khi tay vung đi); lan màu điểm
    gần nhất (inpaint) thì kéo màu viền vàng / gương ngực / tay áo vào giữa vạt áo. → điểm mẫu = màu chủ đạo của vạt áo
    NGAY QUANH chỗ bị tay che (trong 30 px quanh vùng tô, ngoài đa giác tay / ống tay áo / đầu, bỏ nét viền, chỉ điểm bên
    trong hình), lấy điểm gần tâm vùng tô nhất. Vùng tô trống → giữ nguyên; quanh đó không có vạt áo → rig_build lan màu."""
    from PIL import ImageDraw
    from scipy import ndimage
    a = np.asarray(Image.open(f'{G}/{names[1]}.png').convert('RGBA')).astype(int)
    H, W = a.shape[:2]
    def pm(poly):
        im = Image.new('L', (W, H), 0); ImageDraw.Draw(im).polygon([tuple(q) for q in poly], fill=255)
        return np.asarray(im) > 0
    hf = HEAD_FIX[(gender, 'side')]
    arm = pm(ARM_FIX[(gender, 'side')]['arm_n'][0]) & ~pm(hf['pad'])
    reg = pm(f['poly']) & arm & (a[..., 3] > 127)
    if reg.sum() < 100:
        return f
    inner = ndimage.binary_erosion(a[..., 3] > 200, iterations=6)
    notline = inner & (np.abs(a[..., :3] - (0x2A, 0x1A, 0x12)).sum(-1) > 45)
    near = ndimage.binary_dilation(reg, iterations=30) & ~arm & ~pm(hf['pad']) & ~pm(hf['head'])
    ring = near & notline & (a[..., :3].mean(-1) > 60)
    ys, xs = np.nonzero(ring)
    if len(ys) < 150:
        # vải tối (lá giáp đen Chiến nữ P5, vạt dưới Chiến P3 / Mưu P2 / P5…): lọc độ sáng > 60 bỏ hết điểm vải → trước
        # đây "inpaint" lan màu điểm sáng gần nhất (mảng xám / nâu phẳng sau tay). Lấy màu chủ đạo không lọc độ sáng và
        # vẫn chép hoa văn (rig_build.clone_fill: chu kỳ hoặc soi gương vải liền kề)
        ring = near & notline
        ys, xs = np.nonzero(ring)
        if len(ys) < 150:
            return dict(f, inpaint=True)
    q = a[ys, xs, :3] >> 5
    key = q[:, 0] * 64 + q[:, 1] * 8 + q[:, 2]
    sel = key == np.bincount(key).argmax()
    cy, cx = [float(v.mean()) for v in np.nonzero(reg)]
    i = np.argmin(np.where(sel, (xs - cx) ** 2 + (ys - cy) ** 2, 1e18))
    # clone: rig_build.clone_fill chép hoa văn vải quanh đó vào vùng tô; điểm mẫu (màu chủ đạo) chỉ còn là màu dự phòng
    return {'poly': f['poly'], 'sample': (int(xs[i]), int(ys[i])), 'clone': True}


if slot == 'armor' and 'side' in TFILL:   # lớp khác: thân không có điểm nào dưới tay (găng / quần / đai…) → tô bù không đổi gì
    TFILL = dict(TFILL, side=[_gear_fill(f) for f in TFILL['side']])
open(f'../rig/specs/g2/{code}.py', 'w').write(f'''"""Spec sinh tự động (art/gear_v2/make_spec.py): lớp trang bị v2 cắt theo rig hero_chien_nam."""
import copy, importlib.util
from pathlib import Path
_p = Path(__file__).resolve().parents[1] / "hero_chien_nam.py"
_s = importlib.util.spec_from_file_location("base", _p); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
globals().update({{k: v for k, v in vars(_m).items() if k.isupper()}})
CODE = "{code}"
ANIMS = _m.ANIMS
DIRS = copy.deepcopy(_m.DIRS)
SRC = {src!r}
FIX = {FIX!r}
HEAD_ONLY = {head_only!r}
ARM = {ARM!r}   # make_spec.ARM_FIX: đa giác + xương tay theo thân trọc v2
TFILL = {TFILL!r}   # make_spec.TORSO_FILL
HEADFIX = {HEADFIX!r}   # make_spec.HEAD_FIX: mép dưới đầu theo cằm / gáy, dải da cổ sau đầu, ống tay áo (pad)
LEGS = {LEGS!r}   # make_spec.LEG_FIX: chân nghiêng nữ = 1 cụm + bản sao tối phía sau
ARM_NOCUT = {slot != 'body'!r}   # lớp trang bị (không phải thân trọc): tay gần không kẻ viền cắt với thân / ống tay áo
RIDE_COLORS = {RIDE_COLORS!r}   # make_spec._ride_colors: màu chân ngồi của chính lớp (None = lớp không có chân)
RIDE_HIP = {RIDE_HIP!r}   # ride_hip.py: hông cưỡi (hông thật thân trọc v2)
RIDE_CUT = {RIDE_CUT!r}   # hàng ride_*: bộ phận thân bỏ điểm ảnh dưới đường này (ống đứng)
PAD_TOP = {PAD_TOP}
PAD_X = {300 if head_only else 0}
HEAD_SHIFT = {HEAD_SHIFT}
DIE_LIE = {DIE_LIE}
DIE_X = {DIE_X}
DIE_UP = {DIE_UP}
HEIGHT4 = (96 * 2 - 2 * 4) * 2   # = rig_build.HEIGHT4 (4 px ô render = 1 px ô 1x)
if DIE_X:
    def _undo(fn, root, dx):
        def f(i, nf, role):
            fr = fn(i, nf, role); fr = dict(fr); bs = dict(fr.get("bones", {{}}))
            if i >= DIE_LIE:
                t = dict(bs.get(root, {{}})); t["y"] = t.get("y", 0.0) - HEAD_SHIFT - DIE_UP; t["x"] = t.get("x", 0.0) + dx
                bs[root] = t; fr["bones"] = bs
            return fr
        return f
    ANIMS = {{d: dict(A) for d, A in ANIMS.items()}}
    for d, A in ANIMS.items():
        root = next(b for b, (par, _) in DIRS[d]["bones"].items() if par is None)
        nf, fps, loop, fn = A["die"]; A["die"] = (nf, fps, loop, _undo(fn, root, -DIE_X if d == "down" else DIE_X))
if HEAD_SHIFT:
    # hàng ride_*: anims_common._ride đặt root TUYỆT ĐỐI = yên - hông; hông của lớp mũ đã thấp HEAD_SHIFT px (cả lớp dời
    # xuống) → root bị nâng thêm HEAD_SHIFT, xoá mất độ hạ của mũ (client vẫn vẽ cao lên V2_HEAD_SHIFT → mũ bay trên đầu,
    # lông mũ chạm mép trên ô). Trả lại HEAD_SHIFT cho root như các hàng khác.
    def _ride_keep(fn, root):
        def f(i, nf, role):
            fr = dict(fn(i, nf, role)); bs = dict(fr.get("bones", {{}}))
            t = dict(bs.get(root, {{}})); t["y"] = t.get("y", 0.0) + HEAD_SHIFT
            bs[root] = t; fr["bones"] = bs
            return fr
        return f
    ANIMS = {{d: dict(A) for d, A in ANIMS.items()}}
    for d, A in ANIMS.items():
        root = next(b for b, (par, _) in DIRS[d]["bones"].items() if par is None)
        for a in ("ride_idle", "ride_walk"):
            nf, fps, loop, fn = A[a]; A[a] = (nf, fps, loop, _ride_keep(fn, root))
for d, D in DIRS.items():
{SPEC_LOOP}    if not HEAD_ONLY and CODE.startswith("g2_armor_") and d in ("down", "up"):
        # giáp hướng trước / sau: vạt giáp hai bên hông nằm trong đa giác tay của rig → điểm trong bề ngang thân hero gốc
        # (theo từng hàng) trả về thân, không thì giơ tay (cast) xé mảng giáp lộ áo lót (rig_build.cut_parts body)
        D["body_src"] = D["src"]
    D["src"] = "{G}/" + SRC[d] + ".png"
    D["fig_h"], D["feet_y"] = FIX[d]
    if PAD_TOP:   # ảnh nguồn có thêm PAD_TOP hàng trống phía trên → dời mọi toạ độ y của rig xuống tương ứng
        X, Y = PAD_X, PAD_TOP          # = to_rig.py: khung rig rộng thêm PAD_X mỗi bên, cao thêm PAD_TOP phía trên
        D["feet_y"] += Y - round(HEAD_SHIFT * 4 * D["fig_h"] / HEIGHT4)
        D["feet_x"] += X
        D["bones"] = {{b: (par, (q[0] + X, q[1] + Y)) for b, (par, q) in D["bones"].items()}}
        if D["ride"]["cut"] is not None:
            D["ride"]["cut"] += Y
        for p in D["parts"]:
            if p.get("poly"):
                p["poly"] = [(q[0] + X, q[1] + Y) for q in p["poly"]]
            p.pop("fills", None)   # chỉ có ở lớp đầu (HEAD_ONLY) → không cắt theo bộ phận, bỏ vùng lấp
    D["parts"] = [p for p in D["parts"] if not p.get("image")]
    for p in D["parts"]:
        if p.get("name") in ARM.get(d, {{}}):
            p["poly"], b = ARM[d][p["name"]]
            p.pop("fills", None)
            D["bones"][p["name"]] = (D["bones"][p["name"]][0], b)
        if p.get("name") == "torso" and d in TFILL:
            p["fills"] = TFILL[d]
    if d in LEGS:   # make_spec.LEG_FIX: cụm chân vẽ sẵn = 1 bộ phận, chân kia = bản sao tối phía sau, cùng điểm xoay
        _L = LEGS[d]
        for p in D["parts"]:
            if p.get("name") == _L["main"]:
                p["poly"] = _L["poly"]; p["fills"] = _L["fills"]
            elif p.get("name") == _L["copy"]:
                p.pop("poly", None); p.pop("fills", None)
                p.update(copy_of=_L["main"], darken=_L["darken"], z=_L["z"])
        for _b in (_L["main"], _L["copy"]):
            D["bones"][_b] = (D["bones"][_b][0], _L["bone"])
    if d in HEADFIX:   # lớp không phải đầu: đầu cắt theo cằm / gáy, vai + cổ áo thuộc thân (make_spec.HEAD_FIX)
        for p in D["parts"]:
            if p.get("name") == "head":
                p["poly"] = HEADFIX[d]["head"]; p["cut_outline"] = False; p.pop("fills", None)
            elif p.get("name") == "pad":
                p["poly"] = HEADFIX[d]["pad"]; p["no_cut_with"] = ["torso"] + (["arm_n"] if ARM_NOCUT else []); p.pop("fills", None)
            elif p.get("name") == "arm_n" and ARM_NOCUT:
                # lớp trang bị: mép đa giác tay (đo trên tay trần thân trọc) cắt qua tay áo dài / vạt giáp → không kẻ viền
                # cắt với thân / ống tay áo (vạch tối ngắn trên vạt giáp nghiêng). Thân trọc giữ viền cắt: đa giác ôm sát
                # nét viền tay có sẵn, viền cắt trùng nét đó (bỏ đi thì mép cẳng tay mảnh đi khi vung qua áo)
                p["no_cut_with"] = ["torso", "pad"]
            elif p.get("name") == "torso":
                p["fills"] = list(TFILL.get(d, [])) + [HEADFIX[d]["fill"]]   # thay dải lấp dưới cằm hero gốc
                p["no_cut_with"] = ["head", "pad"]
        # tay xa (arm_f = bản sao tay gần tô tối, sau thân) chỉ lộ ra từng mẩu không ra hình tay: mảng nâu mờ ở eo (cast
        # khung 2–4, gather 0–1), cục lủng lẳng dưới tay gần (atk 1–2), dải sau lưng (walk 4–5), dưới thân nằm (die).
        # Lớp v2 không có ống tay áo xa / vai xa để ghép thành tay thật → bỏ: tay xa coi như bị thân che.
        D["parts"] = [p for p in D["parts"] if p.get("name") != "arm_f"]
    # rig_build.cut_parts: mảnh vụn → bộ phận có mảng lớn gần nhất; danh sách = bộ phận được phép của món (mảng rời
    # ở bộ phận khác = rác tách lớp → bỏ)
    D["frag_nearest"] = False if HEAD_ONLY else {ALLOW.get(code.split("_")[1], True)!r}
    if HEAD_ONLY:
        # tóc / mũ: KHÔNG cắt theo bộ phận cơ thể (cắt ngang vai, mất phần ngoài tay, nét viền chéo ở đường cắt):
        # cả lớp đi theo xương đầu; các bộ phận khác rỗng
        for p in D["parts"]:
            p.pop("fills", None)
            if p.get("name") == "head":
                p["poly"] = [(-5000, -5000), (5000, -5000), (5000, 5000), (-5000, 5000)]
        D["parts"].sort(key=lambda p: p.get("name") != "head")
    # vùng "đầu" của rig gốc có cạnh trên sát đỉnh đầu trọc → búi tóc / chóp mũ nhô cao bị cắt phẳng: kéo cạnh trên lên mép ảnh
    for p in D["parts"]:
        if p.get("name") == "head" and p.get("poly"):
            top = min(q[1] for q in p["poly"])
            p["poly"] = [(q[0], -2000 if q[1] == top else q[1]) for q in p["poly"]]
''')
print('spec', code)
