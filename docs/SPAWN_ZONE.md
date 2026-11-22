# Bãi quái (Spawn Zone)

Quái không gom một chỗ và không rải ngẫu nhiên: mỗi map có nhiều **bãi** (tâm, bán kính, loại quái, số con),
các bãi rải khắp map, giữa các bãi có đường đi. Khai báo bằng `sp(mon, x, y, r, count)` trong `server/src/mapgen*.rs`.

## Vai trò map và tổng quái

Tổng quái khai báo = số quái tồn tại **đồng thời** tối đa trong một kênh (mỗi bãi luôn giữ đúng `count` con, chết thì hồi lại).
Mọi map cùng cỡ 4800×3600 nên chỉ phân theo vai trò (`mapgen::map_role`, `role_total`):

| Vai trò | Map | Tổng quái | Bãi |
|---|---|---|---|
| Start | Trác Quận (thành khởi đầu, vòng Thỏ Rừng cấp 1 quanh tường) | 35–60 | 12 bãi nhỏ |
| City | Map trung tâm vùng 2–7 (`HUB_ID`: Doanh trại Lư Thực, Doanh trại Toàn Tảo, Thành Từ Châu, Doanh trại Quân Đô, Thành Tân Dã, Gia Manh Quan) — vùng an toàn, NPC, điểm hồi sinh | 0–20 | 2–4, ở góc xa thành |
| Farm | Các map còn lại (farm, vượt ải, map boss) | 50–100 | 7–14 |
| Special | Doanh trại Khăn Vàng (đại doanh địch) | 100–125 | 13 + tinh anh, boss |

## Quy tắc mỗi bãi

- Bãi thường trên map Farm: **6–12 con**; nhóm ≤ 3 con (Gấu Nâu…) là nhóm quái trâu / tinh anh có chủ ý.
- Boss / tinh anh đứng một mình: `r = 0`.
- Bãi ≥ 6 con có bán kính **≥ 220** (đủ chỗ cho AoE lớn nhất, bán kính 200) — cả Mãnh Tướng, Mưu Sĩ, Xạ Thủ đều đánh xa 240–300.
- Bãi khác tâm không được đè nhau (khoảng cách tâm ≥ r₁ + r₂). Bãi trộn cùng tâm (Khăn Vàng + Phù Thủy) là cố ý.
- Các bãi trải ít nhất 1/3 chiều rộng hoặc chiều cao map (không dồn một góc).
- Hồi sinh: quái thường 8–15 giây (vùng 1: 8–15 s, vùng 2–7: 15 s), tinh anh 30 giây, boss 2 phút (`gd2::RESPAWN_ELITE` / `RESPAWN_BOSS`); `respawn_mul` trong admin.
- Quái hồi sinh **rải trong bãi** (85% bán kính), tránh điểm cách người chơi < 220 (thử lại 6 lần).
- Lang thang trong bãi (≤ 140 px quanh tâm); đuổi tối đa 650 px rồi quay về bãi, hồi đầy máu.

## Không spawn ở chỗ bị che khuất

Game nhìn từ trên xuống: quái đứng sau tán cây, sau đá, sau nhà / lều thì người chơi (AUTO, đánh xa) không thấy.

- **Vùng che** của từng prop sinh từ ảnh thật bằng `tools/gen_occlude.py` → `server/assets/occlude.json`
  (`[w, h, pad]`, gốc = giữa chân): x ∈ chân ± (w/2 + pad), y ∈ [chân − h + 30 − pad, chân + pad] — tức cả phần ảnh
  phía trên chân (quái đứng sau) lẫn một khoảng quanh gốc. Khoảng chừa (1 ô = 32 px):

  | Loại | pad |
  |---|---|
  | Cây (tree, pine, willow, bamboo…) | 56 (≈ 1,75 ô) |
  | Bụi, sậy, cỏ, đống rơm | 32 (1 ô) |
  | Đá, tảng, gốc cây, gò | 40 (≈ 1,25 ô) |
  | Vật mảnh (cờ, lửa trại, đèn, cột) | 24 |
  | Nhà, lều, công trình | 64 (2 ô) |
  | Tường / nhà dạng khối (walls) | 64 quanh khối + chiều cao ảnh phía trên |

  Thêm prop mới → chạy lại `uv run --with pillow python tools/gen_occlude.py` rồi build server.
- **`MapDef::spawn_ok`** kiểm tra vị trí mọc: (1) không chạm vật / nước, đủ chỗ đi (bán kính quái + 12);
  (2) không trong vùng che (`MapDef::hidden`); (3) không trong thành / cổng; (4) cách NPC ≥ 250, điểm khai thác ≥ 90;
  (5) trong bán kính bãi. Không đạt → chọn điểm khác (30 lần); bãi chật quá mới nới về "không chạm vật".
- Quái **lang thang** cũng không đi vào vùng che.
- **Lòng bãi là khoảng trống**: khi dựng map, cây / đá / bụi rải ngẫu nhiên không được đặt nếu vùng che đè vào 85% bán kính bãi
  (rừng quanh bãi giữ nguyên); lều + cờ của trại Khăn Vàng / Sơn Tặc dựng ở mép bắc bãi.
- **Bớt cây**: số cây rải ngẫu nhiên = khai báo × `TREE_DENSITY` (0,6) — toàn bộ 35 map từ 1768 còn 1062 cây.
- Bãi cạnh công trình đặt tay (bến, kho lương, nhà) mà lòng bãi < 60% nhìn thấy được: `unhide_camps` dời tâm ≤ 320 px tới chỗ thoáng nhất.
- Test `spawn_zone_rules` yêu cầu mọi bãi ≥ 60% lòng bãi nhìn thấy được.
- Client: cây / nhà cao ≥ 150 px tự mờ (45%) khi nhân vật mình, quái hay người chơi khác đứng khuất sau (`world.gd _update_fade`).

## Tự cân bằng

`balance_spawns` chạy sau khi dựng map (chỉ map Farm): nâng bãi 4–5 con lên 6; nếu vẫn dưới 50 thì thêm bãi
quái chính của map (6–8 con, r 280) vào chỗ trống **xa các bãi khác nhất**, với điều kiện: không bị chặn, không trong thành,
cách điểm vào map ≥ 700, NPC ≥ 600, cổng / điểm đến của cổng ≥ 650, ≥ 12/16 điểm trên vòng 0,7r đi được, đi bộ tới được từ điểm vào.

## Quái nhiệm vụ Sử Ký + lấp khoảng trống (lúc nạp Sử Ký, `su_ky::add_quest_camps`)

Nhiệm vụ Sử Ký không sinh quái riêng (bản sao cảnh đang tắt) — người chơi đánh quái chung trên map. Vì vậy:

- **Quái của mọi nhiệm vụ kill / duel / collect phải có trên map nhiệm vụ.** Map nhiệm vụ chưa có loại đó → thêm:
  - **Tướng có tên** (mọi nhiệm vụ chỉ cần hạ 1, đấu tướng, boss): **1 con** đứng một mình (r 0) — không nhân bản
    (trước đây Cao Cán, Trần Tựu… bị đặt 6 con một chỗ). Hạ tướng thì mọi người có đánh, đứng gần đều được tính.
  - **Tinh anh theo bầy** (Kỵ Binh Khăn Vàng…): bãi riêng 6 con, r 280.
  - **Quái thường**: bãi trộn cùng tâm 2 loại × 3 con (xếp theo cấp gần nhau); map thành hoặc map sắp chạm trần
    tổng quái thì 3 loại × 2 con.
  - Chỗ đặt: **khoảng trống lớn nhất** trên map (`mapgen::open_spot`: xa mép bãi khác nhất, cách mép map ≥ 400,
    tránh NPC / điểm Sử Ký / đầu-cuối hộ tống / điểm đến của cổng ≥ 600, ngoài vùng an toàn và dải "Khu phố").
    Map hết chỗ (Hán Trung, Lạc Dương Ngụy) → nhập vào bãi sẵn có ít loại nhất, không đặt đè.
- **Lấp khoảng trống** (`mapgen::fill_gaps`, map Farm): còn chỗ đặt bãi mà mép bãi gần nhất cách ≥ `GAP_FILL` (450 px)
  → thêm bãi 6 con r 280, loại quái của bãi gốc gần nhất (đúng cấp, đúng vùng), tới khi hết khoảng trống hoặc chạm 100.
- Doanh trại Khăn Vàng: Kỵ Binh Khăn Vàng 1 con giữa đường lớn + 4 con mỗi cánh doanh (bắc / nam, trộn với Khăn Vàng)
  — nhiệm vụ 184 "Kỵ binh hai cánh" diệt 15 (trước chỉ có 1 con, hồi 2 phút; giờ tinh anh hồi 30 giây).
- Map thành (City) có nhiều nhiệm vụ có thể vượt trần 20 (Thành Từ Châu ~35).

## Kiểm tra

`cargo test spawn_zone_rules -- --nocapture` in bảng từng map (vai trò, số bãi, tổng quái, số ô 3×3 có bãi) và báo lỗi nếu vi phạm.
`cargo test quest_camps_spread` kiểm sau khi nạp Sử Ký: quái nhiệm vụ có trên map nhiệm vụ, tướng có tên 1 con, bãi không đè
nhau / không trong vùng an toàn – khu phố, map farm không còn khoảng trống ≥ `GAP_FILL`.
Khởi động server cũng cảnh báo `[map] … bãi … đè bãi …`. Bản đồ nhỏ (client) vẽ vùng bãi đỏ mờ, đậm hơn khi quái hơn mình ≥ 5 cấp.
