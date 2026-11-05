# Deploy Anh Hùng Tam Quốc lên VPS (cạnh pagoda)

Địa chỉ: **https://dichuaonline.site/anh-hung-tam-quoc/**

```
Trình duyệt ──https──> Cloudflare ──> nginx (khối server của dichuaonline.site)
                                        ├─ /anh-hung-tam-quoc/     → file tĩnh /opt/tamquoc/web/
                                        ├─ /anh-hung-tam-quoc/ws   → 127.0.0.1:7777 (tamquoc-server)
                                        └─ /, /ws ...    → pagoda như cũ (không đổi)
```

Không cần thêm DNS, chứng chỉ SSL hay Cloudflare rule. Đường dẫn `/anh-hung-tam-quoc/ws` đi TLS Full (strict) như các trang khác.
Rule Flexible của pagoda chỉ khớp đúng `/ws` (dùng "equals"), nên không ảnh hưởng tới game.

## Lần đầu

**1. Trên máy bạn (có Docker): build bản Web**
```sh
cd server-hero-tam-quoc
./deploy/build-web.sh                  # → deploy/out/tamquoc-web.tar.gz
```

**2. Upload lên VPS**
```sh
rsync -a --exclude target --exclude data server deploy  <user>@<vps>:~/tamquoc-src/
scp deploy/out/tamquoc-web.tar.gz <user>@<vps>:~/
```

**3. Trên VPS: build và chạy server** (cần `cargo`, giống cách build pagoda-server, **và trình biên dịch C**:
SQLite được build kèm (`rusqlite` feature `bundled`), Ubuntu/Debian: `sudo apt install build-essential`)
```sh
cd ~/tamquoc-src
sudo bash deploy/install-server.sh
```
Script này cài `/opt/tamquoc/tamquoc-server`, tạo `/etc/tamquoc/tamquoc.env` (quyền 600) và service systemd `tamquoc`.
Server chỉ nghe `127.0.0.1:7777` (biến `BIND`), bên ngoài không gọi thẳng được.
Dữ liệu người chơi nằm ở `/opt/tamquoc/data/game.db`.

**4. Trên VPS: chép web tĩnh**
```sh
sudo rm -rf /opt/tamquoc/web/* && sudo tar -xzf ~/tamquoc-web.tar.gz -C /opt/tamquoc/web/
```

**5. nginx:** dán nội dung `deploy/nginx-tamquoc.conf` vào trong khối `server { listen 443 ... }` của dichuaonline.site.
VPS dùng FlashPanel, nên dán vào phần **Custom Nginx config** của site, nếu không FlashPanel có thể ghi đè. Sau đó:
```sh
sudo nginx -t && sudo systemctl reload nginx
```

**6. Kiểm tra**
```sh
curl -sI https://dichuaonline.site/anh-hung-tam-quoc/ | head -3          # 200, content-type text/html
curl -sI https://dichuaonline.site/anh-hung-tam-quoc/index.wasm | grep -i content-type   # application/wasm
sudo journalctl -u tamquoc -n 20 --no-pager                     # thấy "lắng nghe ws://127.0.0.1:7777" và 5 map
```
Mở https://dichuaonline.site/anh-hung-tam-quoc/. Ô "Máy chủ" tự điền `wss://dichuaonline.site/anh-hung-tam-quoc/ws`.

## Cập nhật các lần sau

- **Chỉ client đổi:** làm lại bước 1, 2 (chỉ file tar) và 4. Không cần khởi động lại server.
- **Server đổi:** rsync `server/`, rồi chạy `sudo bash deploy/install-server.sh`.
  Service dừng bằng SIGINT nên server kịp lưu dữ liệu trước khi tắt.

## Lưu ý

- **Phải là nginx ≥ 1.21** để `.wasm` có kiểu `application/wasm`. Kiểm tra bằng `nginx -v`. Bản cũ hơn thì thêm dòng
  `application/wasm wasm;` vào `/etc/nginx/mime.types`.
  **Không** thêm khối `types {}` trong location, vì nó xoá cả bảng MIME và trang sẽ bị tải xuống thay vì mở game.
- **Cloudflare:** file `index.wasm` khoảng 40MB (nén gzip còn khoảng 12MB), vẫn nằm trong giới hạn cache.
  Header `no-cache` giúp người chơi luôn nhận bản mới sau mỗi lần deploy.
- **Sao lưu:** toàn bộ dữ liệu nằm trong `/opt/tamquoc/data/game.db` (SQLite, WAL). Sao lưu khi đang chạy:
  `sqlite3 /opt/tamquoc/data/game.db ".backup '/var/backups/tamquoc/game-$(date +%F).db'"` (cần `apt install sqlite3`),
  đừng `cp` thẳng file lúc server đang chạy. Bản cũ dùng JSON (`players/`, `guilds.json`, `market.json`) sẽ tự được nhập vào
  `game.db` ở lần chạy đầu, rồi đổi tên thành `*.migrated` — kiểm tra xong có thể tự xoá. Chi tiết: `server/README.md`.
- **Đã kiểm tra trên máy local** bằng nginx 1.27 thật (Docker):
  - `nginx -t` hợp lệ;
  - `/anh-hung-tam-quoc/` trả `text/html`, `.wasm` trả `application/wasm`;
  - `/anh-hung-tam-quoc/ws` nâng cấp WebSocket thành công (101);
  - mở trên Chrome đăng nhập được và vào được game.
