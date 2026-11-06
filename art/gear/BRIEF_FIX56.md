# Sửa sau đợt 2 (P5/P6) — luật chung cho agent, 2026-11-06

Mọi luật của `BRIEF_DOT2.md` + `BRIEF_DOT1.md` vẫn giữ (credit qua gen.py `--key 2`, render tuần tự, §10, chép 1x vào client, không commit, không gộp sprites.json, không sửa code, không xoá meshy_archive, tối đa 2 lần/ảnh rồi ghi TỒN).
Thư mục ghi: `art/gear/FIX56/<nhánh>/` + được sửa tại chỗ thư mục nhánh đợt 2 tương ứng `art/gear/P56/<hệ>/` (đó là nơi có job/tool/nguồn; giữ bản cũ của file bị thay trong `art/gear/FIX56/<nhánh>/before/`).

## Mục tiêu tông P5 mới (mục 1)
- Giáp / vải chính P5 = ĐEN TRUNG TÍNH, không ánh lam:
  - bóng / nền: #2B2A30 (≈ 65–70 % diện tích giáp ở 1x), có thể #2B2321 cho khe tối nhất;
  - mặt sáng: xám đen trung tính #5E6670 hoặc #6E6A62 (≈ 25 %), highlight rất ít #8C8579 / #9AA3AD;
  - BỎ #4A5A78 và #1F4E5F / #374C5A khỏi giáp, mũ, vải (kể cả vòm mũ).
- Giữ: vàng kim #D4A537/#E8C547, ngọc #2E8B57, da, mắt, tóc.
- Viền hệ: chien đỏ, cung xanh lá/nâu; **chỉ muu** được giữ lam #3A6EA5 ở VIỀN hệ (cổ tay, viền vạt, dây) — không ở mảng giáp.
- Kiểm bằng số ở 1x idle#0 mỗi hướng: tỉ lệ px "lam" (hue 190–250°, sat > 0,2) trên vùng giáp+mũ ≤ 3 % (muu: không tính viền hệ). Ghi số trước/sau vào STATUS + notes.

## Ảnh trước / sau (bắt buộc cho báo cáo)
`art/gear/FIX56/<nhánh>/before_after_*.png`: cột TRƯỚC | SAU, ở 1x thật + phóng 3x, trên nền cỏ.

## GIAO TIẾP (luồng chính giám sát mỗi phút; kẹt 8 phút / lặp vòng ≥ 4 lần render lại cùng bộ → bị dừng và chạy lại)
`art/gear/FIX56/<nhánh>/STATUS.md`: APPEND `HH:MM | <bộ> | <bước> | <kết quả / số đo> | tiếp: <việc tiếp>` mỗi bước và ≥ mỗi 3 phút khi render dài.
`CREDIT: <lý do> <số>` trước khi gọi Meshy; `CẦN QUYẾT: ...` khi cần duyệt; tin nhắn luồng chính → `ĐÃ NHẬN: ...`; xong → dòng `XONG` + báo cáo ngắn.
Riêng mốc cho nhánh icon: khi xong tông P5 của một hệ (đã chép client), ghi dòng `TONE P5 XONG <hệ>` kèm đường dẫn ảnh nguồn đã chỉnh tông (hi-res) để nhánh icon cắt.
