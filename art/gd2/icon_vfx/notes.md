# GĐ2 đợt A — nhánh icon_vfx (2026-11-06)

11 icon vật phẩm (64×64, không khung độ hiếm) + 15 VFX quái/boss `fx_mon_*` (vẽ bằng script). Đã chép bản 1x vào
`client/assets/sprites/`. Mục cho sprites.json: `sprites_entries.json` (26 mục).

## Icon

| file | nguồn | ghi chú |
|---|---|---|
| `icon_mat_ran` | `source/raw/quest_a_v1.png` (300,20,520,250) | mật rắn xanh ô-liu, dây buộc |
| `icon_huyet_hac_ho` | quest_a (550,30,800,255) | hũ sành máu đen tràn miệng, khăn vằn hổ buộc cổ |
| `icon_the_ho_tich` | quest_a (340,270,480,510) | thẻ tre treo dây; chữ AI viết sai (家誦, 隸贯 giản thể) → xoá, tô lại màu gỗ, viết **籍** bằng font OFL `art/ui/fonts/mashanzheng/MaShanZheng-Regular.ttf` (nét bút lông; quy tắc AD: không dùng font hệ thống) |
| `icon_thuoc_giai_doc` | quest_a (30,590,250,830) | bình gốm xanh nút bần, lá thuốc |
| `icon_ruong_p1` … `p6` | `source/raw/chest_b_v1.png` | P1 gỗ thô buộc dây · P2 da + góc đồng · P3 gỗ đen đai sắt · P4 thép viền vàng đồng · P5 sơn đen, viền vàng, rồng vàng, ngọc xanh ở khoá · P6 ngà, viền vàng, sơn đỏ son, phượng vàng, tua đỏ. Không vẽ viền sáng Sử thi/Huyền thoại (game tự vẽ) |
| `icon_manh_than_binh` | script (`shard()`) | mảnh lưỡi kiếm gãy, xám bạc trung tính (#DCE3EA sáng / #ACAEB1 tối / #FFF lấp lánh, viền #2A1A12) → game đổi màu bằng modulate; thử 5 màu độ hiếm: `preview/manh_than_binh_modulate.png` |

Không dùng (thừa trên tờ): quest_a: mật rắn thứ 2, nấm linh chi, thẻ thứ 2, dao xanh có quầng (đúng ra là "mảnh thần binh"
nhưng màu xanh + quầng không trung tính → thay bằng script); chest_b: 2 rương thừa (gỗ đai sắt chéo, gỗ nâu thường).

Cách làm: `tools/make_icons_gd2.py` dùng lại pipeline `art/icons/make_icons.py` (xoá magenta → đặt vừa 112 trong ô 128 @2x
→ viền ngoài 2 px → sắc mép → ép màu §6 → thu 64). Kiểm tra + ảnh duyệt: `tools/check_preview_icons.py`.

Kiểm tra (`preview/icons_checks.json`): 11/11 64×64 · 0 px ngoài §6 · 0 px magenta · 1 mảnh, 0 đốm rời · alpha mép ô = 0
(chừa ≥ 3 px). Ảnh duyệt trên ô túi đồ giả lập `item_slot.gd` (nền gỗ, viền độ hiếm, icon thụt 6 px):
`preview/icons_100.png`, `icons_200.png`, `icons_50.png`.

## VFX `fx_mon_*`

Vẽ procedural, 0 credit. `tools/effects_mon.py` (import `art/vfx/tools/vfx_lib.py` + hàm `effects.py`, không sửa file chung),
`tools/build_fx_mon.py` (bản sao `build_vfx.py`, đổi đích). Quy ước như `art/vfx/notes.md`: 1 hàng, **12 fps**, game vẽ
tâm ô tại điểm neo, cộng sáng (ADD); đạn = ảnh hướng sang PHẢI, game xoay theo hướng bay.

| file | ô | frame | neo | lặp | nguyên tố | dùng cho |
|---|---|---|---|---|---|---|
| `fx_mon_mui_ten` | 64×16 | 1 | đạn | ✔ | Đất | tên cung thủ Khăn Vàng (gỗ thô, không quầng — khác `fx_arrow` xanh của Thần Xạ) |
| `fx_mon_no` | 64×16 | 1 | đạn | ✔ | Chém/vật lý | tên nỏ Nỏ Thủ Hổ Lao (ngắn, mũi thoi to, vệt gió 2 sợi) |
| `fx_mon_bua_bay` | 64 | 4 | đạn | ✔ | Buff vàng | bùa vàng bay lật vòng (Phù Thủy / Tín Đồ / Đạo Sĩ / Trương Bảo) |
| `fx_mon_bua_no` | 192 | 8 | chân đích | – | Buff vàng | bùa rơi xuống nổ vòng (phép vùng Phù Thủy Khăn Vàng); frame 2 = lúc nổ |
| `fx_mon_set` | 128×256 | 8 | chân đích = tâm ô (y=128), sét từ mép trên | – | Sét | sét Trương Giác: 0–1 tích điện, **frame 2 = sét đánh**, 3–7 vòng chấn tắt dần |
| `fx_mon_trieu_hoi` | 192 | 10 | tâm ô = chân điểm triệu hồi (vòng ở y≈132) | – | Buff vàng | Đạo Sĩ / Trương Giác gọi quỷ binh; frame 6 = cột sáng đỉnh (lúc quái hiện) |
| `fx_mon_gio_cat` | 256 | 8 | chân đích | ✔ | Đất | lốc gió cát Trương Bảo (lặp, game giữ tuỳ thời lượng chiêu) |
| `fx_mon_doc_binh` | 64 | 4 | đạn | ✔ | Độc* | bình độc ném (Hoạn Quan Áo Tím) |
| `fx_mon_doc` | 192 | 12 | chân đích | – | Độc* | đám khí độc vùng: 0–2 toé, 3–9 khói + bong bóng, 10–11 tan |
| `fx_mon_doc_hit` | 96 | 4 | thân mục tiêu | – | Độc* | trúng độc (Rắn Đầm Lầy cắn, ran_dam_lay) |
| `fx_mon_lua_nem` | 64 | 4 | đạn | ✔ | Lửa | hũ dầu cháy ném |
| `fx_mon_lua_no` | 192 | 8 | chân đích | – | Lửa | hũ lửa vỡ, cháy vùng (frame 0 = chạm đất) |
| `fx_mon_khoi` | 128 | 8 | tâm ô = chân | – | Chém/vật lý | phụt khói ẩn thân / hiện ra (Thích Khách) |
| `fx_mon_phi_tieu` | 64×16 | 1 | đạn | ✔ | Chém/vật lý | phi đao thích khách (lưỡi lá liễu, chuôi vòng + tua) |
| `fx_mon_dap_dat` | 192 | 8 | chân = tâm ô (điểm đập) | – | Đất | Trương Lương đập đất: **frame 0 = chạm đất** (phát ở frame 4–5 hàng skill); nứt đất + vòng bụi + đá vụn |

\* **Độc**: §6 không có nguyên tố độc → ramp ghép từ màu §6 có sẵn: viền tím tối `#5A2E8F` (Trận pháp; hợp áo tím hoạn quan)
+ chính `#7EE07E` / lõi `#F0FFE0` (Hồi máu). **AD xem**: chấp nhận hay thêm hàng "Độc" vào §6.

Kiểm tra (`preview/fx_checks.json`): 15/15 đúng kích thước = frame × ô · 0 px ngoài bảng §6 · alpha viền ô ≤ 7/255
(trừ `fx_mon_set` 18/255 ở mép trên — sét từ trời, giống `fx_loi_kich`) · lặp liền (chênh frame cuối→đầu ≈ chênh 2 frame
liền: bua_bay 4,0/6,6 · doc_binh 5,0/5,5 · lua_nem 2,7/3,3 · gio_cat 4,8/4,9).
Ảnh duyệt: `preview/fx_contact_sheet.png` (trên cỏ, cộng sáng), `preview/strip_<fx>.png` (dải frame 2x: trên cỏ + nền tối),
`preview/<fx>.gif` (cạnh hero chien_nam, cộng sáng như client).

Dựng lại:
```bash
cd server-hero-tam-quoc
uv run --python 3.12 --with pillow --with numpy --with scipy python art/gd2/icon_vfx/tools/build_fx_mon.py
uv run --python 3.12 --with pillow --with numpy --with scipy python art/gd2/icon_vfx/tools/make_icons_gd2.py
uv run --python 3.12 --with pillow --with numpy --with scipy python art/gd2/icon_vfx/tools/check_preview_icons.py
```

## sprites_entries.json

- icon: `{"cell":[64,64],"pivot":[32,32]}` (sprites.json chưa có mục cho icon vật phẩm thường → tối thiểu theo BRIEF; thực tế
  client đọc icon không cần mục).
- fx: `{"cell":[w,h],"pivot":[w/2,h/2],"frames":n,"fps":12}`. **Bắt buộc** cho `fx_mon_mui_ten`, `fx_mon_no`, `fx_mon_phi_tieu` (64×16) và
  `fx_mon_set` (128×256): `sprite_sheet.gd` `fx_info` mặc định ô vuông = chiều cao ảnh, chỉ `FX_CELL_W` biết fx_arrow /
  fx_loi_kich → nếu thiếu mục, 4 fx này bị cắt sai (`fx_info` đọc `cell`/`frames`/`fps` từ meta, nên chỉ cần gộp mục).
- Client chưa có mã dùng `fx_mon_*` (fx.gd chỉ map kỹ năng hero + `mon_atk`/`boss_slam`) — luồng code cần nối.

## Credit (theo sổ `art/gear/credit_ledger.md`, K2:gd2-icon_vfx)

| lần | file | model | credit | trạng thái |
|---|---|---|---|---|
| 1 | quest_a_v1 | nano | 3 | lỗi (Meshy 400: aspect 3:2 chỉ hỗ trợ GPT Image — sổ vẫn tính) |
| 2 | quest_a_v1 (4:3) | nano | 3 | ok |
| 3 | chest_b_v1 (4:3) | nano | 3 | ok |

**Tổng 9 / 25.** Prompt: `source/prompts/*.txt`; task id trong `source/raw/*.json`.

## Tồn / AD cần xem

- Màu "độc" ghép (xem trên).
- `icon_mat_ran` nhìn khá giống quả bơ/lá — đọc được nhờ tên; nếu cần rõ hơn: thêm vằn rắn (script) hoặc 1 nano.
- `icon_the_ho_tich`: chữ 籍 dùng font OFL MaShanZheng (bút lông). Không fx_mon_* nào vẽ chữ. Font Arial trong `build_fx_mon.py` chỉ dùng cho nhãn trên ảnh duyệt contact sheet, không vào sprite.
- Nhánh quai_v1v2 / quai_v3 / boss / ran_S chưa ghi yêu cầu fx trong notes (đã đọc lại lúc kết thúc); nếu cần thêm fx
  dạng khác, thêm hàm vào `effects_mon.py` (≈ vài phút / fx).
