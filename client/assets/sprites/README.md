# Sprite thật (tùy chọn)

Thả PNG vào đây đúng tên theo `docs/YEU_CAU_SPRITE.md`, game tự dùng thay hình vẽ tạm.
Mở project bằng Godot editor một lần để ảnh được import.

| Loại | Tên file |
|---|---|
| Nhân vật | `hero_<chien|muu|cung>_<nam|nu>_<down|up|side>.png` |
| Quái / boss | `mon_<mã quái>_<hướng>.png`, `boss_trinh_vien_chi_<hướng>.png` |
| NPC | `npc_<mã npc>_down.png` |
| Thú cưỡi | `mount_<mã ngựa>_<hướng>.png` |
| Nền bản đồ | `map_trac_quan_ground.png` (3200×2400, kéo giãn phủ toàn map) |
| Vật thể map | `prop_<tree|house|tent|fire|flag|rock|well|lantern|cliff>.png` (pivot giữa cạnh dưới; y-sort cùng nhân vật) |
| Điểm khai thác | `node_<kind>.png` (2 frame ngang: đầy, cạn) |
| Icon vật phẩm | `icon_<mã item>.png` |

Hướng trái game tự lật từ `side`.
