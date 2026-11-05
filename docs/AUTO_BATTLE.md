# Auto Battle + phím tắt kỹ năng 1–4 — audit & thiết kế

## 1. Audit (trước khi code, nhánh `main` @ 5551f09)

| Phần | Hiện trạng | Thiếu |
|---|---|---|
| Dữ liệu kỹ năng (`server/src/data.rs` `SkillDef`, `skills_init`) | Mỗi hệ: 1 đòn thường `*_basic` + đúng 4 kỹ năng `*_1..*_4`. Trường: id, name, cls, unlock (cấp mở), mp, cd (ms), range, kind (`melee/single/dash/aoe_self/aoe_target/buff/heal`), radius, mult, desc, color, dur/buff/heal/slow. Gửi trong `welcome.defs.skills`. | Không có icon/type/damage_type/cast_time/target_type/animation/effect_id → **suy ra** từ trường sẵn có (không đổi ID, không đổi struct). |
| Ra chiêu server (`combat.rs` `World::cast`) | Đã kiểm: còn sống, đúng hệ, đã học (slv>0), hồi chiêu, nội lực, mục tiêu (tự chọn quái gần nhất trong `range+40`). Trừ MP + đặt cd **sau** khi kiểm. Lỗi → `toast` chữ. | Không kiểm **cấp mở** (chỉ dựa vào `skill_up`), target cho sẵn nhưng ngoài tầm thì lặng lẽ đổi sang quái gần nhất, không có **mã lý do** cho client, không **giới hạn tần suất**, không trả kết quả ra chiêu. |
| Hồi chiêu | `Player.cds` (ms tuyệt đối theo đồng hồ server), gửi `me.cds` = ms còn lại (full + partial, 5Hz). Client `G.cd_end` dựng lại mỗi lần nhận `me`, `world._after_cast` đoán trước. | Mất khi thoát/vào lại (relog để reset hồi chiêu). Client đoán cd cả khi server từ chối. |
| HUD (`hud.gd`) | Nút "Đánh" + 4 `TouchButton` trên cung tròn góc phải-dưới, có quạt hồi chiêu + số giây, khoá + "Cấp N", mờ khi thiếu MP, icon `skill_<id>`. | Không có số phím tắt, viền "sẵn sàng", tooltip, nút AUTO, cấu hình ô. |
| Input (`world.gd`) | WASD/mũi tên + joystick → `input`; chạm quái = chọn mục tiêu; `goal` tự đi tới (npc/node/cast/point), điều khiển tay huỷ `goal`. `cast()` tự chọn quái gần nhất, ngoài tầm thì `goal=cast` đi tới rồi đánh. | Không có phím 1–4, không auto. |
| Hiệu ứng | `fx` `skill`/`dmg`/`miss`/`lvup` → `fx.gd` (VFX + số sát thương), `snd.gd` (âm thanh), hoạt ảnh `atk/cast` từ snap. | Dùng lại nguyên, không cần thêm. |
| Lưu trữ | SQLite `players.data` = JSON `PlayerSave` (`#[serde(default)]`). | Thêm trường JSON mới = **không cần migration** (bản ghi cũ đọc ra giá trị mặc định). |

## 2. Thiết kế

### Chia việc server / client
- **Server (authoritative)** — `server/src/skillbar.rs` (module mới) + chỉnh nhỏ `combat.rs::cast`:
  - Thứ tự kiểm khi nhận `cast`: giới hạn tần suất (8 lệnh / 1 s / người, `rate`) → kỹ năng tồn tại & đúng hệ (`unknown`) → còn sống (`dead`) →
    cấp mở + đã học (`locked`) → hồi chiêu (`cooldown`, kèm ms còn lại) → nội lực (`mp`) → mục tiêu (`no_target`) / tầm (`range`).
    Chỉ khi qua hết mới trừ MP + đặt cd. Phần kiểm "thuần" (`precheck`) là hàm thuần có unit test.
  - Target client gửi kèm mà **còn sống, cùng bản sao nhưng ngoài tầm** → từ chối `range` (trước đây lặng lẽ đổi mục tiêu).
  - Trả `cast_res` (chỉ khi client gửi `req`, để client cũ vẫn nhận `toast` như trước).
  - Hồi chiêu được lưu vào `PlayerSave.cd_ready` (unix ms) khi thoát, khôi phục khi vào lại → `me.cds` lúc vào game là trạng thái thật.
  - Cấu hình thanh kỹ năng `PlayerSave.skill_bar = {order, auto, mode}` + lệnh `skill_bar_set` (chuẩn hoá: chỉ 4 kỹ năng của hệ, đủ hoán vị).
  - `defs.skills.*` thêm trường suy ra: `icon, type, damage_type, cast_time, target_type, animation, effect_id`.
- **Client** — file mới `client/scripts/auto_battle.gd`, `client/scripts/skill_bar.gd`; chỉnh nhỏ `hud.gd`, `touch_button.gd`, `world.gd` (`_send_cast` + `auto_move_toward`), `ui/skill_panel.gd` (sắp xếp ô + AUTO từng ô + chế độ chọn mục tiêu).
  - Client kiểm trước (khoá / hồi chiêu / MP) để phản hồi tức thì; server vẫn quyết. Từ chối → toast lý do; xoá cd đoán trước nếu lý do ≠ `cooldown`; `cast_res.ok` → cd từ server.

### Auto Battle (client, `auto_battle.gd`)
- Một vòng duy nhất (node con của HUD), quyết định **5 Hz** (không theo khung hình).
- Chọn mục tiêu (chỉ entity `k:"m"`, còn sống, đang hiển thị — NPC không phải entity, người chơi `k:"p"` bị loại; đổi map xoá entity):
  `nearest` (mặc định), `lowest_hp` (máu % thấp nhất trong 600 px), `keep` (giữ mục tiêu người chơi đã chọn nếu hợp lệ, không thì gần nhất), `in_range` (chỉ quái đã trong tầm đánh, không tự đi).
  Bán kính tìm 700 px. Mục tiêu chết / biến mất → chọn lại ngay ở nhịp kế.
- **Không tới được**: đuổi mà khoảng cách không giảm ≥ 30 px trong 3 s, hoặc đuổi quá 8 s → cho vào danh sách bỏ qua 10 s, chọn mục tiêu khác. Server từ chối `range`/`no_target` 3 lần liền → cũng bỏ qua.
- Hành động mỗi nhịp: duyệt kỹ năng theo **thứ tự ô** với AUTO ô = bật, đã mở, hết hồi, đủ MP, đúng tầm
  (`heal` chỉ khi máu < 60%, `buff` chỉ khi chưa có buff đó, `aoe_self` khi quái trong `radius`); không có thì đánh thường nếu trong tầm; ngoài tầm → đi tới.
- **Di chuyển** đi qua đúng 1 hàm `world.auto_move_toward(pos, stop_range)` (hiện = đi thẳng bằng `goal` kiểu `auto`).
  `# TODO(pathfinding)`: sau khi merge nhánh `hero-pathfinding`, đổi thân hàm này sang API tìm đường.
- **Điều khiển tay**: joystick/WASD/chạm đất khi AUTO bật → **tạm dừng** auto (không tắt), tự chạy lại 1,5 s sau khi thả tay. Bấm 1–4 / nút kỹ năng / "Đánh" không tạm dừng.
- **Tắt AUTO** giữa trận → dừng ngay: huỷ `goal` auto, gửi `input` 0, không gửi thêm lệnh nào.
- Chết → auto đứng yên (không tự hồi sinh). Đổi map → giữ trạng thái AUTO, chọn mục tiêu mới ở map mới.
- Chế độ + AUTO từng ô lưu trên server (`skill_bar`); trạng thái bật/tắt AUTO tổng **không lưu** (vào game luôn tắt — an toàn).

### Phím tắt & thanh kỹ năng
- Phím `R` bật/tắt AUTO. Phím `1`–`4` (bỏ qua key echo; mỗi ô tối đa 1 yêu cầu / 250 ms phía client). Chạm icon trên mobile. Ô ↔ kỹ năng theo `skill_bar.order`.
- Nút: icon, số phím ở góc, quạt hồi chiêu + số giây (từ server), mờ khi thiếu MP, viền sáng khi sẵn sàng, khoá + "Cấp N",
  chấm "A" khi ô bật auto, tooltip (tên, mô tả, MP, hồi, tầm) khi rê chuột; giữ ≥ 0,5 s trên cảm ứng hiện tooltip.
- Nút AUTO cạnh cụm kỹ năng (giữ nguyên bố cục cung tròn hiện có, không thiết kế lại HUD).

## 3. Giao thức (tương thích ngược — xem `PROTOCOL.md`)
- `cast` thêm `req?` (số tăng dần). Có `req` → server trả `{t:"cast_res", req, skill, ok, reason?, msg?, cd?, ms?}` thay cho toast.
- `skill_bar_set {order?, auto?, mode?}` → `me.skill_bar {order, auto, mode}` (full `me`).

## 4. Hạn chế / việc sau
- Auto đi thẳng (chưa tìm đường) → quái sau tường bị "không tới được" rồi bỏ qua 10 s.
- `cast_time` = 0 cho mọi kỹ năng (game chưa có niệm chiêu); trường có để dùng sau.
- Long-press tooltip trên cảm ứng vẫn ra chiêu ở lúc chạm (ưu tiên phản hồi tức thì trong trận).
- Không có kéo-thả đổi ô; sắp xếp bằng nút "Lên" trong bảng Kỹ năng.
