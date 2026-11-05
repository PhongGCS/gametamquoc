# Giai đoạn 1.3 — Quái và boss

Theo YEU_CAU_SPRITE §2, STYLE_GUIDE §3 (tỉ lệ) và §6 (màu thú). Hàng khớp `MON_ROWS` của client:
idle 4 · walk 6 · attack 6 (12 fps, frame 4 trúng đòn) · hurt 2 · die 6 (giữ frame cuối). Ô 128, 3 file theo hướng down / up / side.
Bản 1x đã copy vào `client/assets/sprites/`.

## mon_tho_rung — Thỏ Rừng (xong 2026-11-05)
- Ảnh gốc: nano-banana-pro, 3 hướng (`source/raw/tho_rung_{side_v1,up_v1,down_v2}.png`, prompt trong `source/prompts/`).
  Hướng ngang lấy sói ảnh chuẩn làm tham chiếu style. Up/down lấy hướng ngang (và ảnh up) làm tham chiếu để giữ đúng một con.
  Bản down v1 ra nghiêng 3/4 nên đã làm lại.
- Rig 4 chân riêng (`rig/specs/mon_tho_rung.py`, `.tscn` trong `rig/godot/`):
  - thân gắn ở đáy, nên co giãn không làm nhấc chân;
  - đầu, 2 tai, đuôi;
  - ngang: chân sau, chân trước gần, chân trước xa;
  - down: 2 chân trước + 2 chân sau;
  - up: 2 chân sau + đuôi.
- Animation:
  - idle: thở, tai giật;
  - walk: **nhảy** (nhún, bật, bay lên 6 px, tiếp đất nén), chân sau đạp ra sau, chân trước vươn tới;
  - attack: **húc đầu** (co lấy đà rồi lao tới, frame 4 xa nhất);
  - hurt: bật lùi, tai cụp;
  - die: hướng ngang lật ngửa chổng 4 chân; down/up ngã nghiêng 90°.
- Tai đặt sau đầu (đầu được tô bù ở gốc tai), để khi tai xoay không lộ vạch viền cắt trên trán.
- Checklist §10:
  - 0 màu ngoài bảng §6;
  - cao 44 px (STYLE §3 ~44), rộng 38 / 31 / 43 px;
  - đáy y = 119 (pivot cách đáy 8 px);
  - không chạm mép, không mảnh rời;
  - Godot khớp Python (IoU ≥ 0.9997).
- Preview: `preview_tho_rung_2x.png` (có hero để so tỉ lệ), GIF từng hàng trong `sprites/preview/`.

Credit Meshy: tốn 36, còn 459.

## mon_soi_xam — Sói Xám (xong 2026-11-05)
- Ảnh gốc:
  - side dùng thẳng ảnh chuẩn Bước 1 (`buoc1/source/raw/mon_soi_xam_v1.png`, pro);
  - down/up dùng **nano-banana thường**, tham chiếu là ảnh chuẩn, đạt ngay lần đầu (`source/raw/soi_xam_{down,up}_v1.png`);
  - tốn 6 credit.
- Rig 4 chân (`rig/specs/mon_soi_xam.py`), project Godot riêng `mon/godot/`:
  - ngang: đầu, đuôi, 4 chân;
  - down: đầu, đuôi, 2 chân trước;
  - up: đầu, đuôi, 2 chân sau.
  - Chân và đuôi đặt sau thân, thân được tô bù ở gốc. Đầu không vẽ nét viền cắt, thân tô bù dưới cổ, nên khi xoay không lộ vạch.
- Animation:
  - idle: thở, vẫy đuôi;
  - walk: **chạy nước kiệu**, chân chéo đi cặp ±24°, thân nhún 1.5 px;
  - attack: **vồ cắn** (hạ thấp lấy đà, vồ 12 px, đầu chúi cắn ở frame 4);
  - hurt: bật lùi;
  - die: hướng ngang khuỵu xuống xoè chân, đầu gục; down/up ngã nghiêng 90°.
- Checklist §10:
  - 0 màu ngoài bảng §6;
  - cao 60 px, dài 83 px (STYLE §3 ~60 × ~90);
  - đáy y = 119 ở mọi frame;
  - không chạm mép, không mảnh rời;
  - Godot khớp Python (IoU ≥ 0.9998).
- Preview: `preview_soi_xam_2x.png` (nền rừng, có hero so tỉ lệ), GIF trong `sprites/preview/`.

## Tiếp theo
mon_son_tac → mon_khan_vang (dùng rig người) → boss_trinh_vien_chi (ô 256 + hàng skill 8 frame).
