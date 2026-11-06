# GĐ2 đợt A — NPC vùng 2 + vùng 3 (nhánh npc), 2026-11-06

## Giao (bản 1x đã chép vào `client/assets/sprites/`, mục cần gộp: `sprites_entries.json`)
| File | Ai | Cầm | Ghi chú |
|---|---|---|---|
| `npc_lu_thuc_down.png` | Lư Thực (trung lang tướng) | thẻ tre quân lệnh | giáp vảy đồng trên áo ngọc bích, râu dê dài |
| `npc_dong_trac_down.png` | Đổng Trác | đao lớn | béo, giáp đen `#2B2A30`/`#4A5A78`, mặt hung, râu rậm |
| `npc_quan_y_down.png` | Quân y (Hoa Đà trẻ) | hồ lô thuốc | áo trắng ngà viền lam |
| `npc_tram_dich_down.png` | Dịch thừa (trạm dịch, dùng chung mọi vùng) | thư niêm sáp + thẻ trạm | áo xanh đậm viền ngọc, túi đeo chéo |
| `npc_tao_thao_down.png` | Tào Tháo (trẻ) | chén rượu đồng ("rượu còn ấm") | áo đỏ son + giáp ngực đen viền vàng, kiếm đeo hông |
| `npc_vien_thieu_down.png` | Viên Thiệu (minh chủ) | gậy như ý vàng | giáp vàng, mũ miện cao, áo choàng đỏ |
| `npc_cong_ton_toan_down.png` | Công Tôn Toản (Bạch Mã) | thương dựng | giáp bạc trắng, mũ chùm lông trắng |
| `npc_ton_kien_down.png` | Tôn Kiên | đao cong | khăn đỏ đuôi dài (nhận diện), giáp vảy đồng |
| `prop_xe_tu.png` | Xe tù có Lư Thực | — | ô 256, pivot (128,247) = giữa đáy cách đáy 8 px; người 146 px cao |
| `prop_xe_tu_anim.png` | như trên, 4 frame | — | 1024×256 (4×256): đầu Lư Thực gật / thở dài / ngẩng; gợi ý 4 fps |

NPC: ô 128, 2 hàng × 4 cột (idle 4, talk 4, 10 fps), pivot (64,120), cùng bố cục `npc_luu_bi_down` (512×256). Chỉ hướng down.
`@2x` + GIF từng hàng nằm trong `sprites/` (không chép vào client).

## Ảnh duyệt
- `preview_npc_gd2.png` (×2): hero P1 chiến nam + tóc | 8 NPC (hàng 1 idle#0, hàng 2 talk#1) | 4 frame xe tù đặt cạnh hero.
- `sprites/preview/*.gif` (idle/talk từng NPC, xe tù anim).
- `work/ov_all.png`: đa giác rig (xanh = đầu, vàng = tay, đỏ = đường cắt khuỷu, lục = kiếm đeo `over`).

## Cách làm
1. Ảnh gốc GĐ1 (`npc/work/rgba`) đã bị xoá → ref style lấy lại từ `gear/work/meshy_archive/` (Lưu Bị pro
   `01a1aa9e-7a95…`, Lão Trương nano `01a1aa9e-7a8e…`), chép vào `source/ref_style_*.png`.
2. Meshy (`tools/gen1.sh`, prompt `source/prompts/`, ảnh + json `source/raw/`): 6 tướng có tên = 1 pro/người
   (ref Lưu Bị), quân y + dịch thừa = 1 nano/người (ref Lão Trương), xe tù = nano (ref ảnh Lư Thực v1).
   Prompt giữ khung GĐ1 (tay cầm đồ bên trái màn hình, tay phải màn hình rảnh để vung khi nói).
   Lư Thực và Đổng Trác ra ngược bên → **lật ngang ảnh gốc** (`work/mirror/`, 0 credit). Hệ quả: nguồn sáng hai NPC này
   ở trên-phải thay vì trên-trái (cel 2 tông, khó thấy ở 1x) — AD xem.
3. Tách nền `tools/cutout_src.py` (bản sao art/tools, đổi đường ra) → `work/rgba/`.
4. **Mới: `tools/flatten.py`** — màu da ảnh Meshy (252,197,142) nằm giữa 3 mã §6 nên ép từng điểm cho ra mặt lốm đốm.
   Làm phẳng ảnh gốc trước khi rig: trung vị 5×5 → k-means 32 cụm → ép tâm cụm về bảng §6 (da → `#F2C9A0`/`#D9A27A`).
   Bản gốc giữ ở `work/rgba/*.orig.png`.
5. Rig: `specs/npc_common.py` (bản sao GĐ1, RGBA trỏ `gd2/npc/work/rgba`), toạ độ cả 8 NPC trong `specs/params.py`.
   Tào Tháo có kiếm đeo hông làm mảnh `over` như Lưu Bị. Đổng Trác: talk bỏ nghiêng thân (người rất rộng, nghiêng 1° làm
   chân lệch đáy 1 px).
6. Render Godot qua `gd2/tools/render_locked.sh`, project riêng `godot/`. Một NPC: `sh gd2/npc/tools/run.sh npc_<tên> godot`
   (bỏ `godot` = render Python). Cả lượt: `tools/godot_all.sh`.
7. Xe tù: `tools/xe_tu.py` — sót 57 px magenta trong khe song → trong suốt / viền; làm phẳng như bước 4; tách đầu bằng
   đa giác + loại màu gỗ, nền sau đầu lan màu ván; 4 frame (hạ 0/4/8/4 px gốc, nghiêng 0/−3/0/+3°). Lần 1 (v1) góc chéo
   isometric + song che mặt → vẽ lại v2 kiểu xe tù cổ điển (đầu thò qua lỗ nắp cũi).

## Kiểm tra §10 (`tools/check.py`, đo máy)
- 0 px ngoài bảng §6 cả 10 file (1x và @2x).
- NPC cao 96 px ở idle#0, đáy y = 119 mọi frame, pivot (64,120); assemble "không chạm mép, không mảnh rời" cả 8.
- IoU Godot/Python min: tao_thao 0,9999 · lu_thuc 0,9999 · dong_trac 0,9999 · vien_thieu 0,9997 · cong_ton_toan 0,9998 ·
  ton_kien 0,9996 · quan_y 0,9997 · tram_dich 0,9998 (đều ≥ 0,998).
- Xe tù: 4 frame cùng bbox x 69–187, đáy 247, không chạm mép, 1 mảnh.

## Credit (sổ `gear/credit_ledger.md`, K2:gd2-npc): **66 / 85**
pro 6 × 9 = 54 (lu_thuc, dong_trac, tao_thao, vien_thieu, cong_ton_toan, ton_kien) · nano 4 × 3 = 12
(quan_y, tram_dich, prop_xe_tu v1 hỏng, v2 dùng). Còn 19.

## AD cần xem
- Lư Thực / Đổng Trác là ảnh lật (sáng từ trên-phải).
- Thẻ trạm của dịch thừa có nét "chữ" giả (Meshy), ở 1x không đọc được.
- Xe tù: góc hơi chéo (không hẳn chính diện), Lư Thực áo tù trắng (không giáp) — đúng truyện.
- Tào Tháo cầm chén rượu (gợi "rượu còn ấm"); nếu muốn cầm kiếm thì vẽ lại 1 pro.
