# Anh Hùng Tam Quốc — Client (Godot 4)

Client 2D cho điện thoại (ngang 1280×720, renderer GL Compatibility). Toàn bộ dữ liệu game (item, kỹ năng,
quái, NPC, nhiệm vụ, công thức, bản đồ) nhận từ server trong `welcome` — xem `../docs/PROTOCOL.md`.
Hình vẽ tạm theo `../docs/STYLE_GUIDE.md` (bảng màu ở `scripts/palette.gd`); sprite thật thả vào `assets/sprites/`.

## Chạy

```bash
godot --path client                 # mở game (cần server Rust chạy ở ws://127.0.0.1:7777)
godot -e --path client              # mở editor
```

Desktop: WASD/mũi tên để đi, chuột thay cho chạm. Chạm đất trống = đi tới; chạm quái = chọn mục tiêu;
chạm NPC / mỏ = tự đi tới rồi mở / khai thác; giữ nút **Đánh** để đánh liên tục.

## Kiểm tra không cần server

```bash
godot --headless --path client --import                       # bắt lỗi parse
godot --headless --path client -- --smoke                     # bơm dữ liệu giả, mở mọi cửa sổ → "SMOKE OK"
PORT=7790 godot --headless --path client --script res://tools/mock_server.gd &   # mock server WS
PROBE_URL=ws://127.0.0.1:7790 godot --headless --path client -- --login-probe   # đăng nhập thử
```

## Cấu trúc

| File | Vai trò |
|---|---|
| `scripts/net.gd` (autoload `Net`) | WebSocket JSON, ping 5s |
| `scripts/game.gd` (autoload `G`) | defs, map, trạng thái `me`, helper dữ liệu, theme UI |
| `scripts/palette.gd` (`Pal`) | Bảng màu STYLE_GUIDE §6 + `shade()`/`hi()` cel-shade |
| `scripts/main.gd` | Login ⇄ World |
| `scripts/world.gd` | Bản đồ, y-sort, camera, dự đoán chuyển động, nội suy, chạm, tự đi tới, ra chiêu |
| `scripts/map_renderer.gd` / `deco_view.gd` / `node_view.gd` | Nền đất / vật thể / điểm khai thác |
| `scripts/entity_view.gd` | Nhân vật, quái, NPC, ngựa (procedural hoặc sprite sheet) |
| `scripts/fx.gd` | Hiệu ứng kỹ năng (additive) + số sát thương |
| `scripts/hud.gd`, `joystick.gd`, `touch_button.gd` | HUD đa điểm chạm |
| `scripts/ui/*` | Túi đồ, NPC (nhiệm vụ, shop, rèn, cường hóa, kho, chợ, bang), kỹ năng, nhiệm vụ, chat |

## Ảnh thật & manifest

Danh sách tên file ảnh, bảng VFX, decal và manifest `assets/sprites/sprites.json` (ghi đè số hàng/frame, ô, fps,
điểm yên ngựa / hông người cưỡi): xem [assets/sprites/README.md](assets/sprites/README.md).

## Bản đồ lớn, kênh, hiển thị đông người

- Bản đồ 9600×7200 vẽ theo ô 1200×900 (ô ngoài màn hình không tốn thời gian vẽ); đường, suối, cầu lấy từ `map.roads / water / bridges`.
- Kênh: nút **Kênh N** dưới minimap mở bảng kênh (đổi kênh, số người) và tuỳ chọn **Ẩn người chơi khác**.
- Chỉ vẽ 60 người chơi khác gần nhất; trên 30 người trong màn hình thì ẩn tên người khác.

## Xuất bản điện thoại

1. Editor → **Editor > Manage Export Templates** → tải template 4.x đúng phiên bản.
2. **Android:** cài Android SDK + JDK 17, khai báo trong Editor Settings > Export > Android; Project > Export > Add Android;
   bật *Internet* permission; orientation đã đặt *sensor landscape*. Server phải là `ws://IP-LAN:7777` (hoặc `wss://` qua proxy) —
   Android 9+ chặn cleartext nên production nên dùng `wss://`.
3. **iOS:** cần macOS + Xcode; Project > Export > Add iOS, điền Team ID / bundle id, export ra project Xcode rồi build.
   iOS ATS yêu cầu `wss://` cho server thật.
