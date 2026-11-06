# GĐ2 đợt C — map vùng 7 (nhánh map_v7b), 2026-11-06

2 biome vùng 7: `dingjun` (Định Quân Sơn, sườn núi + trại Ngụy của Hạ Hầu Uyên) · `hanzhong` (thành Hán Trung của Ngụy, skin tường `hanzhong`).
Gia Manh Quan / Lạc Phượng Pha / Rừng Ba Thục thuộc nhánh map_v7 (không làm). 33 file 1x đã chép `client/assets/sprites/` (kiểm trước: 0 trùng tên). `sprites_entries.json` 33 mục.

## Bảng tên
| Biome | Terrain | Decal (256) | Prop |
|---|---|---|---|
| dingjun | `terrain_dingjun` | `decal_dingjun_{scree,arrows,moss_rocks,pine_needles}` | `prop_dingjun_{peak (512),tent,drum,boulders,rampart,pine,rock}`, `prop_dingjun_banner_wei(+_anim)`, `prop_dingjun_banner_xiahou(+_anim)` |
| hanzhong | `terrain_hanzhong` | `decal_hanzhong_{cracks,moss,chicken_bones,puddle}` | `prop_wall_hanzhong` / `_v` / `_corner`, `prop_gate_hanzhong`, `prop_hanzhong_{yamen (384),granary (384),weapon_rack,censer,cart,crates}`, `prop_hanzhong_banner_wei(+_anim)` |

## Cách làm
- Terrain (0 credit, `tools/terrain_v7b.py`, hàm terrain_v2/v5): dingjun = cỏ núi `#6AA04B/#5E8F45/#7DB35A` + mảng đá lộ `#8C8579` (bóng `#6E6A62`, mặt sáng `#A39F97`, viền sỏi `#A89A7E`) có vết nứt, đá vụn, hoa dại. hanzhong = phiến đá vuông 64 px (1x) xám đậm `#8C8579/#6E6A62/#9C8F85`, mạch `#524D4A`, 2 hàng thẳng + 2 hàng lệch, phiến nứt, rêu khe, ít phiến mất lộ đất. Ghép 2×2 `sprites/terrain_*_2x2.png` liền mép.
- Decal (0 credit, `tools/decals_v7b.py`, dlib map_v2; mũi tên dùng hàm decals_v5). `chicken_bones` = xương gà + bát gỗ (điển "gân gà").
- **Bộ tường hanzhong** (0 credit, `tools/hanzhong_walls.py`, hàm `xuzhou_walls.py`): hình học GĐ1 `prop_wall_town/_v/prop_wall_corner/prop_gate` → đá xám đậm (mặt `#7F8287`, bóng `#6E6A62`, mạch đá khối 48×24 `#524D4A`, neo đáy/x=0 → lặp liền) — tối hơn hẳn xuzhou `#B7AFA0` / ye `#A39F97`+tuyết; ngói → than `#374C5A/#2B2A30`; cột lầu đỏ → sơn nâu đen.
  Cùng cỡ ô / pivot / cách ghép guangzong/xuzhou/ye/xinye (ngang 384 pivot 192,376 · dọc 128×384 pivot 64,376 · góc 384 · cổng 512 pivot 256,504).
  Cổng: biển **漢中** (nền đen `#2B2A30`, viền đồng `#C9873A`, chữ vàng) + 2 cờ dọc ĐEN chữ **魏** trắng ngà, viền lam đen `#1F4E5F`.
- Cờ (0 credit, `tools/banner.py` = rig cờ map_v3): vải đen `#2B2A30` viền lam đen `#1F4E5F` chữ **魏** (trắng ngà) / **夏侯** (vàng); cờ Hán Trung vải lam đen viền đen chữ **魏** vàng. 4 frame 1024×256, 8 fps. KHÔNG dùng tím.
- Prop (nano): `prompts/props_dingjun.txt` (3×2), `prop_dingjun_peak.txt`, `props_hanzhong.txt` (2×2), `props_hanzhong_bld.txt` (2 nhà) → `tools/cut.py` → `tools/build_props.sh`. Không vẽ lại lần nào.
  Lư hương: AI vẽ khói tím nhạt → xoá khói. Ảnh 2 nhà về nền TRẮNG → đổi nền trắng nối biên sang magenta trước khi build. Phủ nha: biển trống → viết **郡府** (font OFL, nền đen, chữ vàng).
- Chữ Hán: LXGW WenKai TC Medium (OFL), phồn thể.

## Cỡ prop (1x, nội dung)
dingjun: peak 512 (496×281) · tent 256 (236×153) · drum 128 (103×112) · boulders 256 (200×150) · rampart 256 (248×103, nối ngang) · pine 256 (193×240) · rock 128 (116×67) · banner 256 (~91×232).
hanzhong: yamen 384 (360×230) · granary 384 (368×135) · weapon_rack 128 (116×115) · censer 128 (116×89) · cart 256 (180×158) · crates 128 (116×94) · banner 256.

## §10 + kiểm tím (`tools/check.py`, `tools/fix_purple.py`)
33 file: 0 màu ngoài §6, 0 magenta, 0 mảnh rời, đáy = cao ô − 9. Ngoại lệ có chủ đích: tường `prop_wall_hanzhong*` giữ hình học GĐ1 (đáy 376 / dải dọc full cao).
Tím #5A2E8F (1x) trước: gate_hanzhong 1 · hanzhong_cart 4 · wall_hanzhong_corner 1 → sau 0 mọi file (đổi về `#6B3A22`).

## Ảnh duyệt
`preview_map_v7b.png` (2 khung 1024: dingjun trại Ngụy dưới núi · hanzhong ghép góc thành + tường ngang + dọc + cổng; hero P1 so cỡ) + `_50pct`.

## Credit (sổ K2:gd2-map_v7b): 4 nano = **12 / 40**. Prompt `prompts/`, ảnh gốc + log `raw/`.

## Cho lập trình
- `wall_skin = "hanzhong"`: ghép y hệt guangzong/xuzhou/ye/xinye. Cổng đặt như `prop_gate`.
- `prop_dingjun_peak` 512 làm khối núi chắn (đặt nối/xen kẽ); `prop_dingjun_rampart` nối ngang bước 248.
- Cờ `_anim` đặt như prop_banner_* (4 frame, 8 fps).

## AD cần xem
1. Phủ nha (AI) vẫn cột đỏ, lầu cổng thành đổi sang nâu đen — có thể muốn đồng bộ. 2. Mặt cổng thành hơi sáng hơn tường ngang (màu gốc GĐ1 khác nhau). 3. Kho lương có tường hơi loe hai bên (gần như nhìn thẳng). 4. Terrain hanzhong lưới phiến đều, nên rải decal khi phủ rộng. 5. Đỉnh núi tông nâu xám ấm hơn đá terrain.
