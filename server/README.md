# Anh Hùng Tam Quốc — Game server (Rust)

Server realtime, server-authoritative, WebSocket + JSON. Giao thức: `../docs/PROTOCOL.md`.

## Chạy

```bash
cd server
cargo run --release                 # ws://0.0.0.0:7777
PORT=9000 DATA_DIR=/tmp/tq cargo run --release
```

- `PORT` (mặc định 7777), `DATA_DIR` (mặc định `data/`).
- Dữ liệu lưu JSON: `data/players/<tên>.json`, `data/guilds.json`, `data/market.json`. Tự lưu mỗi 30s, khi người chơi thoát và khi Ctrl-C.

## Test tích hợp (bot)

```bash
PORT=7790 DATA_DIR=/tmp/tq-test cargo run --release &   # server test
cargo run --release --bin bot -- ws://127.0.0.1:7790
```

Bot tạo 2 nhân vật, kiểm tra: login/welcome/me/snap, ping, học kỹ năng, nhiệm vụ q1 (nhận → nói chuyện Trương Phi → trả),
chợ (đăng bán → người khác mua → thuế 5%), chat, bang hội, mua đồ tạp hóa, đi ra Rừng Đông đánh Thỏ Rừng, khai thác thảo dược,
tháo/mặc trang bị. Thoát mã 1 nếu có lỗi.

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
| `src/player.rs`, `src/items.rs`, `src/save.rs` | Người chơi + chỉ số, túi đồ, lưu file |
| `src/bin/bot.rs` | Bot test tích hợp |

Để thêm nội dung (quái, đồ, nhiệm vụ, map mới) chỉ cần sửa `src/data.rs` — client nhận định nghĩa qua `welcome.defs`.
