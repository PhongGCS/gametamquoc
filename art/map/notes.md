# Giai đoạn 1.2 — Bản đồ (đang làm)

Ngày: 2026-11-05 · Theo YEU_CAU_SPRITE §8 + PROMPT_MESHY G2 (map 9600×7200, không vẽ nền liền), bố cục `docs/map_layout.svg`.
Mọi bản 1x đã copy vào `client/assets/sprites/`.

## Xong

### 1. Texture nền liền mép 512×512 — `sprites/terrain_*.png` (8 file)
grass · forest · hill · mine · camp · town · road · water (water = **4 frame xếp ngang, 2048×512**, frame sau dời vòng 128 px).
Ghép thử 2×2: `sprites/terrain_*_2x2.png`, tổng hợp `preview_terrain_2x2.png`.

| Texture | Cách làm | Tỉ số đường nối (ngang / dọc, ≈1 = không lộ) |
|---|---|---|
| grass | vẽ bằng thuật toán (`tools/proc_terrain.py grass`) — AI ra mảng tối lặp lộ + dính chữ ký | 1.16 / 1.02 |
| forest, hill, mine, camp, water | nano-banana → làm liền mép từng trục (`tools/make_seamless.py`) | ≤ 1.5 |
| town | vẽ bằng thuật toán (đá lát so le) — đá lát AI bị nhân đôi viên ở mép | 0.00 / 0.63 |
| road | nano-banana nền phẳng + rải hạt sỏi quấn vòng | 0.00 / 1.17 |

Tỉ số đo bằng máy; với nền gần như 1 màu (road, town) tỉ số dễ lệch nên đã soát mắt bản 2×2 — không lộ nối.
Màu đã ép về bảng §6. Không để chi tiết lớn lặp (hoa, đá to).

### 2. Decal 256×256 nền trong suốt — `sprites/decal_*.png` (22 file)
grass_{flowers,tufts,pebbles,mud} · forest_{leaves,petals,moss,twigs} · hill_{pebbles,drygrass,slab} ·
mine_{cracks,ore_chips,gravel} · camp_{ash,footprints,straw,ruts} · town_{moss,leaves,puddle,wheel_marks}.
Tỉ lệ cố định (sỏi nhỏ hơn đầu người), không có đế đất, viền mảnh màu tối của vật liệu. Xem `preview_decals.png`.

### 3. Prop trong thành — `sprites/prop_*.png` (14 file), pivot giữa chân cách đáy 8 px
| Ô | File |
|---|---|
| 128 | well, lantern, notice_board, market_stall |
| 256 | house_1, house_2, house_3, forge, shop, warehouse |
| 384 | stable, guild_hall, wall_town |
| 512 | gate |
Góc nhìn: **mặt tiền song song mép dưới** (top-down RPG 3/4, camera chỉ cúi, không xoay). Lần đầu AI vẽ isometric xoay 45°,
đã làm lại. Xem `preview_props_town.png` / `_50pct.png` (có hero để so tỉ lệ).

### 4. Tường thành dọc + tháp góc (2026-11-05)
- `prop_wall_town_v.png` (ô 128×384): tường Tây chạy Bắc–Nam, chỉ lộ mặt đi trên đỉnh (góc nhìn 3/4 không thấy mặt Đông/Tây).
  Dải tường x = 8..120. Lặp dọc sát nhau theo bước 384 px. Tường Đông thì **lật ngang**.
  Vẽ bằng thuật toán (`tools/make_wall_v.py`) với đúng màu và nhịp răng cưa 32 px của tường ngang.
- `prop_wall_corner.png` (ô 384, pivot giữa đáy cách đáy 8 px): thân rộng 194 px, cao 274 px (tường ngang cao 175).
  Ghép từ đoạn tường ngang đã nắn thẳng và lầu trên cổng thành (`tools/make_wall_corner.py`): AI thử 4 lần đều ra tháp xoay góc isometric.
- Cách ghép (xem `preview_wall_corner.png`): đặt tâm đáy tháp đúng điểm góc. Tường ngang bắt đầu dưới thân tháp.
  Tường dọc đặt tâm dải (x = 64 trong ô) thẳng với tâm tháp, bắt đầu ngay dưới đáy tháp.

### 5. Đánh bóng tường (Đợt 3, 2026-11-05)
- `prop_wall_town`: chân tường tối dần, và mỗi ô 384 có 1 trụ đất nện có nắp ngói ở chính giữa (x=192), nên ghép liền vẫn cứ 384 px một trụ. Bản cũ: `tools/tile_wall.py --plain`.
- `prop_wall_corner`: chòi canh to 1,3× (`PAV_SCALE`), chân tháp tối theo tường. Nội dung 232×298.

## Cho lập trình
- Client đã đọc `terrain_*` / `decal_*` (theo lập trình, 2026-11-05).
- `deco_view.gd` dùng `prop_house` cho **tường trong thành** (kéo giãn) — nên đổi sang `prop_wall_town`.
- Server (`mapgen.rs`) mới đặt kind: tree, rock, well, lantern, tent, fire, flag. Các prop mới (house_1..3, gate, forge,
  shop, stable, warehouse, guild_hall, notice_board, market_stall, wall_town) cần thêm chỗ đặt.
- Đá lát `terrain_town` mỗi viên ~60–110 px: nếu thấy to so với nhân vật thì vẽ texture ở scale 0.5 trong game.

## Chưa xong / tiếp theo
1. ✔ `prop_wall_town` đã liền mép ngang (2026-11-05, `tools/tile_wall.py`): ô 384, tường phủ kín bề ngang, ghép sát theo bước 384 px. Xem `preview_wall_town_tiled.png`.
2. **Prop 4 khu** (cùng cách: nano-banana + tham chiếu style cây đào, nhìn thẳng, `process_sprite.py --outline 2 --pivot-x center`):
   cây đào (đã có `buoc1/sprites/prop_cay_dao.png` → làm `prop_tree`), bụi (`prop_bush`), đá (`prop_rock`), vách đá (`prop_cliff`),
   hàng rào gỗ nhọn (`prop_fence`), lều sơn trại (`prop_bandit_tent`), vách mỏ / cửa hang (`prop_mine_wall`, `prop_cave`),
   xe goòng (`prop_minecart`), lều Khăn Vàng (`prop_tent`), cờ 黄天 4 frame (`prop_flag`), đống lửa 6 frame (`prop_fire`),
   lều chỉ huy (`prop_command_tent`, ô 384–512). Animation: xuất frame 0 đúng tên kind (client vẽ cả ảnh) + bản `_anim` xếp ngang.
3. Sau bản đồ: quái (thỏ, sói 4 chân rig riêng, sơn tặc, khăn vàng, boss ô 256 + hàng skill) → 9 NPC (down: idle + talk).

Credit Meshy còn 564.
