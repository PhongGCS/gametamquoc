# GĐ2 đợt C — nhánh icon_vfx_c — VÙNG 6 (2026-11-06)

Vẽ bằng script, **0 credit** (`tools/v6.py`; `fx_v4.py`/`icons_v4.py` chép từ `icon_vfx_b/tools`). Đã chép 1x vào `client/assets/sprites/` (3 tên mới, không trùng).

| file (tên cuối) | ô × frame | neo | dùng cho |
|---|---|---|---|
| `fx_mon_thuy_long_cot` | 192 × 12 (không lặp, 12 fps) | tâm ô = chân điểm đích | phép nước vùng giao long: 0–2 xoáy nước 3 tay (báo trước), 3 bùng, 4–7 cột nước cao ~88 px + mũ bọt + vương miện bọt ở chân, 8–9 cột sụp/giọt rơi, 10–11 vòng sóng loang + bọt tan |
| `fx_mon_hoa_thuyen_no` | 192 × 12 (không lặp, 12 fps) | tâm ô = thân hỏa thuyền | tự nổ: 0 lóe, 1–3 cầu lửa phồng + vòng chấn trên nước, 4–8 cầu lửa bốc lên thành nấm, 12 cục dầu cháy bắn vòng cung rồi rơi xuống cháy tiếp trên nước tới frame 11, than bay |
| `icon_mui_ten_tao` | 64 | — | bó 6 mũi tên xòe: cán gỗ, đầu thép, lông đen, 2 vòng thừng buộc, thẻ giấy chữ 曹 (MaShanZheng OFL) |

**Không dùng `fx_mon_lua_no`**: đó là hũ lửa vỡ nhỏ 8 frame, không viền tối; hỏa thuyền cần nổ to + dầu bắn → vẽ mới.

Màu (0 px ngoài §6, tím #5A2E8F = 0 px cả 3 file):
- Nước: ramp "nuoc" = lõi trắng bọt `#FFFFFF` · sóng `#8FD0E6` · Nước `#4FA3C7`; **viền tối 1 px Xanh đậm `#1F4E5F`** (alpha 215, quanh mảng alpha ≥ 175) — hợp nền nước hơn `#2A1A12`.
- Hỏa thuyền: ramp Lửa §6 (`#FFF1B0/#FF7A2A/#B8321A`), render gain 4.0 (cam đặc hơn, ít lõi trắng), viền tối `#2A1A12`.
- Icon: gỗ `#A0703A/#D4A537/#8A5A34`, thép `#9AA3AD/#5E6670/#DCE3EA`, lông `#2B2321/#6E6A62`, thừng `#B9A27E/#7A5230`, thẻ `#EAD9B5`, viền `#2A1A12`.

## Cho luồng code / AD
- **Cả 2 fx nên vẽ BLEND MIX** (fx có viền tối). Đặc biệt hỏa thuyền: ADD trên nền nước sáng thành bạc trắng (xem hàng ADD trong ảnh duyệt); MIX đọc rõ cam-đỏ.
- Cột nước dưới ADD vẫn đọc tốt (nước sáng cộng thành trắng bọt).
- sprites_entries.json: 3 mục (fx có cell/pivot/frames/fps).

Ảnh duyệt: `preview_icon_vfx_v6.png` (fx từng frame ADD + MIX trên nền nước, icon 1x/2x ô túi đồ), `fx_mon_thuy_long_cot.gif` (dưới chân hero, ADD), `fx_mon_hoa_thuyen_no.gif` (trên nước, MIX).

Dựng lại:
```bash
cd server-hero-tam-quoc
uv run -q --python 3.12 --with pillow --with numpy --with scipy python art/gd2/icon_vfx_c/tools/v6.py
```

# VÙNG 7 (2026-11-06) — 0 credit, `tools/v7.py`

| file | cỡ | pivot | ghi chú |
|---|---|---|---|
| `icon_da_tran_gam` | 64 | 32,32 | tấm da trăn gấm: đầu trái cuộn tròn buộc thừng, phần trải ra uốn S sang phải, thon về đuôi. Nền ô liu `#5F7838/#546B34/#708A40`, 7 yên ngựa vàng `#E0B23A` viền nâu sẫm `#5A4632` + mảng nâu sườn `#7A5230`, mép bụng ngà `#D8C3A0`. Không tím |
| `ui_title_anh_hung_tam_quoc` | 132×26 (1x), @2x 264×52 | 66,13 | khung danh hiệu dưới tên người chơi: dải lụa đỏ son `#B8322A` (ánh `#D9433A`, bóng `#8E3B32`), viền vàng kim `#D4A537/#E8C547/#A87B2E`, đuôi xẻ én 2 bên, chữ 三國英雄 (LXGW WenKai TC, OFL) `#FFF6C8` viền tối, viền ngoài `#2A1A12` → đọc được trên cỏ/tuyết/đêm |

Kiểm (`checks_v7.json`): 0 px ngoài §6, tím #5A2E8F = 0 và tím bất kỳ = 0 (đỏ son không bị đẩy), mép alpha 0, 1 mảnh.
Cho luồng code: đặt khung giữa theo pivot, ngay dưới tên (preview: tên y=70, khung trên cùng y=82). Có bản @2x nếu UI scale 2.

Dựng lại: `uv run -q --python 3.12 --with pillow --with numpy --with scipy python art/gd2/icon_vfx_c/tools/v7.py`
