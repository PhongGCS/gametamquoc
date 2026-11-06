# GĐ2 đợt C — map vùng 6 (nhánh map_v6b), 2026-11-06

2 biome vùng 6: `jiangling` (thủy trại Kinh Châu ở Giang Lăng, Tào chiếm) · `chibi` (Xích Bích).
Tân Dã / Bác Vọng / Trường Bản thuộc nhánh map_v6 (không làm). 34 file 1x đã chép `client/assets/sprites/` (kiểm trước: 0 trùng tên). `sprites_entries.json` 34 mục.

## Bảng tên
| Biome | Terrain | Decal (256) | Prop |
|---|---|---|---|
| jiangling | `terrain_jiangling` (bãi bến) + `terrain_jiangling_river` (nước xanh #4FA3C7) | `decal_jiangling_{fishing_net,planks,arrows,puddle}` | `prop_jiangling_{watergate (384), stakes, warship (384, +_anim), boat(+_anim), store (384), tower, banner(+_anim, cờ đen chữ 曹)}` |
| chibi | `terrain_chibi` (bờ đá đỏ) + `terrain_chibi_river` (mặt sông sẫm, tro trôi) | `decal_chibi_{ash,scorch,burnt_planks,chain}` | `prop_chibi_{cliff (512, khắc 赤壁), chained_ships (512), chained_ships_burning (512, +_anim), fire_boat, fire_boat_burning(+_anim), smoke(+_anim), wreck, debris, chain}` |

## Cách làm
- Terrain (0 credit, `tools/terrain_v6b.py`, hàm terrain_v2): nhiễu tuần hoàn + hình quấn 9 bản dời, 1024 → 512, ép §6; ghép 2×2 `sprites/terrain_*_2x2.png`.
  jiangling = cát ẩm `#C9A66B` + bùn `#A89A7E/#927D6F`, vũng xanh, 2 cặp vết kéo thuyền dọc, ván rơi · jiangling_river = `#4FA3C7`, mảng sâu `#2A8FA8`, gợn `#8FD0E6` ·
  chibi = nâu `#8A5A34` + mảng đỏ `#8E3B32`/`#6B3A22`/xám đá `#8C8579`, mạch nứt tối, tro · chibi_river = `#4FA3C7` sẫm hơn (`#2A8FA8`, `#2C677C`), tro trôi.
- Decal (0 credit, `tools/decals_v6b.py`, hàm decals_v2 + `arrow` decals_v5). Tên rơi = mũi tên lông đen (Tào, khớp `mui_ten_tao`).
- Prop: 4 lượt nano (ref `map_v4/work/ref_props.png`, `prop_huai_boat`, `prop_house_1`) → `tools/cut.py` → `tools/build_props.sh` (process_sprite chung, viền 2 px, pivot giữa đáy cách 8).
  Vách đỏ: chữ **赤壁** khắc bằng LXGW WenKai TC (OFL) — 2 lớp (sáng lệch + nâu sẫm) vào mặt đá phẳng trước hậu kỳ (`tools/text.py`). Xích gãy: bỏ mỏ neo kiểu Tây trong tờ nano.
- Anim (0 credit):
  `prop_jiangling_warship_anim` 6f 2304×384 · `prop_jiangling_boat_anim` 6f 1536×256 (6 fps, `tools/boat_anim.py <tên>`: dời cột, không sinh màu, đáy giữ H−9);
  `prop_jiangling_banner_anim` 4f 1024×256 8 fps (`tools/banner.py`, vải đen `#2B2321`, viền `#D4A537`, chữ 曹 `#EFE8D8` — cùng kiểu guandu_banner, tên riêng);
  `tools/anim_v6b.py` (lửa 5 lớp CÓ VIỀN TỐI `#2A1A12` của anim_v5b): `prop_chibi_chained_ships_burning_anim` 6f 3072×512 (nền nano + ám muội, 3 cụm lửa lớn + 4 nhỏ, tia lửa) ·
  `prop_chibi_fire_boat_burning_anim` 6f 1536×256 · `prop_chibi_smoke_anim` 8f 2048×256 (2 cột khói đen nghiêng trái theo gió Đông, đáy ánh lửa; đáy đổi theo frame như prop_smoke). Tĩnh = frame 0.

## Kiểm tím Độc #5A2E8F (BRIEF_GD2C) — `tools/purple.py [--fix]`
Trước → sau (1x): chained_ships 45→0 (khiên tím AI vẽ), wreck 10→0, jiangling_store 7→0, chained_ships_burning 23→0 / _anim 138→0 (ám muội làm đỏ ra tím). Đổi sang `#6B3A22`, cả bản @2x. Mọi file khác 0. Toàn bộ 34 file: 0.

## §10 (`tools/check.py`)
34 file: 0 màu ngoài §6, 0 magenta, 0 mảnh rời, không chạm mép, đáy = cao ô − 9 mọi frame (khói: frame 0).

## Cỡ prop (1x, nội dung)
jiangling: watergate 384 (360×299) · warship 384 (360×232) · store 384 (340×193) · stakes 256 (248×87) · boat 256 (200×73) · tower 256 (118×236) · banner 256.
chibi: cliff 512 (488×229) · chained_ships 512 (496×160) · fire_boat 256 (180×127) · wreck 256 (220×140) · debris 256 (200×111) · chain 128 (116×87) · smoke 256.

## Ảnh duyệt
`preview_map_v6b.png` (2 khung 1024: jiangling có dải sông trên · chibi bờ đá + vách đỏ trên, sông dưới; hero P1 so cỡ) + `_50pct`.

## Credit (sổ K2:gd2-map_v6b): 4 nano = **12 / 40**. Prompt `prompts/`, ảnh gốc + log `raw/`. Không vẽ lại lần nào.

## Cho lập trình
- Nước: `terrain_jiangling_river` / `terrain_chibi_river` cạnh terrain bờ; thuyền/cổng thủy trại/hàng cọc đặt trên nước hoặc mép nước.
- Thuyền xích: bản thường `prop_chibi_chained_ships` trước q6_11, sau gió Đông đổi sang `prop_chibi_chained_ships_burning(_anim)` + `prop_chibi_smoke_anim` phía sau (pivot y nhỏ hơn ~80 px). Hỏa thuyền: `prop_chibi_fire_boat` → `_burning`.
- `prop_chibi_cliff` đặt ở bờ, làm nền xa (vật cản lớn 488 px ngang).

## AD cần xem
1. 3 thuyền xích + lâu thuyền nhìn ngang hơi 3/4 (thấy boong) — như thuyền sông Hoài, không isometric. 2. Vách đỏ ép §6 ra đỏ tươi `#C8553D`, chữ 赤壁 khá nhỏ so với vách. 3. Cờ 曹 giống hệt `prop_guandu_banner` (khác tên). 4. Terrain chibi nhiều mảng đỏ/nâu — khá rối khi phủ rộng. 5. Xác thuyền chưa cháy đen nhiều (nâu gỗ).
