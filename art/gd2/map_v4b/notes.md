# GĐ2 đợt B — map vùng 4 (nhánh map_v4b), 2026-11-06

2 biome vùng 4: `hapi_flood` (Đồng Hạ Bi, đồng ngập — Tào Tháo khơi sông ngập Hạ Phì) · `shouchun_palace` (Thọ Xuân, cung ngụy đế Viên Thuật).
Không đụng phần nhánh map_v4 (Từ Châu / Bến Hoài / Mang Đãng). Mọi prop có tiền tố `prop_hapi_*` / `prop_shouchun_*` (`prop_lantern` đã có sẵn → không trùng).
24 file 1x chép vào `client/assets/sprites/` (đã kiểm tên chưa tồn tại). `sprites_entries.json` 24 mục (không sửa sprites.json).

## Terrain 512 liền mép — `tools/terrain_v4b.py` (0 credit, nhiễu tuần hoàn FFT + vẽ quấn vòng, cách của map_v2)
| Biome | Nền | Chi tiết |
|---|---|---|
| hapi_flood | nước đục nông `#6E8087`, chỗ sâu `#4F6B7A`, chỗ cạn `#85A1B0` | gò bùn `#7A5230`/`#8A5A34` viền bùn ướt `#6B4A22`, cỏ úng, gốc lúa ngập nhô khỏi nước, gợn `#95B5BF` |
| shouchun_palace | gạch vàng vuông 64 px `#D4A537` (+`#C9962A`/`#E0B23A`), mạch đồng thau `#A87B2E` | vát sáng/tối cel, hoa văn thoi + 4 vòng mây khắc ở 1/4 số viên (lưới 2×2), vết xước. Không âm dương |
Ghép thử: `sprites/terrain_*_2x2.png` — soát mắt không thấy mép.

## Decal 256 — `tools/decals_v4b.py` (0 credit, helper decals_v2 của map_v2)
hapi_flood_{ripples, debris (rơm/cành trôi), drowned_rice (khóm lúa ngập), planks (ván vỡ trôi)} ·
shouchun_palace_{rug (thảm đỏ viền vàng), coins (tiền vàng, nguyên bảo, ngọc trai), petals (cánh hoa đỏ/hồng), wine (chén đồng đổ + vũng rượu `#8A2034`)}.

## Prop (pivot giữa đáy cách 8 px: đáy = cao ô − 9)
| Biome | File | Ô | Vật 1x | Ghi chú |
|---|---|---|---|---|
| hapi_flood | `prop_hapi_sandbags` | 256 | 236×58 | tường bao cát 3 lớp, chắn nước (đặt nối ngang được, không liền mép) |
| | `prop_hapi_flooded_house` + `_anim` (6 frame 1536×256) | 256 | 240×132 | nhà ngập nửa, mái ngói nổi trên dải nước; anim gợn |
| | `prop_hapi_dead_tree` | 256 | 154×236 | cây chết đứng trong vũng nước |
| | `prop_hapi_boat_wreck` + `_anim` (6 frame 1536×256) | 256 | 224×116 | thuyền vỡ + ván trôi; anim gợn |
| | `prop_hapi_wall_ruin` | 512 | 496×160 | đoạn tường Hạ Phì đổ (nửa trái còn lỗ châu mai + đống gạch đất sập), chân ngâm nước. Đơn lẻ, không phải bộ tường |
| shouchun_palace | `prop_shouchun_throne` | 512 | 470×405 | ngai rồng vàng đỏ trên 3 bậc, biển lưng ngai **仲家** (quốc hiệu Viên Thuật) |
| | `prop_shouchun_pillar` | 256 | 96×236 | cột son rồng vàng, đế đá trắng |
| | `prop_shouchun_censer` | 128 | 79×112 | lư hương đồng 3 chân, 2 sợi khói |
| | `prop_shouchun_screen` | 256 | 236×166 | bình phong 4 tấm sơn đỏ, phượng vàng + mây |
| | `prop_shouchun_lantern` | 256 | 56×200 | đèn lồng đỏ trên cột đứng (tua vàng) |
| | `prop_shouchun_treasure` | 128 | 116×90 | rương đỏ mở tràn nguyên bảo, ngọc trai |
| | `prop_shouchun_chests` | 128 | 116×80 | 2 rương chồng + bình ngọc + tượng thú vàng |
Anim: frame xếp ngang, ô = cao ảnh, gợi ý 8 fps; gợn elip `#8FD0E6` nở dần chỉ trên điểm nước (`tools/ripple_anim.py`), đáy không đổi. Tĩnh = ảnh không `_anim` (không gợn).
Chữ: font **LXGW WenKai TC Medium (OFL)**, `tools/text.py` viết trên ảnh gốc trước hậu kỳ.

## Kiểm tra §10 (`tools/check.py`) — 24 file 1x
0 điểm ngoài bảng §6 · 0 viền magenta · đáy = cao ô − 9 mọi frame · không chạm mép · 0 mảnh rời. Góc nhìn thẳng mặt trước (soát mắt).
Lượt 1 bao cát (chéo) + nhà ngập (isometric, không ngập) → vẽ lại 1 lần (ép “phông sân khấu”), đạt.

## Ảnh duyệt
`preview_map_v4b.png` (trái hapi_flood, phải shouchun_palace; mỗi bên 2×2 terrain + decal rải + prop + hero P1) và `_50pct.png`.

## Credit (sổ `K2:gd2-map_v4b`): 6 nano = **18 / 65**
props_hapi 2×2 · hapi_wall_ruin · shouchun_throne · props_shouchun 2×2 · props_shouchun_b · props_hapi_v2 (vẽ lại). Bỏ không dùng: bao cát + nhà lượt 1 trong `raw/props_hapi.png`.
Prompt `prompts/`, ảnh gốc + log `raw/`, tool `tools/` (cut/text/check/py chép từ map_v3).

## Cho lập trình (không sửa code)
- Kind mới: hapi_sandbags, hapi_flooded_house(+anim), hapi_dead_tree, hapi_boat_wreck(+anim), hapi_wall_ruin, shouchun_throne, shouchun_pillar, shouchun_censer, shouchun_screen, shouchun_lantern, shouchun_treasure, shouchun_chests.
- Ngai đặt giữa cạnh Bắc sảnh (chỗ boss Viên Thuật), cột son 2 bên, đèn lồng kẹp bậc ngai (xem preview).

## AD cần xem
1. Nước nhà ngập là dải chữ nhật thẳng góc (AI vẽ) — đặt sát terrain nước thì ổn; nếu muốn bo góc thì sửa script.
2. Decal `wine`: chén đồng đổ nhỏ, hơi khó đọc ở 50%.
3. Sàn vàng khá rực/đều; nếu thấy chói có thể hạ sang `#C9A35A`.
4. Tường Hạ Phì chỉ 1 đoạn đơn (không bộ wall/_v/corner/gate) theo giao.
