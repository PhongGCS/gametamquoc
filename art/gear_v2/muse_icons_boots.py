"""muse_icons_boots.py — icon giày v2 lấy từ ảnh Muse thô đã bake (raw/muse/boots_<hệ>_p<n>.png): hình nghiêng (giữa).
Dùng chung key/panels/icon của muse_icons.py → client/assets/sprites/icon_boots_<hệ>_p<n>.png (quần không có icon: đi theo áo giáp)."""
from muse_icons import H, OUT, icon
for f in sorted((H / 'raw/muse').glob('boots_*_p*.png')):
    icon(f, 1, OUT / f'icon_{f.stem}.png', unpink=f.stem != 'boots_muu_p6')
print('ok boots')
