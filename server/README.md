# Anh Hùng Tam Quốc — Game server (Rust)

Server realtime, server-authoritative, WebSocket + JSON. Giao thức: `../docs/PROTOCOL.md`.

## Chạy

```bash
cd server
cargo run --release                 # ws://0.0.0.0:7777
PORT=9000 DATA_DIR=/tmp/tq cargo run --release
```

### Biến môi trường

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `PORT` | `7777` | Cổng WebSocket |
| `BIND` | `0.0.0.0` | Địa chỉ nghe (VPS: `127.0.0.1`, chỉ nginx gọi vào) |
| `DATA_DIR` | `data` | Thư mục dữ liệu, chứa `game.db` |
| `CHANNEL_CAP` | `150` | Số người tối đa mỗi kênh / map |
| `LOGIN_MAX_FAIL_ACCOUNT` | `5` | Số lần sai mật khẩu tối đa trong 5 phút cho mỗi tài khoản |
| `LOGIN_MAX_FAIL_IP` | `20` | Số lần sai mật khẩu tối đa trong 5 phút cho mỗi IP |
| `ADMIN_TOKEN` | *(trống = tắt)* | Bật trang admin **chỉ local** (≥ 12 ký tự). KHÔNG BAO GIỜ đặt ở production |
| `ADMIN_PORT` | `7780` | Cổng trang admin (luôn nghe 127.0.0.1; `ADMIN_BIND=0.0.0.0` chỉ được nhận trong docker) |

### Lưu dữ liệu (SQLite)

- Toàn bộ dữ liệu nằm trong **một file `DATA_DIR/game.db`** (SQLite, chế độ WAL; khi đang chạy có thêm `game.db-wal`, `game.db-shm`).
- Bảng: `players` (khoá `name_key` = tên viết thường; cột `name`, `pass_hash`, `cls`, `lv`, `created_at`, `updated_at`;
  cột `data` = dữ liệu nhân vật dạng JSON), `guilds` (mỗi bang một dòng, `data` JSON), `market_listings`,
  `market_proceeds` (tiền bán hàng chờ người bán đang offline), `meta`.
- Tự lưu mỗi 30s (rải đều theo tick), khi người chơi thoát, và khi nhận SIGINT / SIGTERM. Mọi lệnh ghi/đọc DB chạy trên
  một luồng riêng (`db-writer`) qua channel, vòng lặp game 20Hz không bao giờ chờ ổ đĩa.
- **Chuyển dữ liệu cũ:** lần đầu chạy, nếu `game.db` còn trống mà có file JSON cũ (`players/*.json`, `guilds.json`,
  `market.json`), server nhập hết vào `game.db` rồi đổi tên thành `players.migrated/`, `guilds.json.migrated`,
  `market.json.migrated` (không xoá). File JSON hỏng được bỏ qua và ghi log.
- Xem nhanh: `sqlite3 data/game.db "select name, lv, datetime(updated_at,'unixepoch') from players order by lv desc limit 20"`.

### Sao lưu `game.db`

Không chép thẳng file khi server đang chạy (có thể thiếu phần trong `-wal`). Dùng lệnh backup của SQLite, chạy được lúc server đang chạy:

```bash
sqlite3 /opt/tamquoc/data/game.db ".backup '/var/backups/tamquoc/game-$(date +%F-%H%M).db'"
```

Hoặc dừng service (`systemctl stop tamquoc`, server lưu hết rồi thoát) rồi chép `game.db`. Khôi phục: dừng service, chép file backup
thành `game.db` (xoá `game.db-wal`/`game.db-shm` cũ nếu có), chạy lại.

### Đăng nhập

- Mật khẩu băm bằng **argon2id** (muối ngẫu nhiên, chuỗi PHC). Tài khoản cũ dùng `sha256(tên:mật khẩu)` được tự đổi sang argon2
  ở lần đăng nhập đúng đầu tiên. Việc đọc DB + kiểm tra argon2 chạy ngoài vòng lặp game, kết quả gửi lại dạng sự kiện.
- Tạo nhân vật mới: mật khẩu 6–64 ký tự (tài khoản cũ có mật khẩu ngắn hơn vẫn đăng nhập được).
- Giới hạn sai mật khẩu: quá 5 lần / 5 phút cho một tài khoản (hoặc 20 lần / 5 phút cho một IP) → báo
  "Sai mật khẩu quá nhiều lần, thử lại sau N phút". Bộ đếm nằm trong RAM (khởi động lại server thì xoá).
- IP người chơi: lấy từ header `CF-Connecting-IP` / `X-Real-IP` (nginx đặt) **chỉ khi** kết nối đến từ localhost hoặc mạng nội bộ;
  còn lại dùng địa chỉ kết nối.

## Admin web (chỉ local)

Trang test nhanh: tặng đồ / nguyên liệu / vàng, đặt cấp, cộng EXP, max kỹ năng, bất tử, một đòn ×100, tốc độ ×,
dịch chuyển (NPC / cổng / trại quái / x,y), gọi quái (boss) cạnh người chơi, giết hết quái, hồi boss, thông báo toàn server,
xem map/kênh, và cấu hình runtime (EXP ×, vàng ×, rơi đồ ×, khai thác ×, hồi quái ×, cường hóa 100%, thời gian PK).
Người online thấy thay đổi ngay; người offline được sửa trực tiếp trong `game.db`.

```bash
# docker (từ thư mục server-hero-tam-quoc): compose chỉ mở 127.0.0.1:7780
ADMIN_TOKEN=doi-thanh-chuoi-dai-bi-mat docker compose up -d --build server
# hoặc chạy thẳng
cd server && ADMIN_TOKEN=doi-thanh-chuoi-dai-bi-mat PORT=7777 cargo run --release
```

Mở http://127.0.0.1:7780, dán token, bấm "Lưu token" (lưu trong localStorage của trình duyệt).

- **Tắt mặc định**: không có `ADMIN_TOKEN` (hoặc < 12 ký tự) → không mở cổng admin, cấu hình runtime giữ nguyên như game thường.
- Chỉ nghe `127.0.0.1`; chặn Host lạ (chống DNS rebinding); mọi `/api/*` cần header `X-Admin-Token`; log `[admin] <hành động>`.
- Thay đổi chạy trong tick của world (qua channel như input người chơi). Cờ bất tử / một đòn / tốc độ chỉ cho người online, mất khi thoát.
- Cấu hình runtime chỉ lưu khi bấm "Áp dụng + Lưu" → `DATA_DIR/admin_config.json` (bản native: `server/data/admin_config.json`),
  chỉ được nạp khi admin bật.
- Cấp tối đa của game hiện là 30 (`MAX_LV`), đồ có cấp 10–100.
- Production (`deploy/`): `run-server.sh` và `tamquoc.service` chủ động xoá `ADMIN_TOKEN` — **không bao giờ** đặt biến này trên VPS.

## Test tích hợp (bot)

```bash
PORT=7790 DATA_DIR=/tmp/tq-test cargo run --release &   # server test (DB riêng trong /tmp/tq-test/game.db)
cargo run --release --bin bot -- ws://127.0.0.1:7790
```

Bot tạo 2 nhân vật, kiểm tra: login/welcome/me/snap, ping, học kỹ năng, nhiệm vụ q1 (nhận → nói chuyện Trương Phi → trả),
chợ (đăng bán → người khác mua → thuế 5%), chat, bang hội, mua đồ tạp hóa, đi ra Rừng Đông đánh Thỏ Rừng, khai thác thảo dược,
tháo/mặc trang bị. Thoát mã 1 nếu có lỗi.

Admin: chạy server với `ADMIN_TOKEN=... ADMIN_PORT=7791` và bot với `BOT_ADMIN_TOKEN=... BOT_ADMIN_PORT=7791` → kiểm trang `/`,
401 khi thiếu/sai token, tặng đồ cho người online. Không đặt `BOT_ADMIN_TOKEN` → bot kiểm cổng admin đang tắt
(`--only-admin` chỉ chạy phần này).

## Cấu trúc

| File | Nội dung |
|---|---|
| `src/main.rs` | Khởi động, vòng lặp game 20Hz, Ctrl-C lưu dữ liệu |
| `src/net.rs` | Nhận kết nối WebSocket, task đọc/ghi mỗi kết nối |
| `src/data.rs` | Toàn bộ dữ liệu: vật phẩm, kỹ năng, quái, NPC, nhiệm vụ, công thức, bản đồ Trác Quận |
| `src/world.rs` | Trạng thái thế giới, đăng nhập, di chuyển, hồi phục, snapshot, gói `me` |
| `src/combat.rs` | Quái + AI (lang thang, phát hiện, đuổi, đánh, quay về), kỹ năng, sát thương, exp, chết |
| `src/systems.rs` | Đồ đạc, thú cưỡi, hồi sinh, khai thác, NPC, nhiệm vụ, cửa hàng, đúc + cường hóa, điểm kỹ năng, kho |
| `src/social.rs` | Bang hội, chợ giao dịch, chat |
| `src/player.rs`, `src/items.rs` | Người chơi + chỉ số, túi đồ |
| `src/db.rs` | SQLite: schema, luồng ghi riêng, chuyển dữ liệu JSON cũ |
| `src/auth.rs` | Băm mật khẩu argon2id, đổi hash cũ, giới hạn sai mật khẩu |
| `src/save.rs` | Đọc file JSON cũ (chỉ dùng khi chuyển dữ liệu) |
| `src/admin.rs`, `src/admin.html` | Trang admin chỉ local (bật bằng `ADMIN_TOKEN`) |
| `src/bin/bot.rs` | Bot test tích hợp |

Để thêm nội dung (quái, đồ, nhiệm vụ, map mới) chỉ cần sửa `src/data.rs` — client nhận định nghĩa qua `welcome.defs`.


### Admin trên server thật (không cần sửa nginx)
- Trên VPS thêm vào `deploy/tamquoc.env`: `ADMIN_TOKEN=<openssl rand -base64 36>` (≥ 32 ký tự, KHÁC key dev trong docker-compose.yml), rồi build web + restart daemon.
- Mở `https://dichuaonline.site/anh-hung-tam-quoc/admin.html`, dán key. Lệnh đi qua WebSocket game (`…/ws`); sai key 5 lần / 10 phút → khoá IP 15 phút; mọi lệnh ghi log `[admin] (ws <ip>) <lệnh>`.
- Tắt: xoá dòng ADMIN_TOKEN rồi restart.
