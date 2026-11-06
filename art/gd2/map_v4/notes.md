# GĐ2 — map vùng 4 (nhánh map_v4), 2026-11-06

3 biome vùng 4: `xuzhou` (thành Từ Châu, có tường) · `huai_bank` (Bến Sông Hoài) · `mangdang` (Núi Mang Đãng).
Đồng Hạ Bi + Thọ Xuân thuộc nhánh map_v4b (không làm). 41 file 1x đã chép `client/assets/sprites/` (kiểm trước: 0 trùng tên). `sprites_entries.json` 41 mục.

## Bảng tên
| Biome | Terrain | Decal (256) | Prop |
|---|---|---|---|
| xuzhou | `terrain_xuzhou` | `decal_xuzhou_{coins,vegetable_litter,puddle,broken_pots}` | `prop_wall_xuzhou` / `_v` / `_corner`, `prop_gate_xuzhou`, `prop_xuzhou_{house,shop,stall_blue,stall_brown,well}` |
| huai_bank | `terrain_huai_bank` | `decal_huai_bank_{fish_bones,footprints,pebbles,driftwood}` | `prop_huai_{jetty,boat(+_anim),fish_rack,fish_store,hut,reeds,fish_traps,mooring_post}` |
| mangdang | `terrain_mangdang` | `decal_mangdang_{scree,bones,ash_ring,dry_grass}` | `prop_mangdang_{rocks,cave,spire,tent,palisade,loot,flag(+_anim)}` |

## Cách làm
- Terrain (0 credit): `tools/terrain_v4.py` dùng hàm `terrain_v2.py` (chép từ map_v2): nhiễu tuần hoàn + hình quấn 9 bản dời, 1024 → 512, ép §6. Liền mép theo cách dựng (`sprites/terrain_*_2x2.png`).
  xuzhou = đá lát xám `#B7AFA0` viên 64×32 xây so le, mạch `#8C8579`, vài viên mất lộ đất `#A89A7E`, cỏ khe · huai_bank = bùn `#927D6F` + mảng cát `#A89A7E`, vũng nước `#4F6B7A` có gợn `#8FD0E6`, gợn cát, sỏi · mangdang = đá núi `#8C8579` + mảng `#9C8F85/#6E6A62/#A89A7E`, nứt `#524D4A`, đá vụn, cỏ khô.
- Decal (0 credit): `tools/decals_v4.py` dùng hàm `decals_v2.py` (map_v2). Tiền đồng = Ngũ Thù lỗ vuông.
- **Bộ tường xuzhou** (0 credit, `tools/xuzhou_walls.py`): lấy hình học GĐ1 `prop_wall_town` / `_v` / `prop_wall_corner` / `prop_gate` (như guangzong) → đổi họ đất sang ĐÁ XÁM + kẻ mạch gạch 32×16 neo x=0 (ô 384 vẫn lặp liền). Cùng cỡ ô, pivot, cách ghép với `prop_wall_guangzong*` (ngang 384 pivot 192,376 · dọc 128×384 pivot 64,376 · góc 384 · cổng 512 pivot 256,504).
  Cổng: biển **徐州** (nền `#1F4E5F`, viền `#D4A537`, chữ vàng) trên vòm + 2 cờ dọc xanh ngọc `#2E8B57` chữ **徐**.
- Prop: 4 tờ nano (ref `map_v3/work/ref_props.png`) → `tools/cut.py` → `tools/build_props.sh` (process_sprite chung, viền 2 px, pivot giữa đáy cách 8).
  Tiệm 2 tầng có biển **糜記** (nhà họ Mi — Mi Trúc). Cá giàn phơi ép bảng ra hồng → đổi về xám bạc (`tools/remap.py`).
  Bỏ: xe hàng (góc chéo) trong `raw/props_xuzhou.png`; bến gỗ + nhà sàn tờ 1 (isometric) → vẽ lại 1 lần `props_huai_v2` (ref thêm `prop_house_1`), đạt nhìn thẳng.
- Anim: `prop_huai_boat_anim` 6 frame 1536×256 (dời nguyên cột: nhấp nhô 0–2 px + nghiêng ±2 px, không sinh màu mới, đáy giữ 247) gợi ý 6 fps;
  `prop_mangdang_flag_anim` 4 frame 1024×256 (rig cờ `map_v3/tools/banner.py`, vải đỏ đục Sơn Tặc `#8E3B32`, chữ **寨** vàng) 8 fps.
- Chữ Hán: LXGW WenKai TC Medium (OFL), phồn thể.

## Cỡ prop (1x, nội dung)
xuzhou: house 256 (236×179) · shop 256 (215×236) · stall_blue/brown 256 (176×~152) · well 128 (90×116).
huai: jetty 384 (360×106) · fish_store 384 (340×197) · hut 256 (244×228) · boat 256 (236×135) · fish_rack 256 (220×185) · reeds 128 (93×116) · fish_traps 128 (116×76) · mooring_post 128 (78×96).
mangdang: cave 384 (360×255) · rocks 256 (236×137) · spire 256 (141×240) · tent 256 (228×149) · palisade 256 (248×152) · loot 128 (116×64) · flag 256.

## §10 (`tools/check.py`)
41 file: 0 màu ngoài §6, 0 magenta, 0 mảnh rời, đáy = cao ô − 9 mọi frame. Ngoại lệ có chủ đích: tường `prop_wall_xuzhou*` giữ đúng hình học GĐ1/guangzong (chạm mép, đáy 376 / dải dọc full cao).

## Ảnh duyệt
`preview_map_v4.png` (3 khung 1024: xuzhou có ghép góc thành + tường ngang + tường dọc + cổng · huai_bank · mangdang; hero P1 so cỡ) + `_50pct`.

## Credit (sổ K2:gd2-map_v4): 4 nano = **12 / 65**. Prompt `prompts/`, ảnh gốc + log `raw/`.

## Cho lập trình
- `wall_skin = "xuzhou"`: ghép y hệt guangzong/town. Cổng đặt như `prop_gate`.
- Prop xuzhou dùng chung được với NPC thành (chợ, giếng, tiệm Mi Trúc). Sông: dùng `terrain_water` có sẵn cạnh `terrain_huai_bank`; bến `prop_huai_jetty` đặt mép nước, thuyền đặt trên nước.

## AD cần xem
1. Tường xuzhou = bản đổi màu + kẻ gạch tường GĐ1 (cùng hình guangzong). 2. Terrain huai_bank mảng loang khá to/tương phản. 3. Thuyền nhìn hơi 3/4 (thấy lòng thuyền) — chấp nhận, không isometric. 4. Cờ cướp chữ 寨 (có thể đổi chữ khác bằng `tools/banner.py`).
