# Trang Bị V2 (gear_v2)

> Trạng thái: **Đã duyệt 2026-11-13** (quần là ô riêng; đổi giới tính tốn Dịch Dung Đan; 8 kiểu tóc/giới, màu tóc đổi bằng shader) · Tạo 2026-11-13 theo quy trình `/design-system` (CCGS)
> Thay thế dần `docs/KE_HOACH_TRANG_BI.md` (v1). V1 vẫn chạy cho tới khi bật cờ `gear_v2`.

## Summary
Người chơi chọn **giới tính** và **kiểu tóc** khi tạo nhân vật. Mỗi món đồ là **một món riêng**, mặc vào **một ô riêng**, và **mọi món đeo trên người đều hiện hình riêng** trên nhân vật ngoài map. Đồ của 3 hệ có hình mới **cứ 10 cấp một bộ**, từ cấp 1 tới cấp 300.

## Overview
V1 vẽ giáp "nướng" thẳng vào thân theo phẩm (6 phẩm, 3 bậc chung hình). Vì vậy mặc lẫn món của các phẩm khác nhau thì thân không đổi. V2 tách hẳn ra:
- một **thân gốc** cho mỗi giới, gồm đầu trọc và đồ lót mộc;
- tóc là lớp riêng;
- **mỗi ô đồ là một lớp ảnh**, xếp chồng theo thứ tự z cố định.

Mặc món nào thì chỉ lớp của món đó đổi.

## Player Fantasy
"Từ áo vải tân binh tới giáp Thiên Tướng, tôi thấy từng món mình nhặt được hiện ngay lên người. Chiếc mũ cấp 50, áo cấp 80 và áo choàng boss đều do tôi tự phối."

## Detailed Design

### Core Rules
1. **Giới tính** (`nam` | `nu`) được chọn ở màn tạo nhân vật và lưu vào `player.gender` (trường này đã có). Đổi giới tính sau đó cần vật phẩm "Dịch Dung Đan". Giới tính chỉ đổi hình, không đổi chỉ số.
2. **Ô trang bị V2**:

| Ô | Mã | Lớp hình | Hình riêng theo giới | Theo hệ |
|---|---|---|---|---|
| Mũ | `helmet` | có | không (riêng nữ có tóc gáy lộ ra) | có |
| Áo giáp | `armor` | có | **có** | có |
| Quần | `pants` (mới) | có | **có** | có |
| Giày | `boots` | có | không | có |
| Bao tay | `gloves` | có | không | có |
| Đai lưng | `belt` | có | không | có |
| Áo choàng | `cape` | có (sau lưng) | không | không |
| Dây chuyền | `neck` | có (trước ngực) | không | không |
| Ngọc bội | `jade` | có (bên hông) | không | không |
| Nhẫn | `ring` | không, quá nhỏ ở cỡ sprite nên chỉ có icon | — | có |
| Vũ khí | `weapon` | có (tay) | không | 2 loại mỗi hệ |
| Thú cưỡi | `mount` | giữ như v1 | — | — |

3. **Bậc đồ**: 30 bậc, ở các cấp `1, 10, 20, …, 290`. **Mỗi bậc có hình riêng**, tức 30 bộ hình cho mỗi hệ.
4. **Độ hiếm** không gắn với cấp nữa. Mỗi món rơi ra mang một độ hiếm (Thường / Hiếm / Sử thi / Huyền thoại). Độ hiếm đổi chỉ số và viền phát sáng, còn hình dáng giữ theo bậc.
5. **Kiểu tóc** (`player.hair`, mới): mỗi giới có **8 kiểu**, dùng chung cho cả 3 hệ.
   - Nam: búi tó, búi cao buộc khăn, tóc xoã ngang vai, búi + râu quai nón, đuôi ngựa, búi lệch, tóc ngắn rối, búi + tóc mái.
   - Nữ: búi cao cài trâm, song búi, tóc dài xoã, đuôi ngựa dài, búi thấp sau gáy, tết đôi, búi + mái bằng, tóc dài buộc nửa.
   - Mỗi kiểu có **2 bản × 3 hướng**: bản `full` dùng khi không đội mũ, bản `nape` (chỉ phần tóc gáy hoặc đuôi tóc lộ dưới vành) dùng khi đội mũ, đúng chuẩn ghép lớp.
   - **Màu tóc**: 6 màu (đen, nâu sẫm, nâu đỏ, xám bạc, trắng, xanh đen). Đổi màu bằng shader palette-swap lúc chạy, không vẽ thêm ảnh.
   - Đổi kiểu tóc hoặc màu tóc sau khi tạo nhân vật: tại NPC "Thợ cắt tóc" ở thành, tốn bạc.
6. Ô trống vẫn hiện lớp thân gốc. Thân không bao giờ "trần trụi" vì thân gốc đã có áo lót và quần vải mộc.

### States and Transitions
`unequipped → equipped(slot)`. Mặc món mới vào ô đã có đồ thì món cũ tự về túi. Chỉ mặc được khi: `player.level ≥ item.req_level`, `item.cls ∈ {player.cls, any}`, và `item.gender ∈ {player.gender, any}`.

### Interactions with Other Systems
- **Hình nhân vật** (`gear_draw.gd`, `entity_view.gd`, `char_preview.gd`): chuyển từ vẽ theo "phẩm" sang ghép từng lớp theo ô.
- **Giao thức** `ent.gear`: chuyển từ `{pham, weapon, cape}` sang `{g, b:{slot: tier}}`, nén thành chuỗi `slot:tier`. Cập nhật PROTOCOL.md.
- **Chế tạo** (`craft.rs`, `forge_tab.gd`): công thức chế đồ sinh theo bậc v2.
- **Rơi đồ / quest Sử Ký**: phần thưởng đồ map sang id v2.
- **Chuẩn ghép lớp** (memory `hero-layering-standard`): thân đầu trọc → tóc → mũ. Đội mũ thì ẩn tóc, tóc gáy dưới vành vẫn hiện. Cấm vá hình bằng xử lý ảnh.

## Formulas
- `tier(lv) = floor(lv / 10)`, kết quả 0..29.
- `stat(slot, cls, lv, rarity) = base_slot(cls) × (1 + 0.04·lv) × rar_mul`, với `rar_mul ∈ {1.0, 1.12, 1.25, 1.45}`. Hệ số cụ thể chốt qua `/balance-check`.
- Id món: `g2_<slot>_<cls|x>_<gender|x>_<tier>`. Ví dụ: `g2_armor_chien_nu_08`, `g2_cape_x_x_15`.

## Edge Cases
- Thiếu hình của một bậc (đang sinh dở): lùi về bậc gần nhất bên dưới đã có hình. Có log cảnh báo nhưng không crash.
- Đổi giới tính khi đang mặc áo hoặc quần riêng theo giới: món đó tự về túi.
- Đổi hệ: mọi món riêng theo hệ tự về túi.
- Áo choàng và tóc dài nữ chồng nhau ở hướng `up`: áo choàng nằm trên tóc. Thứ tự z được định nghĩa riêng cho từng hướng.
- Nhân vật cũ (v1) khi bật cờ: map đồ v1 sang v2 theo `pham → tier giữa phẩm`.

## Dependencies
Thân gốc v2 (đầu trọc, 2 giới × 3 hướng); **bộ tóc v2: 16 kiểu × 2 bản × 3 hướng = 96 lớp**, thay cho 6 tóc v1 (`client/assets/sprites/hair_<hệ>_<giới>_<hướng>.png`); rig polygon `art/rig/specs/`; công cụ sinh ảnh **ChatGPT Image 2** qua `tools/gpt-image.mjs` (`openai/gpt-image-2`). Luôn gộp thành lưới (ví dụ 3 hướng hoặc nhiều món trong 1 ảnh), sau đó cắt bằng `art/tools/split_grid.py` để tiết kiệm. Chất lượng: thử `medium` ở vertical slice, vì `low` từng cho mũ xấu.

## Tuning Knobs
`GEAR_V2_TIERS` (mặc định 30) · `rar_mul[]` · hệ số chỉ số từng ô · tỉ lệ rơi theo độ hiếm · cờ `gear_v2` (bật/tắt toàn server).

## Visual/Audio Requirements
**Thứ tự lớp (z, từ dưới lên)**, ví dụ hướng `down`:
`cape(sau) → thân gốc → quần → giày → áo giáp → đai → ngọc bội → dây chuyền → bao tay → tóc → mũ → vũ khí`.
Hướng `up` đảo lại: cape lên trên thân, vũ khí xuống dưới.

**Cách sinh hình** (giữ khớp xương v1):
1. Mỗi bậc × hệ × giới × hướng: sinh **một ảnh toàn thân mặc đủ bộ**, giữ đúng tư thế và khung của thân gốc.
2. Cắt từng ô thành lớp riêng bằng mask polygon theo ô. Mask tính trên thân gốc nên các lớp của bậc khác nhau vẫn khớp khi phối lẫn.
3. Icon túi đồ: sinh riêng mỗi món một icon, 128px.

**Ngôn ngữ hình theo dải cấp** (tông dần lên, không fantasy quá đà):

| Cấp | Chủ đề | Bảng màu |
|---|---|---|
| 1–49 | vải thô → giáp da | nâu, be, đồng |
| 50–99 | giáp vảy sắt → thép lá | xám thép, đỏ sẫm |
| 100–149 | tinh cương viền đồng | thép sáng, đồng |
| 150–199 | long văn | đen, vàng kim |
| 200–249 | thiên tướng | trắng ngà, đỏ son |
| 250–299 | thần binh | vàng, ngọc, hào quang nhẹ |

Mỗi hệ có nét riêng: Mãnh Tướng mặc giáp nặng; Quân Sư mặc áo bào, đội mão; Thần Xạ mặc giáp nhẹ, đeo bao tên.

**Khối lượng ảnh** (ảnh toàn thân): 30 bậc × 3 hệ × 2 giới × 3 hướng = **540 ảnh**. Thêm **96 lớp tóc**, khoảng **1.000 icon** và **180 vũ khí** (30 × 3 hệ × 2 loại). Chia đợt ở phần Open Questions.

## Game Feel
Mặc đồ thì lớp mới hiện lên kèm chớp sáng 0,2s. Viền phát sáng theo độ hiếm. Áo choàng đung đưa theo bước đi như v1.

## UI Requirements
- Màn tạo nhân vật: chọn hệ → Nam/Nữ → kiểu tóc (8 ô, bấm trái/phải) → màu tóc (6 chấm màu). Hình xem trước xoay được 3 hướng.
- Túi đồ: 11 ô quanh hình nhân vật xem trước. Rê chuột lên một món thì xem trước nhân vật mặc thử món đó.

## Cross-References
`docs/KE_HOACH_TRANG_BI.md` (v1), `docs/STYLE_GUIDE.md`, `docs/PROMPT_MESHY.md`, `docs/PROTOCOL.md`, `server/src/gear.rs`, `client/scripts/gear_draw.gd`.

## Acceptance Criteria
- [ ] Chọn được 8 kiểu tóc × 6 màu. Đội mũ thì chỉ hiện bản `nape`, tháo mũ thì hiện lại bản `full`, đúng trên cả 3 hướng.
- [ ] Tạo nhân vật chọn được giới tính, giá trị lưu vào DB và hiện đúng ngoài map.
- [ ] Mặc hoặc tháo từng ô thì chỉ lớp của ô đó đổi, quan sát trên cả 3 hướng.
- [ ] Phối mũ, áo, áo choàng của 3 bậc khác nhau không lệch khớp quá 1px.
- [ ] Người chơi khác thấy đúng bộ đồ qua `ent.gear`.
- [ ] Thiếu hình thì lùi bậc, không crash.
- [ ] Tắt cờ `gear_v2` thì game chạy lại như v1.

## Open Questions
1. **Đợt sinh hình**: đề xuất làm **vertical slice** trước, gồm 1 hệ (`chien`) × 2 giới × 3 bậc (1, 50, 100). Duyệt đẹp xong mới chạy 30 bậc cho cả 3 hệ.
2. Có thêm ô `pants` riêng, hay gộp quần vào áo giáp để giảm số lớp?
3. Đổi giới tính bằng vật phẩm hay miễn phí?
4. 8 kiểu tóc mỗi giới là đủ chưa? Màu tóc đổi bằng shader có ổn không, hay muốn mỗi màu một bộ ảnh vẽ riêng?
