# GĐ2 — map vùng 5 (nhánh map_v5), 2026-11-06

3 biome vùng 5: `guandu` (doanh trại Tào Tháo ở Quan Độ, khu NPC) · `baima` (đồng cỏ khô Bạch Mã) · `yanjin` (bến đò Diên Tân, sông Hoàng Hà).
Ô Sào + Thành Nghiệp thuộc nhánh map_v5b (không làm). 36 file 1x đã chép `client/assets/sprites/` (kiểm trước: 0 trùng tên). `sprites_entries.json` 36 mục.

## Bảng tên
| Biome | Terrain | Decal (256) | Prop |
|---|---|---|---|
| guandu | `terrain_guandu` | `decal_guandu_{straw,hoofprints,campfire,grain_spill}` | `prop_guandu_{command_tent (512, biển 曹), tent, weapon_rack, palisade, rampart (384), supply_cart, catapult, banner(+_anim)}` |
| baima | `terrain_baima` | `decal_baima_{arrows,shield,trampled,stones}` | `prop_baima_{chariot_wreck (384), torn_banner (cờ Viên rách, chữ 袁), spears, rocks, dry_grass}` |
| yanjin | `terrain_yanjin` + `terrain_yanjin_river` (nước Hoàng Hà) | `decal_yanjin_{cracked_mud,rope_coil,footprints,puddle}` | `prop_yanjin_{pier (384), ferry(+_anim), mooring_post, hut, cargo}` |

## Cách làm
- Terrain (0 credit): `tools/terrain_v5.py` (hàm `terrain_v2.py`): nhiễu tuần hoàn + hình quấn 9 bản dời, 1024 → 512, ép §6; liền mép theo cách dựng (`sprites/terrain_*_2x2.png`).
  guandu = đất nện `#C9A35A` + mảng `#C8A866/#B9A27E/#A87B2E`, 2 cặp vệt bánh xe lương, vệt chày nện, rơm · baima = cỏ khô `#C8A866` + nét cỏ nghiêng `#E0B23A/#C9A35A/#A87B2E`, mảng đất trống `#A89A7E` ·
  yanjin = hoàng thổ `#D8C3A0` + phù sa ướt `#C9A66B/#A89A7E`, vũng nước vàng đục `#C9A35A`, nứt nẻ, gợn phù sa · yanjin_river = nước `#C9A35A` dòng `#C8A866/#A87B2E` gợn `#D8C3A0` (KHÔNG xanh).
- Decal (0 credit): `tools/decals_v5.py` (hàm `decals_v2.py`).
- Prop: 5 tờ nano (ref `map_v4/work/ref_props.png`; yanjin thêm `prop_house_1`; baima_v2 thêm `prop_cart_wreck`) → `tools/cut.py` → `tools/build_props.sh` (process_sprite chung, viền 2 px, pivot giữa đáy cách 8).
  Biển lều chỉ huy chữ **曹** viết bằng font (`tools/text.py`); cờ Viên rách chữ **袁** (font). Bỏ: xác xe chiến tờ 1 (góc chéo isometric) → vẽ lại 1 lần `props_baima_v2` (nhìn ngang, đạt) kèm cờ rách.
- Anim: `prop_guandu_banner_anim` 4 frame 1024×256, 8 fps (rig cờ `banner.py` map_v3: vải ĐEN `#2B2321`, viền vàng `#D4A537`, chữ **曹** trắng ngà `#EFE8D8`);
  `prop_yanjin_ferry_anim` 6 frame 1536×256, 6 fps (dời nguyên cột: nhấp nhô 0–2 px + nghiêng ±2 px, không sinh màu mới, đáy giữ 247).
- Chữ Hán: LXGW WenKai TC Medium (OFL), phồn thể.

## Cỡ prop (1x, nội dung)
guandu: command_tent 512 (488×230) · tent 256 (220×160) · weapon_rack 128 (119×112) · palisade 256 (248×103) · rampart 384 (368×78) · supply_cart 256 (170×170) · catapult 256 (160×236) · banner 256.
baima: chariot_wreck 384 (340×103) · torn_banner 256 (214×196) · spears 128 (84×116) · rocks 256 (200×127) · dry_grass 128 (80×100).
yanjin: pier 384 (360×142) · ferry 256 (240×103) · mooring_post 128 (59×96) · hut 256 (250×228) · cargo 256 (200×116).

## §10 (`tools/check.py`)
36 file: 0 màu ngoài §6, 0 magenta, 0 mảnh rời < 12 px, không chạm mép, đáy = cao ô − 9 mọi frame.

## Ảnh duyệt
`preview_map_v5.png` (3 khung 1024: guandu · baima · yanjin có dải sông `terrain_yanjin_river`; hero P1 so cỡ) + `_50pct`.

## Credit (sổ K2:gd2-map_v5): 5 nano = **15 / 65**. Prompt `prompts/`, ảnh gốc + log `raw/`.

## Cho lập trình
- Rào/lũy: `prop_guandu_palisade` (bước 248) và `prop_guandu_rampart` đặt nối ngang; cờ 曹 `_anim` cạnh lều chỉ huy. Cờ 曹 dùng được cho các doanh trại Tào sau này.
- Sông: `terrain_yanjin_river` cạnh `terrain_yanjin`; bến `prop_yanjin_pier` đặt mép nước, đò `prop_yanjin_ferry_anim` trên nước.

## AD cần xem
1. Lều chỉ huy Tào màu đen viền vàng (đối lập lều liên quân đỏ-trắng). 2. Máy bắn đá nhìn thẳng chính diện (không thấy cần ném ngang). 3. Giá binh khí có tay quay lạ (AI vẽ). 4. Xác xe chiến bé so với ô 384 (dẹt ngang). 5. Terrain baima nét cỏ mảnh, ít tương phản.
