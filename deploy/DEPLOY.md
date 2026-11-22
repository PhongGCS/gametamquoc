# Deploy Anh Hùng Tam Quốc lên VPS (cạnh pagoda)

Địa chỉ: **https://dichuaonline.site/anh-hung-tam-quoc/**

```
Trình duyệt ──https──> Cloudflare ──> nginx (khối server của dichuaonline.site)
                                        ├─ /anh-hung-tam-quoc/     → file tĩnh server-hero-tam-quoc/deploy/out/web/
                                        ├─ /anh-hung-tam-quoc/ws   → 127.0.0.1:7777 (tamquoc-server)
                                        └─ /, /ws ...    → pagoda như cũ (không đổi)
```

Không cần thêm DNS, chứng chỉ SSL hay Cloudflare rule. Đường dẫn `/anh-hung-tam-quoc/ws` đi TLS Full (strict) như các trang khác.
Rule Flexible của pagoda chỉ khớp đúng `/ws` (dùng "equals"), nên không ảnh hưởng tới game.

## Lần đầu (build ngay trên VPS, chạy bằng supervisor của FlashPanel)

Mã nguồn nằm trong repo pagoda trên VPS: `/home/dichuaonlinesite/dichuaonline.site/server-hero-tam-quoc`
(sau khi `git pull`). Viết tắt bên dưới: `G=/home/dichuaonlinesite/dichuaonline.site/server-hero-tam-quoc`.

**1. Build server** (cần `cc`: `sudo apt install -y build-essential`, vì SQLite được build kèm)
```sh
cd $G/server && CARGO_BUILD_JOBS=2 cargo build --release
```

**2. Build bản Web** (lần đầu tự tải Godot headless khoảng 70MB và template Web khoảng 10MB vào `$G/.tools`)
```sh
bash $G/deploy/build-web-server.sh        # → $G/deploy/out/web/
```

**3. Tạo daemon trong FlashPanel**
- Command: `bash /home/dichuaonlinesite/dichuaonline.site/server-hero-tam-quoc/deploy/run-server.sh`
- User: `dichuaonlinesite`
- Directory: `$G`

Mặc định server nghe `127.0.0.1:7777` và lưu dữ liệu ở `$G/data/game.db`.
Muốn đổi thì tạo `$G/deploy/tamquoc.env` (theo mẫu `tamquoc.env.example`, file này không vào git).
Server bắt SIGTERM của supervisor và lưu dữ liệu trước khi thoát.

**4. nginx:** dán `deploy/nginx-tamquoc.conf` vào **Custom Nginx config** của site dichuaonline.site, rồi chạy
`sudo nginx -t && sudo systemctl reload nginx`.

**5. Kiểm tra**
```sh
curl -sI https://dichuaonline.site/anh-hung-tam-quoc/ | head -3          # 200, text/html
curl -sI https://dichuaonline.site/anh-hung-tam-quoc/index.wasm | grep -i content-type   # application/wasm
supervisorctl tail daemon-XXXXXX:* stderr | head                     # lắng nghe ws://127.0.0.1:7777, 5 map
```

## Cập nhật các lần sau
```sh
cd /home/dichuaonlinesite/dichuaonline.site && git pull
# server đổi:
cd server-hero-tam-quoc/server && CARGO_BUILD_JOBS=2 cargo build --release && supervisorctl restart daemon-XXXXXX:*
# client đổi (không cần restart):
bash /home/dichuaonlinesite/dichuaonline.site/server-hero-tam-quoc/deploy/build-web-server.sh
```

Cách cũ (build web bằng Docker trên máy, chạy bằng systemd) vẫn còn: `build-web.sh`, `install-server.sh`, `tamquoc.service`.

## Lưu ý

- **Phải là nginx ≥ 1.21** để `.wasm` có kiểu `application/wasm`. Kiểm tra bằng `nginx -v`. Bản cũ hơn thì thêm dòng
  `application/wasm wasm;` vào `/etc/nginx/mime.types`.
  **Không** thêm khối `types {}` trong location, vì nó xoá cả bảng MIME và trang sẽ bị tải xuống thay vì mở game.
- **Cloudflare:** file `index.wasm` khoảng 40MB (nén gzip còn khoảng 12MB), vẫn nằm trong giới hạn cache.
  Header `no-cache` giúp người chơi luôn nhận bản mới sau mỗi lần deploy.
- **Ảnh / nhạc tải theo nhu cầu (thư mục `deploy/out/web/a/`):** ảnh nhân vật, quái, NPC, nhà cửa, hiệu ứng, chân dung,
  tranh Sử Ký và nhạc nền không nằm trong `index.pck` nữa (pck ~10MB thay vì 268MB — bản web giữ nguyên pck trong RAM,
  điện thoại hết bộ nhớ). Client tải từng file khi cần, service worker cất vào Cache Storage.
  - Tên file có mã băm nội dung → khối `location ^~ /anh-hung-tam-quoc/a/` trong `nginx-tamquoc.conf` cho cache 1 năm
    (dán lại file này vào FlashPanel khi cập nhật lần đầu). Không dán thì vẫn chạy, chỉ là trình duyệt hỏi lại server
    mỗi file.
  - Build lần đầu mã hoá ~4000 ảnh sang WebP (vài phút); các lần sau chỉ mã hoá ảnh đổi (cache `.build/asset-cache/`).
  - Mỗi lần build giữ thêm file của bản trước để người chưa tải lại trang vẫn tải được ảnh.
  - Gặp sự cố cần quay về kiểu cũ (mọi thứ trong pck): `TQ_REMOTE_ASSETS=0 bash deploy/build-web-server.sh`.
- **Sao lưu:** toàn bộ dữ liệu nằm trong `/home/dichuaonlinesite/dichuaonline.site/server-hero-tam-quoc/data/game.db` (SQLite, WAL). Sao lưu khi đang chạy:
  `sqlite3 /home/dichuaonlinesite/dichuaonline.site/server-hero-tam-quoc/data/game.db ".backup '/var/backups/tamquoc/game-$(date +%F).db'"` (cần `apt install sqlite3`),
  đừng `cp` thẳng file lúc server đang chạy. Bản cũ dùng JSON (`players/`, `guilds.json`, `market.json`) sẽ tự được nhập vào
  `game.db` ở lần chạy đầu, rồi đổi tên thành `*.migrated` — kiểm tra xong có thể tự xoá. Chi tiết: `server/README.md`.
- **Đã kiểm tra trên máy local** bằng nginx 1.27 thật (Docker):
  - `nginx -t` hợp lệ;
  - `/anh-hung-tam-quoc/` trả `text/html`, `.wasm` trả `application/wasm`;
  - `/anh-hung-tam-quoc/ws` nâng cấp WebSocket thành công (101);
  - mở trên Chrome đăng nhập được và vào được game.
