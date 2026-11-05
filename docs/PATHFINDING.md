# Tìm đường & tránh vật cản (hero-pathfinding)

## 1. Audit kiến trúc di chuyển (trước khi sửa)

| Tầng | Hiện trạng |
|---|---|
| Input client | `world.gd::_input_dir()` = bàn phím WASD hoặc `world.joy` (joystick HUD). Có `goal` (npc/node/cast/point) → `_goal_dir()` đi **thẳng** tới đích, không tìm đường. Chạm đất trống = `goal point`; chạm quái = chỉ chọn mục tiêu. |
| Gửi lên server | `_send_dir()` gửi `input {dx,dy}` khi hướng đổi (lượng tử 0.05) hoặc mỗi 1 s. Server không nhận toạ độ từ client (authoritative). |
| Server di chuyển | `world.rs::update_players` 20 Hz: `spd = 200·(1+spd%)`, tách trục x rồi y, mỗi trục kiểm `MapDef::blocked(x,y,PLAYER_R=14)`. |
| Va chạm server | `MapDef::blocked`: biên map, `walls` (rect: tường thành, nhà, vách, rào, đá lớn đặt tay) nở theo bán kính, sông (trừ cầu). **Không** chặn deco rải ngẫu nhiên (cây, đá nhỏ, lều, khúc gỗ, xe mỏ…) → nhân vật đi xuyên cây/đá. Duyệt tuyến tính toàn bộ walls mỗi lần gọi. |
| Dự đoán client | `_move()` tách trục, `_blocked()` chỉ kiểm `walls` (không sông) → lệch server ở sông. Hoà giải mềm với `snap`. |
| Quái | `combat.rs::step` đi thẳng tới mục tiêu, tách trục + `blocked` + không vào vùng an toàn → kẹt sau tường/đá khi đuổi. Không có giãn cách giữa quái. |
| Snapshot | 10 Hz, `snap` gồm x,y,hp,anim,facing,dir; client nội suy. |
| Spatial grid | `grid.rs` ô 400 px cho người chơi/quái (AOI, aggro); node có grid tĩnh. |
| Bot | `bin/bot.rs` tự BFS trên lưới 20 px dựng lại từ `walls`/`water` trong JSON map. |

Kết luận: cần (1) hình va chạm theo chân vật cho deco, dùng chung server/client; (2) lưới điều hướng; (3) A* + làm mượt cho chạm-để-đi; (4) quái đuổi theo đường; (5) giãn cách mềm.

## 2. Thiết kế

### Toạ độ
Mọi thứ chạy trong **toạ độ thế giới** (world units, giống `MapDef`/snapshot). Game là top-down ¾ có y-sort, không phải isometric.
- world → ô lưới: `NavGrid::cell_of` / `nav.gd::cell_of`; ô → world (tâm ô): `centre`.
- world ↔ màn hình: chỉ camera (`get_global_mouse_position()`); nav không bao giờ nhận toạ độ màn hình.
- Va chạm dùng **chân vật** (footprint), không dùng khung ảnh PNG → nhân vật đi được phía sau tán cây / mái nhà; y-sort (gốc = giữa chân) quyết định trước/sau, vật cao làm mờ khi người đứng khuất (`world.gd::_update_fade`, có sẵn).

### Hình va chạm — `server/assets/collision.json`
Bảng theo loại prop: `circle {r,dx,dy}` · `box {w,h,dx,dy}` · `poly {pts}` · `none`. Ví dụ cây: tròn r18 ở gốc; đá: đa giác; lều/xe mỏ/khúc gỗ: hộp; bụi, lửa, cờ, cổng: không chặn. NPC: tròn r16 (không đi xuyên NPC). Tường/nhà/vách/rào vẫn là rect từ mapgen. `forbidden`: vùng cấm theo map. Sửa JSON → build lại server; client nhận hình qua `map.obstacles` nên không cần sửa client. (Không làm map editor trực quan; JSON + lớp debug thay thế.)

### NavigationGrid (`server/src/nav.rs`)
Ô **32** world unit → 150×113 = 16 950 ô/map; mỗi ô `cost` (u8, 0 = chặn), `terrain` (đất/đường/cầu/nước/vật cản/cấm/mép), `obstacle` (id vật cản, u16) ≈ 68 KB/map. Ô đi được ⇔ vòng tròn bán kính người chơi (14) ở tâm ô không chạm vật cản/nước/mép/vùng cấm. Chi phí: đường & cầu 1.0, đất 1.2 (ưu tiên đi đường). Gửi client dạng RLE (~3–4.5 KB/map, xem PROTOCOL.md).

Mapgen: sau khi rải deco, `fix_reach` loang từ điểm spawn; điểm nào (cổng, điểm đến cổng, NPC, node khai thác, tâm trại quái) không tới được → tìm đường trên lưới chỉ-có-tường và bỏ các deco nằm trên đường đó; tâm trại / spawn / điểm đến bị cây đè cũng bỏ deco đó. Test `mapgen::every_key_point_reachable_from_spawn_on_every_map` kiểm cả 5 map.

### Va chạm authoritative (server)
`MapDef::blocked` = mép map + `Collision` (bucket 128 u, chỉ thử vài hình gần) + sông (trừ cầu). Người chơi và quái di chuyển bằng `nav::slide`: bước đủ → trục lớn → trục nhỏ → lệch ±45° → đi theo tiếp tuyến quanh vật tròn (thân cây, đá, NPC). Đâm thẳng tường phẳng thì dừng (không trôi ngang); thứ tự thử cố định → không giật. Client dự đoán bằng đúng thuật toán (`nav.gd::slide`).

### Chạm-để-đi: A* ở CLIENT, server kiểm từng bước
- Chạm đất (không trúng HUD — HUD nuốt input trước `_unhandled_input`) → `goal point` → `nav.find_path`: đích bị chặn → ô đi được gần nhất (dấu X đỏ, đích hợp lệ: vòng xanh); có line-of-sight thẳng → 1 waypoint; không thì `AStarGrid2D` (8 hướng, `DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES` = không cắt góc, trọng số theo địa hình, octile) rồi làm mượt bằng LOS (hành lang rộng 2×0.7r). Nhân vật đi theo waypoint bằng chính `input {dx,dy}` như joystick → hướng/animation dùng code cũ.
- **Vì sao client:** phản hồi tức thì (không chờ RTT để thấy đường), không tốn CPU server cho hàng trăm người chơi, không đổi giao thức (chỉ thêm dữ liệu map). Client không được tin: server không nhận toạ độ, chỉ nhận hướng, và chặn từng bước bằng va chạm → client sửa đổi cũng không đi xuyên được vật.
- Joystick/phím huỷ chạm-để-đi. Chạm quái → chọn mục tiêu + đánh thường (`cast(basic)` tự tìm đường tới khi ngoài tầm).
- Động: tính lại khi mục tiêu di chuyển > 48 px, hoặc kẹt (không nhích 12 px trong 0,7 s; 4 lần liền → bỏ, toast "Không đi tới được"); tối đa ~3 lần/giây, không bao giờ mỗi frame.

### Quái (server)
`combat::chase`: còn line-of-sight trên lưới → đi thẳng; không thì A* (ngân sách 1 500 ô mở rộng, cấm ô vùng an toàn), tính lại khi mục tiêu đi > 64 px hoặc sau 2 s; tối đa 8 lần A*/instance/tick. Về nhà (leash) cũng dùng `chase`. Giãn cách mềm: quái gần nhau < 32 px đẩy nhau ra (≤ 3 px/tick, không đẩy vào vật cản); quái đè lên người chơi thì tự bước ra. Người chơi **không** bị đẩy và đi xuyên người chơi/quái khác (tránh chặn đường / phá game trong online) — chủ ý.

### Debug
F3, chat `/nav` (chỉ client, không gửi server) hoặc chạy `-- --nav-debug`: ô đi được xanh / chặn đỏ, hình va chạm trắng, đường A* thô vàng, waypoint xanh dương, đích tím, bán kính va chạm người chơi (cam) / quái (hồng, vòng ngoài = bán kính giãn cách), dòng thống kê (thời gian A*, số waypoint). Kiểm thử trực tiếp: `nav_probe.gd` (`-- --nav-probe` hoặc web `?nav_probe`, server cần `TEST_CHEATS=1`).

## 3. Kiểm thử
- `cargo test`: 12 unit test (hình, A* không cắt góc, làm mượt, đích bị chặn, đường một phần/ngân sách, RLE, trượt, quái đuổi vòng đá/rào cho mọi loại quái, không vào vùng an toàn, mọi điểm quan trọng tới được trên 5 map, kích thước JSON map).
- `bot`: thêm 9 kịch bản (đi vào cây không lọt + trượt qua, vòng tảng đá, vòng nhà, đích bị chặn, tường thành, quái không bao giờ đứng trong vật cản).
- Ảnh trực tiếp: `docs/screens/pathfinding/`.

## 4. Giới hạn / việc sau
- Lưới tĩnh: vật cản động (cửa, vật phá được) chưa có — cần đánh dấu ô + phát `nav_patch`.
- Quái lớn (boss) dùng lưới bán kính 14; va chạm thật dùng bán kính quái nên có thể trượt góc thay vì đi đúng đường.
- Không có map editor trực quan cho vùng va chạm (JSON + lớp debug).
- A* client chạy đồng bộ trên luồng chính (~0,1–1,5 ms/lần đo được trên web) — nếu map lớn hơn nhiều nên chuyển sang luồng/chia khung.
