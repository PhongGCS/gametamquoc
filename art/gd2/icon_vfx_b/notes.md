# GĐ2 đợt B — nhánh icon_vfx_b — VÙNG 4 (2026-11-06)

Tất cả vẽ bằng script, **0 credit** (sổ chưa có dòng nào `K2:gd2-icon_vfx_b`; còn 25/25). Đã chép 1x vào `client/assets/sprites/` (4 tên mới, không trùng).

| file | ô × frame | neo | dùng cho | tool |
|---|---|---|---|---|
| `fx_mon_lao_moc` | 96×24 × 4 (lặp, 12 fps) | đạn, ảnh hướng PHẢI, game xoay | lao móc thủy tặc sông Hoài: cán gỗ, mũi sắt 2 ngạnh móc ngược, dây thừng sóng chạy kéo sau | `tools/fx_v4.py` |
| `fx_mon_kim_phu_no` (tên cuối) | 192 × 12 (không lặp, 12 fps) | chân đích = tâm ô | phép nổ vùng phương sĩ Viên Thuật: 0–3 ấn tròn vàng vẽ trên đất, 4 lóe, 5–8 cột lửa vàng-đỏ + vòng chấn, 9–11 tàn bay lên | `tools/fx_v4.py` |
| `icon_rang_ca_sau` | 64 | — | 3 răng nanh ngà xâu dây da (răng to giữa) | `tools/icons_v4.py` |
| `icon_vo_ruou` | 64 | — | vò đất nung, nút vải đỏ buộc thừng, nhãn đỏ chữ 酒 (font OFL MaShanZheng) | `tools/icons_v4.py` |

Màu:
- Lao móc: gỗ `#8A5A34/#A0703A/#6B3A22`, thép `#9AA3AD/#5E6670/#DCE3EA`, thừng `#B9A27E/#7A5230`, viền ngoài `#2A1A12`.
- Kim phù nổ: ramp "kimdo" = lõi `#FFF6C8` (Buff) · chính `#FFD34D` (Buff) · viền `#B8321A` (Lửa). Khác `fx_mon_bua_no` (buff thuần, 8 frame, lá bùa): ở đây là ấn tròn + cột lửa có ngả đỏ.
- **Viền tối (AD)**: kim_phu_no có viền 1 px `#2A1A12` (alpha 215) quanh mảng sáng chính (alpha ≥ 175, bỏ đốm < 8 px). Lao móc: viền 2 px@2x như sprite thường.

Kiểm tra (`checks_v4.json`): đúng cỡ = frame × ô · 0 px ngoài §6 · alpha mép ô = 0 · icon 1 mảnh.
Ảnh duyệt: `preview_icon_vfx_v4.png` (fx từng frame: ADD như client + MIX; lao móc phóng ×4; icon 1x/2x trên ô túi đồ), `fx_mon_lao_moc.gif`, `fx_mon_kim_phu_no.gif` (cạnh hero).

## Cho luồng code / AD
- **`fx_mon_lao_moc` là vật thể đặc → client phải vẽ BLEND MIX** (fx.gd hiện ADD cho mọi fx: lao thành bóng ma vàng — xem hàng ADD trong ảnh duyệt). Đây là đạn đầu tiên có viền tối; nếu muốn giữ ADD thì phải vẽ lại kiểu năng lượng như `fx_mon_mui_ten`.
- `fx_mon_kim_phu_no`: viền tối chỉ thấy rõ khi MIX; dưới ADD màu tối gần như không cộng gì (vẫn đọc tốt). Đề xuất MIX cho fx quái có viền.
- sprites_entries.json: lao_moc bắt buộc mục `cell`/`frames` (ô không vuông).

Dựng lại:
```bash
cd server-hero-tam-quoc
for t in fx_v4 icons_v4 check_preview_v4; do uv run -q --python 3.12 --with pillow --with numpy --with scipy python art/gd2/icon_vfx_b/tools/$t.py; done
```

# VÙNG 5 (2026-11-06) — 0 credit, `tools/v5.py` (vẽ + kiểm + ảnh duyệt + thêm mục sprites_entries)

| file | ô × frame | neo | ghi chú |
|---|---|---|---|
| `fx_mon_hoi_mau` | 128 × 12, **LẶP** (12 frame = 1 chu kỳ, 12 fps) | tâm ô = chân mục tiêu | mưu sĩ Viên gia hồi máu đồng đội: vòng kép elip trên đất, 8 vạch xoay, quầng cột sáng mờ, dấu thập + lá bay lên. Ramp §6 "Hồi máu" #F0FFE0/#7EE07E/#2E8B57 + viền tối 1 px #2A1A12. Lặp liền: Δalpha cuối→đầu 7,9 ≈ Δ 2 frame liền 8,3. Phát 1 lượt cũng được (frame 0 không có pha "mở" riêng) |
| `icon_binh_thu_vien_gia` | 64 | — | sách thẻ tre mở nửa, đầu trái cuộn tròn, dây buộc, chữ mực, nhãn đỏ chữ 袁 (MaShanZheng OFL) |
| `icon_long_gau_tuyet` | 64 | — | bó 7 túm lông trắng ngà, ngọn tù cong, thớ lông + viền tối, đai da buộc + đuôi dây (vẽ 2 lần; AD xem: có thể hơi giống chùm lông vũ) |

Kiểm (`checks_v5.json`): đúng cỡ · 0 px ngoài §6 · mép fx ≤ 8/255, icon 0 · icon 1 mảnh. Ảnh duyệt: `preview_icon_vfx_v5.png` (ADD + MIX, icon 1x/2x), `fx_mon_hoi_mau.gif` (dưới chân hero, ADD).
