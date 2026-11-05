# Anh Hùng Tam Quốc — Checklist tiến độ

**Quy tắc chung (người và agent đều theo):**
- Xong việc nào thì đổi `[ ]` thành `[x]` ngay. Ghi thêm ngày và một ghi chú ngắn nếu cần.
- Đang làm dở thì ghi `[~]`. Việc bị chặn thì ghi `[!]` kèm lý do.
- Chỉ đánh `[x]` khi đã **chạy thử hoặc nhìn thấy kết quả**. Nếu mới build được thì ghi `[~]` kèm chú thích "chưa test".
- Phát sinh việc mới thì thêm dòng vào đúng mục.

Tài liệu liên quan: `COT_TRUYEN.md` · `STYLE_GUIDE.md` · `YEU_CAU_SPRITE.md` · `PROMPT_MESHY.md` · `PROTOCOL.md`

---

## A. Tài liệu thiết kế
- [x] Cốt truyện Map 1 (Trác Quận, loạn Khăn Vàng) — `COT_TRUYEN.md`
- [x] Yêu cầu sprite và animation — `YEU_CAU_SPRITE.md`
- [x] Style guide, bảng màu hex — `STYLE_GUIDE.md`
- [x] Prompt quy trình Meshy — `PROMPT_MESHY.md`
- [x] Giao thức server ⇄ client — `PROTOCOL.md`
- [x] Sơ đồ 5 map cho người vẽ — `map_layout_<map>.png`, `map_layout_world.png`

## B. Hình ảnh (agent Meshy)

**Giai đoạn 1 — màn hình game nhìn hoàn chỉnh**
- [x] Bước 1: ảnh chuẩn (hero, sói, cây đào, nền) — `docs/style/anchor_*`
- [x] 3 hero nam (9 sheet), đã sửa walk down/up, đao hướng side, chân khi cưỡi
- [x] 3 hero nữ (9 sheet)
- [x] Sửa chân dạng ở hướng side cho cả 6 hero
- [x] 8 texture nền liền mép (nước 4 frame)
- [x] 22 decal
- [x] 14 prop trong thành
- [x] Liền mép ngang cho `prop_wall_town` — 2026-11-05: ô 384, tường phủ kín bề ngang, ghép sát theo bước 384 px là liền (`art/tools/tile_wall.py`, preview `art/map/preview_wall_town_tiled.png`)
- [x] 9 NPC (hướng down: idle + talk) — 2026-11-05: 2 hàng × 4 frame, ô 128, đã copy client, §10 đạt (ghi chú `art/npc/notes.md`, preview `art/npc/preview_npc_2x.png`)
- [ ] Quái: `mon_tho_rung`
- [ ] Quái: `mon_soi_xam`
- [ ] Quái: `mon_son_tac`
- [ ] Quái: `mon_khan_vang`
- [ ] Boss: `boss_trinh_vien_chi` (ô 256, có hàng skill)
- [ ] Prop Rừng Đông (cây đào, bụi, khúc gỗ, đá)
- [ ] Prop Đồi Bắc (vách đá, hàng rào nhọn, lều sơn trại)
- [ ] Prop Mỏ Đá Nam (vách núi, cửa hang, xe goòng)
- [ ] Prop Trại Khăn Vàng (lều vàng, cờ 4 frame, đống lửa 6 frame, hàng rào, lều chỉ huy)
- [ ] Prop cổng dịch chuyển (`prop_portal.png`)
- [ ] Tường thành dọc (mặt Đông/Tây): `prop_wall_town_v` — dải tường nhìn nghiêng 3/4, lặp theo chiều dọc
- [ ] Tháp góc thành: `prop_wall_corner` — che chỗ ghép tường ngang và tường dọc

**Giai đoạn 2 — làm sau**
- [ ] VFX kỹ năng (18 hiệu ứng, `fx_*`)
- [ ] Icon vật phẩm (`icon_*`) và icon kỹ năng (`skill_*`)
- [ ] 3 thú cưỡi (`mount_*`, ghi toạ độ điểm yên)
- [ ] 8 điểm khai thác (`node_*`, trạng thái đầy và cạn)
- [ ] UI: khung, nút, joystick, thanh máu, logo

**Đánh bóng (làm sau, không chặn tiến độ)**
- [ ] NPC: tách cẳng tay cho hàng talk để tay gập khuỷu, đỡ cứng
- [ ] Tường thành: nếu trong game trông như đường ván nằm thì làm tối chân tường và thêm trụ ngắt nhịp

## C. Lập trình — nền tảng
- [x] Server Rust realtime (WebSocket, 20 tick/s, lưu JSON)
- [x] Client Godot 4 (mobile, màn ngang, hình vẽ tạm procedural)
- [x] Đủ khung 12 hệ thống: animate, skill, bang phái, shop, đúc đồ, khai thác, quái, lực chiến, chợ, kho, NPC nhiệm vụ, thú cưỡi
- [x] Nguyên liệu quý, nhân vật nam/nữ
- [x] Chơi trên trình duyệt qua Docker — http://localhost:8686
- [x] Font tiếng Việt nhúng (Be Vietnam Pro)
- [~] Chia 5 map nối bằng cổng dịch chuyển — build OK, **chưa đi qua cổng thử**
- [~] Chia kênh (150 người/kênh) — build OK, chưa test
- [~] Tối ưu mạng (chia lưới, tách `ent`/`snap`) — build OK, chưa test tải
- [~] Client đọc terrain / decal / prop / fx / icon kỹ năng / `sprites.json` — build OK, chưa nhìn trong game

## D. Lập trình — luồng 2 (đưa ảnh vào game)
- [ ] Gắn 14 prop vào thành đúng vị trí (lò rèn cạnh Thợ rèn, tạp hóa, chuồng ngựa, kho, phủ bang hội, sạp chợ, bảng cáo thị, giếng, đèn lồng, nhà 3 kiểu, cổng thành)
- [ ] Tường thành dùng `prop_wall_town` lặp theo chiều dài, không kéo giãn
- [ ] Căn ảnh prop khớp vùng va chạm trên server
- [ ] Kiểm tra trong game: texture nền và decal ở cả 5 map
- [ ] Kiểm tra trong game: 6 hero (3 hướng, đủ animation)
- [ ] Kiểm tra trong game: ngựa và người cưỡi (điểm hông 64,106)
- [ ] Kiểm tra trong game: đi qua cổng giữa các map (màn chuyển tối, tên map)
- [ ] Chụp màn hình gửi duyệt

## E. Test (đã hoãn, làm sau)
- [ ] Bot test toàn bộ hệ thống trên 5 map
- [ ] Nhiệm vụ trải qua nhiều map (q1–q8, qd1)
- [ ] Đổi kênh
- [ ] Test tải nhiều người (đã bỏ test 500 bot, cân nhắc làm lại sau)

## G. Chuẩn bị chạy thật (ưu tiên ngay sau luồng 2)
- [ ] Âm thanh: tiếng đánh / kỹ năng / trúng đòn / nhặt đồ / lên cấp / bấm nút
- [ ] Nhạc nền: nhạc thành, nhạc từng khu, nhạc đánh boss (có nút tắt/bật trong cài đặt)
- [ ] Đưa lên server thật: domain + nginx + Cloudflare (WebSocket `/ws`), HTTPS → `wss://`
- [ ] Test trên điện thoại thật (Android + iPhone, màn ngang): FPS, độ trễ, cảm ứng joystick
- [ ] Khoá tối đa 60fps (`max_fps = 60`) + hiện số FPS cạnh ping
- [ ] Lưu dữ liệu bằng database (SQLite hoặc Postgres) thay cho file JSON
- [ ] Bảo mật đăng nhập: băm mật khẩu bằng argon2/bcrypt, giới hạn số lần nhập sai
- [ ] Hướng dẫn người mới: lần đầu vào game chỉ cách di chuyển, đánh, nhận nhiệm vụ

## F. Hệ thống làm sau (quay lại sau khi màn hình hoàn chỉnh)
- [ ] Rà soát và hoàn thiện từng hệ thống: bang phái, chợ, đúc đồ / cường hóa, kho, thú cưỡi
- [ ] Cân bằng chỉ số và kinh nghiệm
- [ ] Export Android APK / iOS
- [ ] Map 2 (Thanh Châu)
