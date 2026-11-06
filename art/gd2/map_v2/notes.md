# GĐ2 đợt A — map vùng 2 (Quảng Tông, Ký Châu) — nhánh map_v2

Ngày 2026-11-06. 5 biome + prop vùng 2 + trạm dịch dùng chung. Mọi bản 1x đã chép vào `client/assets/sprites/` (47 file, không trùng tên cũ).
`sprites_entries.json` 47 mục (prop: cell + pivot (W/2, H−8); anim: cell = 1 frame + `frames` + `fps`; terrain/decal: cell + tâm).

## Terrain 512 liền mép — `terrain_<biome>.png` (vẽ bằng thuật toán, 0 credit)
`work/terrain_v2.py`: nhiễu tuần hoàn (lọc FFT trên lưới quấn vòng) + hình vẽ quấn 9 bản dời, vẽ 1024 -> thu 2×2 trung bình khối (không kẹp mép) -> ép bảng §6.
Liền mép tuyệt đối theo cách dựng (ghép thử `sprites/terrain_*_2x2.png`). Tông nhẹ kiểu GĐ1: nền 1 màu + mảng nhỏ màu gần trong §6 (+ tông bóng/sáng suy ra).
| biome | nền | chi tiết |
|---|---|---|
| han_camp | đất nện `#C9A66B` | mảng cỏ mòn `#6AA04B`, bụi cỏ, sỏi |
| rice_field | ruộng khô `#C8A866` | 8 hàng gốc rạ khô so le / ô (vàng `#E0B23A`, rơm `#B9A27E`), rãnh, vết nứt |
| swamp | bùn `#7A5230` | vũng nước đục `#4F6B7A` (bờ `#5E6670`), váng rêu, gợn sáng, cỏ lầy |
| talisman_forest | tối tím xanh `#374C5A` | mảng `#4A5A78`/`#3B585C`/`#2B2A30`, đốm tím `#5A2E8F` hiếm, vụn giấy bùa `#E8C547` |
| guangzong | đất nện vàng `#C8A866` | mảng `#D6AD68`, mảng đất tường `#D8C3A0`, cụm đá lát vỡ `#B7AFA0` |

## Decal 256 trong suốt — 17 file (thuật toán, 0 credit, `work/decals_v2.py`)
han_camp_{hoofprints, straw, weapons_dropped, ruts} · rice_field_{sheaf, cracked_mud, burnt_stubble} · swamp_{duckweed, mud_puddle, branches} ·
talisman_forest_{papers, rune_circle (vòng trận 8 quẻ vạch + 符, KHÔNG âm dương), mushrooms, ash} · guangzong_{rubble, yellow_scarves, cracks}.

## Prop (pivot giữa chân, hàng thấp nhất = cao ô − 9) — `work/build_props.py`
| biome | file | ô | nội dung 1x | nguồn |
|---|---|---|---|---|
| han_camp | prop_han_tent (lều trắng viền đỏ) | 256 | 226×162 | nano han_a_v1 |
| han_camp | prop_weapon_rack | 128 | 116×94 | nano han_a_v1 |
| han_camp | prop_supply_cart (xe lương) | 256 | 212×119 | nano han_a_v1 |
| han_camp | prop_watchtower (chòi canh) | 384 | 164×332 | nano han_tower_v1 |
| han_camp | prop_flag_han + `_anim` (4 frame, 1024×256) | 256 | 106×232 | script: cột/khung `prop_flag` GĐ1, vải đỏ son `#B8322A`, chữ 漢 vàng phù viền nâu; vải lay sin |
| rice_field | prop_scarecrow | 128 | 78×114 | nano rice_v1 |
| rice_field | prop_rice_bund (bờ ruộng, chạy ngang) | 256 | 238×44 | nano rice_v1 |
| rice_field | prop_water_wheel + `_anim` (8 frame, 2048×256) | 256 | 202×214 | nano rice_v1: bánh xe (chính diện) + giá đỡ tách riêng, script quay bánh 45°/8 frame (8 nan -> lặp liền), giá vẽ đè trước |
| rice_field | prop_hut_burnt + `_anim` (6 frame, 1536×256) | 256 | 226×162 | nano rice_hut_v2 (lỗ mái tô than); anim = ngọn lửa của `prop_fire_anim` (bỏ củi/đá, thu nhỏ) đặt 3 chỗ trên mái |
| swamp | prop_reeds | 128 | 72×114 | nano swamp_v1 |
| swamp | prop_dead_tree_swamp | 256 | 206×238 | nano swamp_v1 |
| swamp | prop_stump_rotten | 128 | 110×85 | nano swamp_v1 |
| talisman_forest | prop_talisman_tree | 256 | 194×238 | nano talisman_v1, thân nâu ép sang xám tím (`#2B2A30`…`#716F7E`) |
| talisman_forest | prop_rune_pillar | 256 | 80×202 | nano talisman_v1, xoá rune kiểu Bắc Âu, viết 敕令 tím `#B36BFF` viền `#5A2E8F` |
| talisman_forest | prop_wisp + `_anim` (ma trơi, 6 frame, 768×128) | 128 | ~65×93 | script, VFX không viền (`#E8FFFF/#6FE3FF/#2A8FA8`), lơ lửng nhấp nhô ±6 px, 3 đốm lửa bay |
| guangzong | prop_wall_guangzong / `_v` / `_corner` | 384 / 128×384 / 384 | như GĐ1 | đổi màu `prop_wall_town*` GĐ1 sang họ đất vàng (bảng `YELLOW_EARTH`), giữ nguyên hình học, cách ghép, nhịp lặp |
| guangzong | prop_gate_guangzong | 512 | 470×342 | nano-PRO gz_gate_v1 (ref `prop_gate` GĐ1 -> cùng khung/cỡ), cờ 黃天, cọc nhọn, tường đổi họ đất vàng |
| guangzong | prop_altar_zhang_jue (đàn tế Trương Giác) | 512 | 480×382 | nano-PRO gz_altar_v1; âm dương giữa bát quái đã tô kín thành mặt đồng + 天 (AD), bỏ khói tím mờ |
| chung | prop_tram_dich (cột mốc 驛 + rào buộc + ngựa nâu) | 256 | 234×193 | nano tram_v1, biển trống -> 驛 |

Chữ (漢 驛 黃天 敕令 天 符): font **LXGW WenKai TC Medium (OFL)** `art/ui/fonts/lxgwwenkaitc/` — theo AD, không dùng font hệ thống (bản đầu dùng STHeiti, đã dựng lại + chép lại client).
Ngoại lệ có chủ đích: tường `prop_wall_guangzong*` chạm mép (dải lặp, giống GĐ1); `prop_wisp` lơ lửng (đáy frame 108–119, không chạm đất); `prop_tram_dich` gồm 3 khối rời (cột, rào, ngựa) chung đường đáy.

## Kiểm tra §10 (`work/check.py`)
47 file 1x: 0 điểm ngoài bảng §6, 0 viền hồng, đáy prop đúng pivot ở mọi frame (119/247/375/503), không chạm mép (trừ ngoại lệ trên). Không isometric: nhà tranh lần 1 ra góc 3/4 isometric -> vẽ lại 1 lần với ref `prop_house_1` (đạt).

## Ảnh duyệt (terrain 2×2 + decal + prop đặt thử + hero P1 ô 128)
`preview_han_camp.png` · `preview_rice_field.png` · `preview_swamp.png` · `preview_talisman_forest.png` · `preview_guangzong.png` (+ `_50pct`).

## Credit (sổ `gear/credit_ledger.md`, K2:gd2-map_v2)
8 nano (24) + 2 pro (18) = **42 / 130**. Lần vẽ lại: 1 (rice_hut v2). Prompt `prompts/`, ảnh gốc + json `raw/`.

## Cho lập trình (không sửa code)
- Kind mới: han_tent, weapon_rack, supply_cart, watchtower, flag_han(+anim), scarecrow, rice_bund, water_wheel(+anim), hut_burnt(+anim), reeds, dead_tree_swamp,
  stump_rotten, talisman_tree, rune_pillar, wisp(+anim), wall_guangzong(_v/_corner, ghép như wall_town), gate_guangzong (đặt như `prop_gate`), altar_zhang_jue, tram_dich.
- Anim: frame 0 = file không `_anim`; số frame = rộng / cao. Gợi ý fps: cờ/cối nước 8, lửa nhà cháy/ma trơi 10.
- `prop_rice_bund` không liền mép ngang — đặt rời hoặc nối chồng nhẹ.

## AD cần xem
- Ma trơi đơn giản (giọt lửa xanh lơ) — nếu muốn mặt quỷ / nhiều đốm hơn thì làm lại bằng script.
- Cổng Quảng Tông: chữ 黃天 trên cờ nhỏ (đọc được ở 1x, mờ ở 50%).
- Tường đất vàng là bản đổi màu tường Trác Quận (cùng hình).
