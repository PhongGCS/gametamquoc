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
- [x] Quái: `mon_tho_rung` — 2026-11-05: rig 4 chân, 3 hướng × 5 hàng, cao 44 px, §10 đạt (`art/mon/notes.md`, preview `art/mon/preview_tho_rung_2x.png`)
- [x] Quái: `mon_soi_xam` — 2026-11-05: rig 4 chân, 3 hướng × 5 hàng, cao 60 / dài 83 px, §10 đạt, tốn 6 credit (`art/mon/notes.md`, preview `art/mon/preview_soi_xam_2x.png`)
- [x] Quái: `mon_son_tac` — 2026-11-05: rig cắt bộ phận Godot từ ảnh nano-banana, 3 hướng, đòn bổ rìu; 0 px ngoài bảng màu, IoU ≥ 0.9998 (art/mon_human/notes.md)
- [x] Quái: `mon_khan_vang` — 2026-11-05: rig cắt bộ phận Godot từ ảnh nano-banana, 3 hướng, đòn đâm giáo tre; 0 px ngoài bảng màu, IoU ≥ 0.9997 (art/mon_human/notes.md)
- [x] Boss: `boss_trinh_vien_chi` (ô 256, có hàng skill) — 2026-11-05: rig Skeleton2D, 3 hướng × 6 hàng (skill đập đất 8 frame), cao 200 px, 0 màu ngoài bảng; xem art/boss/notes.md
- [x] Prop Rừng Đông (cây đào, bụi, khúc gỗ, đá) — 2026-11-05: `prop_tree` (= cây đào anchor), `prop_bush`, `prop_log`, `prop_rock`; server chưa đặt bush/log (xem `art/props_zones/notes.md`)
- [x] Prop Đồi Bắc (vách đá, hàng rào nhọn, lều sơn trại) — 2026-11-05: `prop_cliff`, `prop_fence` (+ `prop_fence_v` rào dọc), `prop_bandit_tent`; client đang kéo giãn cả ảnh tường cliff/fence → nên vẽ theo vùng used. Bổ sung: `prop_pine` (kind mới, cây thông Đồi Bắc + Mỏ), `prop_fence_v` vẽ lại nhìn từ trên, lặp dọc liền mép
- [x] Prop Mỏ Đá Nam (vách núi, cửa hang, xe goòng) — 2026-11-05: `prop_mine_wall`, `prop_cave`, `prop_minecart`; server chưa có 3 kind này (mỏ đang dùng tường `cliff`)
- [x] Prop Trại Khăn Vàng (lều vàng, cờ 4 frame, đống lửa 6 frame, hàng rào, lều chỉ huy) — 2026-11-05: `prop_tent`, `prop_flag` + `prop_flag_anim` (4 frame ngang), `prop_fire` + `prop_fire_anim` (6 frame ngang), `prop_fence`, `prop_command_tent` (ô 512); client cần đọc `_anim`. Bổ sung: chữ đổi sang phồn thể 黃天, biển lều chỉ huy ghi 帥 (Trình Viễn Chí)
- [x] Prop cổng dịch chuyển (`prop_portal.png`) — 2026-11-05: ô 384, cổng gỗ mái ngói + xoáy xanh gió, nhìn chính diện
- [x] Tường thành dọc (mặt Đông/Tây): `prop_wall_town_v` — 2026-11-05: ô 128×384, dải tường 112 px, lặp dọc theo bước 384 px; vẽ là tường Tây, tường Đông lật ngang (`art/tools/make_wall_v.py`)
- [x] Tháp góc thành: `prop_wall_corner` — 2026-11-05: ô 384, thân rộng 194 px, cao hơn tường; ghép từ tường ngang + chòi cổng thành vì AI cứ vẽ tháp xoay góc (`art/tools/make_wall_corner.py`, preview `art/map/preview_wall_corner.png`)

**Giai đoạn 2 — làm sau**
- [x] VFX kỹ năng (18 hiệu ứng, `fx_*`) — 2026-11-05: vẽ procedural (0 credit), 1 hàng 12 fps, màu nguyên tố §6 (0 px lệch bảng), đã chép 1x vào client; xem `art/vfx/notes.md`; sửa theo AD: dot_kich có hướng (lướt +x), bat_tran bỏ thái cực đồ
- [x] Icon vật phẩm (`icon_*`) và icon kỹ năng (`skill_*`) — 2026-11-05: 40 icon vật phẩm 64×64 + 15 icon kỹ năng 96×96 (đĩa màu nguyên tố) trong `client/assets/sprites/`; không khung độ hiếm (item_slot tự vẽ); 15 credit; `skill_m_4` bỏ thái cực (chỉ 8 quẻ); xem `art/icons/notes.md`
- [x] 3 thú cưỡi (`mount_*`, ghi toạ độ điểm yên) — 2026-11-05: ngựa nâu / ô / Xích Thố, ô 160×128, idle 4 + walk 6, điểm yên (80, 58) cố định mọi hướng / frame; hướng down cần vẽ lớp `_down_fg` sau người (xem art/mount/notes.md)
- [x] 8 điểm khai thác (`node_*`, trạng thái đầy và cạn) — 2026-11-05: 8 file 2 frame [đầy|cạn] (ô 96, cổ thụ 128×160), 4 node quý có hào quang; xem `art/nodes/notes.md`
- [x] UI: khung, nút, joystick, thanh máu, logo — 2026-11-05: vẽ bằng script (0 credit) — panel 9-slice (giấy + tối), nút 3 trạng thái, joystick 200/90, nút kỹ năng 120 + lớp hồi chiêu, thanh HP/MP/EXP (khung 3-slice + fill), avatar 3 hệ 128, logo; xem `art/ui/notes.md`, `preview_ui.png` — chỉ ở art/ui, chưa copy client; logo: font OFL (LXGW WenKai TC cho 英雄三國 + Be Vietnam Pro)

**Đánh bóng (làm sau, không chặn tiến độ)**
- [x] NPC: tách cẳng tay cho hàng talk để tay gập khuỷu, đỡ cứng — 2026-11-05: 9 NPC bắp tay + cẳng tay (gập lên ngực 2 nhịp, Quan Vũ vuốt râu), khuỷu không vệt; §10 đạt, IoU ≥ 0,9998; xem art/npc/notes.md
- [x] Tường thành: nếu trong game trông như đường ván nằm thì làm tối chân tường và thêm trụ ngắt nhịp — 2026-11-05: chân tường tối dần 24% dưới cùng + 1 trụ có nắp ngói giữa mỗi ô 384 (cứ 384 px một trụ); chân tháp góc tối theo; 0 màu ngoài bảng (`tools/tile_wall.py polish`, `--plain` ra bản cũ)
- [x] Tháp góc: phóng to chòi canh ~1,3 lần cho dễ đọc ở 50% — 2026-11-05: chòi rộng 1,2× thân tháp (mái chìa hai bên), nội dung 232×298, 0 màu ngoài bảng (`tools/make_wall_corner.py` PAV_SCALE)
- [x] Boss: vẽ lại ảnh gốc down/side với tay tách khỏi thân (hiện chỗ hở khi vung tay lấp bằng mảng phẳng, vai hướng side hơi vuông) — ~18 credit pro — 2026-11-05: 5 ảnh thử (~21 credit) không ra tay tách thân nên giữ ảnh gốc; sửa bằng rig: áo choàng down inpaint theo nếp, giáp vai side xoay cùng tay (hết vai vuông); xem art/boss/notes.md
- [x] Cổng thành nhìn nghiêng `prop_gate_side` cho cổng Đông/Tây (hiện dùng cổng mặt tiền nên đi xuyên qua nhà cổng) — 2026-11-05: ô 256×384, pivot giữa đáy cách đáy 8 = (tâm tường dọc, mép Nam khoảng hở); ghép từ prop_gate; client cần đổi `DECO_PROP["gate_side"]` → `prop_gate_side` (xem `art/props_zones/notes.md`)
- [x] Cây cháy `prop_tree_burnt` cho khu "Rừng Cháy" (Trại Khăn Vàng) — hiện dùng cây đào tô tối — 2026-11-05: ô 256, cao 200 px, thân than + vết lửa; kind mới `tree_burnt`, server/client cần chọn theo zone

- [x] Cổng nghiêng `prop_gate_side`: vẽ lại đúng phối cảnh — 2026-11-05: vẽ bằng thuật toán (0 credit, `art/tools/make_gate_side.py`): mái nóc chạy dọc, mặt Nam đặc, 2 miệng vòm mở Đông/Tây cho đường chui qua; cùng ô 256×384, cùng pivot; vẽ là cổng Tây, cổng Đông lật ngang như tường dọc

## C. Lập trình — nền tảng
- [x] Server Rust realtime (WebSocket, 20 tick/s, lưu JSON)
- [x] Client Godot 4 (mobile, màn ngang, hình vẽ tạm procedural)
- [x] Đủ khung 12 hệ thống: animate, skill, bang phái, shop, đúc đồ, khai thác, quái, lực chiến, chợ, kho, NPC nhiệm vụ, thú cưỡi
- [x] Nguyên liệu quý, nhân vật nam/nữ
- [x] Chơi trên trình duyệt qua Docker — http://localhost:8686
- [x] Font tiếng Việt nhúng (Be Vietnam Pro)
- [x] Chia 5 map nối bằng cổng dịch chuyển — 2026-11-05: đã đi bộ qua cả 4 cổng thành → 4 map và quay về trong Chrome (`docs/screens/map_*`, `portal_*`)
- [~] Chia kênh (150 người/kênh) — build OK, chưa test
- [~] Tối ưu mạng (chia lưới, tách `ent`/`snap`) — build OK, chưa test tải
- [x] Client đọc terrain / decal / prop / fx / icon kỹ năng / `sprites.json` — 2026-11-05: terrain, decal, prop thành, NPC, thỏ đã thấy trong game; release: fx ảnh (Bá Vương / Hỏa Kế blend thường nằm dưới nhân vật, Lôi Kích / Đột Kích cộng sáng), icon kỹ năng trên 4 nút, `sprites.json` thú cưỡi (`screens/release_vfx_ground_ba_vuong_grass.png`, `release_hud_fps_skills.png`, `release_mounts_3x3.png`)

## D. Lập trình — luồng 2 (đưa ảnh vào game)
- [x] Gắn 14 prop vào thành đúng vị trí (lò rèn cạnh Thợ rèn, tạp hóa, chuồng ngựa, kho, phủ bang hội, sạp chợ, bảng cáo thị, giếng, đèn lồng, nhà 3 kiểu, cổng thành) — 2026-11-05: `mapgen.rs` TOWN_BUILDINGS (wall kind = tên prop), giếng/bảng/đèn/cổng là deco; xem `screens/town_plaza_npcs.png`, `town_north_market_guild.png`
- [x] Tường thành dùng `prop_wall_town` lặp theo chiều dài, không kéo giãn — 2026-11-05: ghép ô 384 sát nhau, khoét chỗ cổng; tường Đông/Tây dùng `prop_wall_town_v` (lật ngang bên Đông), 4 góc `prop_wall_corner` (`screens/town_corner_tower_nw.png`, `town_north_gate_inside.png`; release: cổng Đông `prop_gate_side` + tháp góc Đông Nam `release_town_east_side_gate.png`, `release_town_wall_corner_se.png`)
- [x] Căn ảnh prop khớp vùng va chạm trên server — 2026-11-05: chân ảnh (đo phần rộng nhất 32 hàng dưới) = bề rộng khối va chạm, ảnh giữ tỉ lệ; nhà phóng 1,2×, cổng N/S 1,25× (cửa 140 px), tường Đông/Tây dày 112 px; nhân vật đi khuất sau mái thì vật mờ đi (`town_north_gate_walkthrough_fade.png`)
- [x] Kiểm tra trong game: texture nền và decal ở cả 5 map — 2026-11-05: `screens/map_doi_bac_*`, `map_rung_dong_*`, `map_mo_da_nam_arrival`, `map_trai_khan_vang_camp`, `town_rabbits_hill`
- [~] Kiểm tra trong game: 6 hero (3 hướng, đủ animation) — 2026-11-05: mới thấy chiến nam + cung nữ (down/up/side, đứng + đi); 4 hero còn lại và đánh/cast/chết/khai thác chưa chụp
- [x] Kiểm tra trong game: ngựa và người cưỡi (điểm hông 64,106) — 2026-11-05 (release): ngựa nâu / ngựa ô / Xích Thố × side / down / up khi đi, lớp `_down_fg`/`_up_fg` vẽ sau người, Xích Thố có tàn lửa (`screens/release_mounts_3x3.png`, `release_mount_xich_tho_side_full.png`; chụp bằng lệnh test `TEST_CHEATS=1` trên server thử, mặc định tắt)
- [x] Kiểm tra trong game: đi qua cổng giữa các map (màn chuyển tối, tên map) — 2026-11-05: `screens/portal_back_to_town_title.png` (tên map hiện sau màn tối)
- [x] Chụp màn hình gửi duyệt — 2026-11-05: `docs/screens/` (Chrome headless 1280×720)
- [x] NPC thật (9 sheet) và thỏ `mon_tho_rung` hiện đúng trong game — 2026-11-05: `screens/town_plaza_npcs.png`, `town_rabbits_grass_ring.png`
- [x] Prop theo khu + node quý — 2026-11-05 (release): `tree_burnt` phủ kín "Rừng Cháy" (Trại KV, cây đào lọt vào vùng cũng đổi thành cây cháy), thông / bụi / khúc gỗ / vách mỏ / hang / xe goòng / lều sơn trại / lều chỉ huy đã đặt; node quý có vầng sáng nhấp nháy sau ảnh, nhãn tên y −66 (`screens/release_burnt_forest.png`, `release_rare_nodes_aura.png`; layout `docs/map_layout_*.svg/png` dựng lại)
- [!] Web (Chrome swiftshader): 1 lần đổi sang Doanh trại Khăn Vàng bị treo hình — `RangeError: Invalid array length` trong `glGenVertexArrays`; tải lại trang thì vào được. Chưa rõ do máy ảo GL hay rò VAO, cần thử trên GPU thật

- [x] Client nhận bộ ảnh UI (`ui_*`: khung 9-slice, nút 3 trạng thái, joystick, nút kỹ năng, thanh máu/nội lực/kinh nghiệm, avatar, logo) từ `art/ui/` — 2026-11-05: chép vào `client/assets/ui/` (lề theo `art/ui/notes.md`, thiếu ảnh thì vẽ procedural như cũ); logo + khung + nút trên màn đăng nhập, khung người chơi 136 px + avatar + thanh HP/MP/EXP, joystick, nút kỹ năng + lớp hồi chiêu (`screens/release_login_logo_uikit.png`, `release_hud_fps_skills.png`)
- [~] Gắn âm thanh + nhạc nền vào game (đọc `client/assets/audio/audio.json`) — 2026-11-05: `client/scripts/snd.gd` + móc ở hud/login/main/world, chạy web không lỗi console; chưa nghe thử thật (Chrome headless không có loa)

## E. Test (đã hoãn, làm sau)
- [x] Bot test toàn bộ hệ thống trên 5 map (cập nhật `server/src/bin/bot.rs` theo map 4800×3600 + cổng) — 2026-11-05: 45/45 PASS, "0 lỗi" trên cổng phụ + DATA_DIR tạm (vị trí lấy từ welcome/defs; nhiệm vụ q1, chợ mua/bán + thuế, shop mua/bán, giết thỏ + loot, khai thác thảo dược, cổng sang rung_dong và quay về, trang bị)
- [x] Client: kiểm tra mật khẩu 6–64 ký tự ngay trên form đăng nhập — 2026-11-05: báo lỗi tên / mật khẩu ngay dưới nút (`screens/predeploy_login_validation.png`)
- [ ] Nhiệm vụ trải qua nhiều map (q1–q8, qd1)
- [ ] Đổi kênh
- [ ] Test tải nhiều người (đã bỏ test 500 bot, cân nhắc làm lại sau)

## G. Chuẩn bị chạy thật (ưu tiên ngay sau luồng 2)
- [~] Âm thanh: tiếng đánh / kỹ năng / trúng đòn / nhặt đồ / lên cấp / bấm nút — đã tạo file (43 SFX trong `client/assets/audio/sfx/`, xem `art/audio/notes.md`); 2026-11-05: đã gắn qua `snd.gd`, chưa nghe kiểm tra trên máy thật
- [~] Nhạc nền: nhạc thành, nhạc từng khu, nhạc đánh boss (có nút tắt/bật trong cài đặt) — đã tạo file (6 bài lặp trong `client/assets/audio/music/`, nghe thử `art/audio/preview.html`); 2026-11-05: đã gắn qua `snd.gd` (đổi theo map), chưa nghe kiểm tra trên máy thật
- [~] Đưa lên server thật: pagodaonline.site/tamquoc/ (đường dẫn con, chạy systemd không Docker) — 2026-11-05: đã viết `deploy/` (nginx, systemd, script build/cài, DEPLOY.md), đã test nginx thật trên máy local; **chưa deploy lên VPS**
- [ ] Test trên điện thoại thật (Android + iPhone, màn ngang): FPS, độ trễ, cảm ứng joystick
- [x] Khoá tối đa 60fps (`max_fps = 60`) + hiện số FPS cạnh ping — 2026-11-05: `project.godot` + `Engine.max_fps`, nhãn "Ping N ms / FPS 60" có viền dưới minimap (`screens/release_hud_fps_skills.png`)
- [x] Lưu dữ liệu bằng database (SQLite hoặc Postgres) thay cho file JSON — 2026-11-05: SQLite `DATA_DIR/game.db` (WAL, luồng ghi riêng), tự nhập JSON cũ rồi đổi tên `*.migrated`; sao lưu xem `server/README.md`
- [x] Bảo mật đăng nhập: băm mật khẩu bằng argon2/bcrypt, giới hạn số lần nhập sai — 2026-11-05: argon2id (hash sha256 cũ tự đổi khi đăng nhập), sai 5 lần/5 phút mỗi tài khoản (20 lần mỗi IP) → khoá tạm; mật khẩu mới 6–64 ký tự
- [ ] Hướng dẫn người mới: lần đầu vào game chỉ cách di chuyển, đánh, nhận nhiệm vụ

## I. Tìm đường & tránh vật cản (`PATHFINDING.md`, nhánh hero-pathfinding)
- [x] Hình va chạm theo chân vật (tròn/hộp/đa giác) cấu hình JSON, server chặn (cây, đá, lều, nhà, NPC…) — unit test + bot
- [x] Lưới điều hướng mỗi map + sửa mapgen để cổng/NPC/node/trại luôn tới được — test 5 map
- [x] Trượt dọc vật cản thay vì đứng khựng (server + dự đoán client) — bot "đi vào cây → trượt qua"
- [x] Chạm-để-đi: A* client + làm mượt, đích bị chặn → ô gần nhất, joystick huỷ — thấy chạy trên web (ảnh docs/screens/pathfinding)
- [x] Chạm quái → tìm đường tới & đánh — thấy chạy trên web
- [x] Quái đuổi vòng vật cản (A* có ngân sách) + giãn cách mềm — unit test + bot (quái không đứng trong vật cản)
- [x] Lớp debug F3 / `/nav`
- [~] Nhiều người chơi thật cùng chỗ (mới thử 1 client + bot + đám quái trong trại)

## J. Auto Battle + phím tắt kỹ năng 1–4 (chi tiết: `AUTO_BATTLE.md`)
- [x] Server kiểm cast có mã lý do (`cast_res`: locked/cooldown/mp/no_target/range/rate/dead), từ chối không trừ MP / không tính hồi chiêu, giới hạn 8 cast/giây — bot 61/61 PASS + 4 unit test (2026-11-05)
- [x] Hồi chiêu do server xác nhận, gửi lại khi vào game (lưu qua relog trong `PlayerSave.cd_ready`) — bot "cooldown state sent on (re)join"
- [x] Cấu hình ô (thứ tự, AUTO từng ô, chế độ chọn quái) lưu theo nhân vật trên server (JSON trong `players.data`, không cần migration) — thấy giữ nguyên sau relog trên web (`screens/autobattle_13_*`)
- [x] Nút AUTO: tìm quái, đi tới, ra kỹ năng + đánh thường, đổi mục tiêu khi quái chết — web, Rừng Đông (`screens/autobattle_01..03_*`)
- [x] Tắt AUTO giữa trận dừng ngay; joystick/phím di chuyển tạm dừng, tự chạy lại sau 1,5 s (`autobattle_05..07_*`)
- [x] Phím 1–4 + nút trên HUD: số phím, quạt hồi chiêu + giây, mờ khi thiếu MP, viền sẵn sàng, khoá "Cấp N", tooltip khi rê chuột, toast lý do (`autobattle_08..12_*`)
- [x] AUTO từng ô tắt → chỉ đánh thường (`autobattle_10_*`); đổi thứ tự ô (`autobattle_14..15_*`)
- [~] Chế độ "Ít máu nhất" / "Giữ mục tiêu" / "Chỉ trong tầm", bỏ qua quái không tới được (timeout 3 s / 8 s) — đã code, chưa test riêng
- [~] Giữ ô ≥ 0,5 s trên cảm ứng hiện tooltip — chưa test trên điện thoại thật
- [~] `world.auto_move_toward()` dùng tìm đường (goal `auto` đi qua A* sau khi gộp nhánh) — chờ kiểm trên web

## K. Chat cá nhân + bong bóng chat
- [x] Server kênh `pm`: tìm tên không phân biệt hoa/thường trên mọi map/kênh, offline → "Người chơi không trực tuyến", chặn tự nhắn mình, chung giới hạn 1 tin/1,5s + 120 ký tự, gửi người nhận + echo người gửi; chỉ online, không lưu tin — bot 78/78 PASS
- [x] Kênh `near` (Gần): chỉ người cùng bản sao trong bán kính AOI (bot: nghe ở gần, không nghe ở ~1500px); `eid` người nói trong tin `world`/`near`
- [x] Bong bóng chat trên đầu nhân vật (5 s, ≤ 60 ký tự, xuống dòng, tin mới thay tin cũ, z cao trên tên/cây; tin riêng không có bong bóng) — web (`screens/chat_01_*`)
- [x] Tab Gần (mặc định gửi) / Thế giới / Bang hội / Riêng (màu hồng), ô "Gửi tới", `/w tên nội dung` — web (`screens/chat_02_*`)
- [x] Chọn người chơi khác → nút "Nhắn riêng" dưới khung mục tiêu; tin riêng khi chat đóng → toast + "Chat •N" — web
- [~] `/r` trả lời người vừa nhắn, chạm tên trong dòng chat để nhắn riêng — smoke OK, chưa thử trên web/điện thoại

## L. PK (đánh người chơi)
- [x] Server: cờ PK tự nguyện (cấp ≥ 10, bật sau 5 s, tắt chỉ khi 30 s không giao tranh), chỉ hai người cùng bật mới đánh được nhau, Trác Quận không PvP, điểm PK + đỏ tên (≥ 3), giảm 1 điểm/10 phút, mất 2%/5% exp, thông báo kênh Gần, lưu qua relog — bot (TEST_CHEATS=1) PASS
- [x] AUTO / đánh không mục tiêu không bao giờ chọn người chơi — bot + smoke
- [x] Client: nút PK (TẮT / đếm ngược 5 s / BẬT), tên cam + hình thoi khi bật PK, chạm người chơi đánh được → chọn + đánh (khung mục tiêu "» tên [PK] «") — web (`screens/pk_01_*`, `pk_02_*`)
- [~] "Vùng an toàn" ở thành, tên đỏ, màn tử trận ghi ai hạ gục, số điểm PK trên nút — smoke OK, chưa xem trên web

## M. Trang bị (chi tiết: `KE_HOACH_TRANG_BI.md`) — ảnh: agent Meshy
- [x] M0 — Thử pipeline: P3 Thiết Giáp `chien_nam` 3 hướng + lớp mũ `helm_chien_p3` + lớp tóc `hair_chien_nam` + lớp `hero_chien_nam_p3_fg` + `weapon_dao_p3` + `hand_anchor.json` (chien) — 2026-11-05: đã chép client + sprites.json, đạt §10, tốn 33 credit (còn 225); thứ tự vẽ lớp xem `art/gear/notes.md`; AD duyệt; chỉnh màu (thép lạnh sáng, viền đỏ rõ) + thu mũ side 92% / up 85%, đã chép lại client (0 credit). Ảnh gốc rig 5 hero còn lại đã dựng lại từ kho Meshy (sẵn cho M2). M1 chờ nạp credit
- [x] M1 — Vũ khí P1–P4 (24 cái) + `hand_anchor.json` cả 3 hệ — 2026-11-06: 24 vũ khí (thương vẽ lại mũi lá đối xứng + tua đỏ; quạt P2–P4 đổi màu cán), `hand_anchor.json` 6 hero (`classes.<hệ>` + `<hệ>_nu`); ảnh duyệt `art/gear/A/`
- [x] M2 — Giáp P1, P2: 3 hệ × 2 giới — 2026-11-06: đủ 12 bộ × 3 hướng (sheet giáp + `helm_<hệ>_p<n>[_nu]` + fg; tóc `hair_<hero>`), đạt §10; ảnh duyệt `art/gear/B`, `D`, `P2/`
- [x] M3 — Giáp P3, P4: 3 hệ × 2 giới — 2026-11-06: đủ 12/12 bộ (`art/gear/`, `art/gear/P34/{muu,chien,cung}/`). Sheet giáp giữ tóc gáy/tai/mép tóc gốc (đường cắt như P1) để chồng đúng lớp tóc chung `hair_<hero>_<dir>`; không có lớp tóc riêng theo giáp
- [x] M4 — Icon giày / nhẫn / dây chuyền P1–P4 — 2026-11-06: 56 icon (thêm bao tay `glove`, đai lưng `belt`, ngọc bội `jade`; đai lưng P2–P4 + dây chuyền P1 đã sửa) + `icon_cape_p1..p4`; ảnh duyệt `art/gear/C/`, `icon2/`
- [x] Áo choàng P1–P4 × 3 hướng (dùng chung) + `cape_anchor.json` (6 hero) — 2026-11-06; ảnh duyệt `art/gear/cape/`
- [x] Đ2 — Đợt 2: giáp + mũ P5 Long Văn / P6 Thiên Tướng, 3 hệ × 2 giới × 3 hướng — 2026-11-06: đủ 12/12 bộ (sheet giáp đã cấy tóc gốc + `helm_<hệ>_p<n>[_nu]` + fg từ render gốc), đạt §10 (0 màu ngoài §6, 0 mảnh rời giáp+mũ / giáp+tóc chung, đáy 119); P5 đen tuyền + vàng + ngọc, P6 ngà + vàng + đỏ son, viền màu hệ; không áo choàng / hào quang trong sheet; ảnh duyệt `art/gear/P56/{chien,muu,cung}/`, gộp `art/gear/P56/tonghop/preview_p4p5p6_all.png`
- [x] Đ2 — Vũ khí P5, P6 (12 món, cán / điểm cầm như P4, `hand_anchor.json` không đổi) — `art/gear/P56/weapon/`
- [x] Đ2 — Áo choàng P5, P6 × 3 hướng (P6 dài tới mắt cá, viền vàng; vừa ô 64, `cape_anchor.json` không đổi) + `icon_cape_p5/p6` — `art/gear/P56/cape/`
- [x] Đ2 — Icon P5, P6: giày / nhẫn / bao tay / đai lưng theo hệ, dây chuyền, ngọc bội (28) + `icon_armor_<hệ>_p5/p6`, `icon_helmet_<hệ>_p5/p6` (12, cắt từ ảnh pro) — `art/gear/P56/icon/`. Credit đợt 2: 444 / 800 (key 2, số dư 2.104)
- **Lập trình trang bị đợt 1 (cấp 10–100, P1–P4)** — `server/src/gear.rs`, `client/scripts/gear_draw.gd`
- [x] Server: 10 ô (thêm neck, cape, gloves, belt, jade; giữ ID cũ, save cũ tải được — không migration); sinh 270 món cấp 10…100 (`eq_<slot>_<hệ>_<lv>`, vũ khí `eq_<loại>_<lv>`, `eq_neck|jade|cape_<lv>`), chỉ số theo công thức cấp × độ hiếm, `tier`/`wtype`/`icon` trong defs — cargo test
- [x] Server: `ent.gear` {w,a,h,c,r} gửi khi đổi, người khác thấy; `me.equip` đủ 10 ô + thú cưỡi; `/gear <lv> [b]` (TEST_CHEATS) — bot
- [~] Quái rơi đồ theo dải cấp (3%, boss 1 món), Thợ rèn Mã bán bậc cấp 10 (lọc theo hệ) — cargo test, chưa thử tay trong game
- [x] Client: ghép lớp giáp → mũ/tóc → vũ khí (hand_anchor, dir_rot, `classes.<hệ>_nu`) → fg → mũ/tóc theo `helm_over_weapon`; mọi hướng + lật side, cưỡi ngựa; phẩm giáp/mũ chưa có ảnh → lùi về phẩm thấp hơn đã có (P2→P1, P4→P3); thiếu sheet giới (chiến/mưu nữ) → sheet hero gốc sạch — web (`screens/gear_01.png`, 9 hàng)
- [x] Vũ khí không tháo được (server từ chối `unequip weapon`, client ẩn nút Tháo), chỉ đổi bằng vũ khí khác; save thiếu vũ khí → trao Kiếm Gỗ khi vào game — bot
- [x] Client: độ hiếm → vòng sáng chân + viền vũ khí (Hiếm xanh, Sử thi tím + hạt, Huyền thoại cam) — web (`screens/gear_01.png`)
- [~] Client: túi đồ 10 ô + thú cưỡi, icon theo phẩm (vũ khí dùng sprite, giáp/mũ dùng icon cũ), tooltip yêu cầu cấp / hệ (đỏ khi chưa đạt) — smoke OK, chưa xem trên web
- [ ] Áo choàng: chờ ảnh `cape_p<n>_<dir>` (code đã vẽ nếu có, cùng lưới sheet hero — cần kiểm lại khi có `cape_anchor.json`); chỉ số "kháng" của dây chuyền / ngọc bội tạm cộng vào Thủ

## F. Hệ thống làm sau (quay lại sau khi màn hình hoàn chỉnh)
- [ ] Rà soát và hoàn thiện từng hệ thống: bang phái, chợ, đúc đồ / cường hóa, kho, thú cưỡi
- [ ] Cân bằng chỉ số và kinh nghiệm
- [ ] Export Android APK / iOS
- [ ] Map 2 (Thanh Châu)

## H. Giai đoạn 2 — 35 map · 70 quái · cấp 180 · vũ khí (chi tiết: `KE_HOACH_GD2.md`, `KICH_BAN_NHIEM_VU.md`)
- [x] Chốt kế hoạch GĐ2 — 2026-11-06: thêm 30 map (7 vùng), cấp tối đa 180, M1 trước
- [x] Kịch bản nhiệm vụ 7 vùng (73 chính, 15 phụ, 12 lặp lại) — `KICH_BAN_NHIEM_VU.md`
- [ ] M1 — L1 dữ liệu tách khỏi code (map / quái / item / nhiệm vụ / rơi đồ), mapgen theo mẫu biome
- [ ] M1 — L2 khung vùng (khoá vùng, Trạm dịch, cấp tối đa 180, đường cong exp)
- [ ] M1 — L3 AI quái theo kiểu (xung phong, tầm xa, phép vùng, triệu hồi, tự nổ, tinh anh, boss nhiều giai đoạn)
- [ ] M2 — L4 hệ thống vũ khí (2 loại/hệ biến đổi kỹ năng, đổi vũ khí, bậc, độ hiếm, dòng phụ, +15, tinh luyện, khảm ngọc, thức tỉnh, thần binh)
- [ ] M2 — L5 client ghép lớp vũ khí + giao diện vũ khí
- [ ] M2 — Ảnh: tách lớp vũ khí + `hand_anchor.json` cho 6 hero
- [ ] M3 — Vùng 2 Quảng Tông hoàn chỉnh (5 map, 10 quái, nhiệm vụ, ảnh, âm thanh)
- [ ] M4 — Vùng 3 Lạc Dương / Hổ Lao
- [ ] M4 — Vùng 4 Từ Châu / Hạ Phì
- [ ] M4 — Vùng 5 Quan Độ / Hà Bắc
- [ ] M4 — Vùng 6 Kinh Châu / Xích Bích
- [ ] M4 — Vùng 7 Ích Châu / Hán Trung
- [ ] M5 — Cân bằng 1→180, test tải, đánh bóng
- [x] Ảnh GĐ2 đợt A — vùng 1 bổ sung + vùng 2 + vùng 3 (25 quái/tinh anh/boss × 3 hướng: 5 vùng 1, 10 vùng 2, 10 vùng 3 — 6 tinh anh có hàng skill, 2 kỵ HR 160×128, 2 boss 256²; 8 NPC + xe tù; 10 biome: terrain + decal + prop; 26 icon/fx; sprites.json 703 → 738; credit 624) — 2026-11-06; ảnh duyệt art/gd2/tonghop/
- [x] Ảnh GĐ2 đợt A tồn — 2026-11-06: tường Hổ Lao dọc + fx_boss_* không cần (code dùng tường ngang, fx_mon_set / fx_hoanh_tao); IoU Godot/Python kỵ binh Khăn Vàng đạt (≥ 0,9991); sửa Lữ Bố (lông trĩ mảnh, lộ ngựa down/up, 0 credit)
- [x] Ảnh GĐ2 đợt B — vùng 4 + vùng 5 (20 quái/tinh anh/boss × 3 hướng: mỗi vùng 6 thường + 2 tinh anh có hàng skill + 1 kỵ HR 160×128 + 1 boss 256²; 6 NPC; 10 biome: terrain + 4 decal + prop, tường/cổng skin `xuzhou` và `ye`; 3 fx + 4 icon; 203 file mới; sprites.json 749 → 972; credit 432) — 2026-11-06; ảnh duyệt art/gd2/tonghop_b/
- [x] Ảnh GĐ2 đợt C — vùng 6 + vùng 7 (20 quái/tinh anh/boss × 3 hướng: vùng 6 = 6 thường + Hứa Chử, Hạ Hầu Đôn + Hổ Báo kỵ HR + boss Tào Tháo; vùng 7 = 7 thường + Trương Nhiệm + Hạ Hầu Uyên HR tinh anh + boss Tào Tháo Hán Trung (đổi màu); 8 NPC + Thất Tinh Đàn; 10 biome: terrain + 4 decal + prop, tường/cổng skin `xinye` và `hanzhong`, cầu Trường Bản + bản gãy; 2 fx + 2 icon + khung danh hiệu 三國英雄; 220 file mới; sprites.json 972 → 1212; credit 432) — 2026-11-06; ảnh duyệt art/gd2/tonghop_c/
- Phần lập trình đưa ảnh GĐ2 vào game: xem `art/gd2/GODOT_TASKS.md`

- [x] Admin web chỉ local (`ADMIN_TOKEN` ≥ 12 ký tự, http://127.0.0.1:7780): tặng đồ/nguyên liệu/vàng/bộ đồ, cấp/EXP/kỹ năng, bất tử/một đòn/tốc độ, dịch chuyển, gọi/giết quái, hồi boss, thông báo, cấu hình runtime (EXP/vàng/rơi/khai thác/hồi quái ×, cường hóa 100%, thời gian PK) — 2026-11-06: bot 104/104 PASS (+3 kiểm admin), kiểm admin tắt khi không có token; xem `server/README.md`
