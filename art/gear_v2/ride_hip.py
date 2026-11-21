"""ride_hip.py — hông người cưỡi của thân trọc v2 (dùng chung make_spec.py / make_spec_cape.py).

Hàng ride_* (anims_common._ride) dời root để HÔNG về đúng yên ngựa (ô 128: (64, 106) = client HERO_HIP). Hông trước
đây = trung bình xương chân rig hero_chien_nam (y ~962 ở khung rig 896×1200), nhưng chân thân trọc v2 dài hơn: y đó
nằm ngang GỐI v2 → người cưỡi ngồi bằng gối, thân lơ lửng trên yên. Hông cưỡi v2 = hông thật: đáy đũng quần đo trên
out/rigsrc/body_<giới>_<hướng>.png (y 920–927 ở cả 3 hướng, 2 giới), x = tâm 2 ống quần ngay dưới đũng; nghiêng = giữa
bề ngang quần ngang hông (2 chân cùng điểm, chân xa lùi bằng rig_build). Mọi lớp (cả tóc / mũ / áo choàng) cùng xương
hông này → cùng một độ dời với thân.
"""
RIDE_HIP_Y = 925
RIDE_FIX = {
    ('nam', 'down'): {'leg_l': 432, 'leg_r': 605}, ('nu', 'down'): {'leg_l': 457, 'leg_r': 603},
    ('nam', 'up'): {'leg_l': 363, 'leg_r': 548}, ('nu', 'up'): {'leg_l': 377, 'leg_r': 533},
    ('nam', 'side'): {'leg_f': 480, 'leg_b': 480}, ('nu', 'side'): {'leg_f': 459, 'leg_b': 459},
}
RIDE_SOLE = {'nam': 1139, 'nu': 1147}   # đáy bàn chân thân trọc hướng trước (khung rig)


def ride_hip(gender):
    """{hướng: {chân: (x, y)}} toạ độ khung rig (trước khi make_spec dời PAD cho tóc / mũ)."""
    return {d: {lg: (x, RIDE_HIP_Y) for lg, x in RIDE_FIX[(gender, d)].items()} for d in ('down', 'side', 'up')}


# Đoạn mã chèn vào spec sinh tự động, ĐẦU vòng `for d, D in DIRS.items():` (trước khi dời PAD): xương hông cưỡi
# "rh_<chân>" (cha = root) + D["ride"] cho rig_build (chân ngồi gắn xương này; cut = bỏ ống đứng dưới hông ở thân).
SPEC_LOOP = '''    # hàng ride_*: xương hông cưỡi (gốc root) + chân ngồi v2 (rig_build D["ride"], art/gear_v2/ride_hip.py)
    _root = next(b for b, (par, _) in D["bones"].items() if par is None)
    for _lg, _q in RIDE_HIP[d].items():
        D["bones"]["rh_" + _lg] = (_root, _q)
    D["ride"] = {"bones": {_lg: "rh_" + _lg for _lg in RIDE_HIP[d]}, "cut": RIDE_CUT, "cut_parts": ["torso"],
                 "shape": "_v2", "z_side": (4, 0)}
'''
