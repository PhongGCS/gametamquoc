# Sprite thật (tùy chọn)

Thả PNG vào đây đúng tên theo `docs/YEU_CAU_SPRITE.md`, game tự dùng thay hình vẽ tạm.
Thiếu file nào thì chỗ đó vẫn vẽ procedural. Bản Web: build lại bằng `docker compose up -d --build web`.

| Loại | Tên file |
|---|---|
| Nhân vật | `hero_<chien\|muu\|cung>_<nam\|nu>_<down\|up\|side>.png` (9 hàng, ô 128) |
| Quái / boss | `mon_<mã quái>_<hướng>.png` (5 hàng), `boss_trinh_vien_chi_<hướng>.png` (6 hàng, ô 256) |
| NPC | `npc_<mã npc>_down.png` (2 hàng) |
| Thú cưỡi | `mount_<mã ngựa>_<hướng>.png` (2 hàng, ô 160×128) |
| Texture nền lặp | `terrain_<grass\|forest\|hill\|mine\|camp\|town\|road\|water>.png` (512×512 liền mép; `terrain_water` có thể là dải 4 frame ngang 2048×512) |
| Ảnh nền vẽ tay (tuỳ chọn) | `map_trac_quan_ground_<cx>_<cy>.png` — mảng 2400×1800, cx/cy 0..3 |
| Decal mặt đất | `decal_<tên>.png` 256×256 nền trong suốt (tên theo vùng, xem dưới) |
| Vật thể map | `prop_<tree\|tent\|fire\|flag\|rock\|well\|lantern>.png` (pivot giữa cạnh dưới; y-sort cùng nhân vật) |
| Tường / chướng ngại | `prop_<town_wall\|house\|cliff\|fence\|rock>.png` (kéo giãn theo khối tường) |
| Điểm khai thác | `node_<kind>.png` (2 frame ngang: đầy, cạn) |
| Hiệu ứng kỹ năng | `fx_<tên>.png` 1 hàng (xem bảng VFX) |
| Icon vật phẩm | `icon_<mã item>.png` |
| Icon kỹ năng | `skill_<mã kỹ năng>.png` (nút kỹ năng + bảng Kỹ năng) |

Hướng trái game tự lật từ `side`.

## Decal theo vùng

| Vùng | Tên decal game tìm |
|---|---|
| grass (đồng cỏ quanh thành) | `decal_hoa_dai`, `decal_co_dam`, `decal_soi` |
| forest | `decal_la_rung`, `decal_hoa_dao`, `decal_co_dam`, `decal_bun` |
| hill | `decal_soi`, `decal_co_kho`, `decal_da_vun` |
| mine | `decal_soi`, `decal_da_vun`, `decal_vet_banh_xe` |
| camp | `decal_tro_bep`, `decal_vet_chan`, `decal_vet_banh_xe`, `decal_bun` |

Rải tất định (cùng vị trí mọi máy), ~7 decal mỗi ô 1200×900, không đè đường / sân lát / suối.

## VFX: kỹ năng → file

| Kỹ năng | File | Cách vẽ |
|---|---|---|
| c_basic, đòn quái | `fx_slash` | tại chỗ, xoay theo hướng đánh |
| c_1 / c_4 | `fx_hoanh_tao` / `fx_ba_vuong` | quanh người dùng |
| c_2 | `fx_dot_kich` | tại mục tiêu |
| c_3 / k_3 | `fx_thiet_bich` / `fx_ung_nhan` | bám theo người dùng, lặp 1,2 giây |
| m_basic / k_basic / k_1 / k_4 | `fx_phu_chu` / `fx_arrow` / `fx_lien_tien` / `fx_xuyen_van` | đạn bay tới mục tiêu (ảnh hướng sang phải) |
| m_1 / m_2 / m_4 / k_2 | `fx_hoa_ke` / `fx_loi_kich` / `fx_bat_tran` / `fx_tien_vu` | tại điểm đích |
| m_3 | `fx_hoi_xuan` | bám theo người dùng |
| trúng đòn / lên cấp / boss đập đất | `fx_hit` / `fx_levelup` / `fx_boss_slam` | |

Mặc định: ô vuông cạnh = chiều cao ảnh, số frame = rộng / cao, 12 fps. Riêng `fx_arrow` ô 64 (1 frame), `fx_loi_kich` ô 128×256.
Khác thì khai báo trong `sprites.json`.

## Manifest `sprites.json` (tùy chọn)

Khi sheet không đúng bố cục mặc định (số hàng/frame, kích thước ô, fps, điểm yên ngựa...), tạo
`assets/sprites/sprites.json`. Khoá là mã sheet (không kèm hướng) hoặc tiền tố có dấu `*`:

```json
{
  "hero_*": { "hip": [64, 106] },
  "hero_chien_nam": {
    "rows": { "idle": [0, 4], "walk": [1, 8], "atk": [2, 6], "cast": [3, 6], "hurt": [4, 2],
              "dead": [5, 6], "gather": [6, 4], "ride_idle": [7, 4], "ride_walk": [8, 6] },
    "fps": { "walk": 12, "atk": 14 }
  },
  "mount_xich_tho": { "cell": [160, 128], "saddle": [84, 48] },
  "boss_trinh_vien_chi": { "cell": [256, 256], "size": 256 },
  "fx_hoa_ke": { "cell": [256, 256], "frames": 10, "fps": 14 }
}
```

| Trường | Ý nghĩa | Mặc định |
|---|---|---|
| `rows` | animation → `[hàng, số frame]` (tên anim: idle, walk, atk, cast, hurt, dead, gather, ride_idle, ride_walk, talk, skill) | bảng hàng theo loại (hero 9 hàng, quái 5, boss 6, NPC 2, ngựa 2) |
| `cell` | `[rộng, cao]` một ô (px ảnh) | cao ảnh / số hàng; ngựa rộng = 1,25 × cao |
| `fps` | số hoặc `{anim: fps}` | 10 (attack/cast 12) |
| `pivot` | gốc chân trong ô | giữa cạnh dưới, cách đáy 8 px |
| `size` | chiều cao ô khi hiển thị (px thế giới) — dùng để thu nhỏ bản @2x | 128 (boss 256) |
| `hip` | (hero) hông người cưỡi trong hàng ride_* | `[64, 106]` |
| `saddle` | (mount) điểm yên ngựa trong ô | `[80, 50]` (theo ô cao 128) |
| `frames` | (fx) số frame | rộng / ô |

Khi cưỡi ngựa, game đặt **hông người cưỡi trùng điểm yên ngựa** (cả ngựa vẽ tạm lẫn sheet thật).
