# Lô 4 — NPC đứng Sử Ký còn thiếu (505 mã), 2026-11-13

Đã xong cả 505 mã: hình đứng, hướng xuống, sheet thở 512×256. Chưa làm chân dung.

- 18 mã biến thể vị trí (luu_bi_tt/tc/td/gm, quan_vu_tt/tc/qd/td, truong_phi_tt/td/gm, gia_cat_luong_td/gm,
  trieu_van_td, quan_y_qd/tao/thuc/ngo): chép từ npc_<gốc>_down.png, không sinh ảnh.
- 487 mã sinh mới: GPT Image 2 low (`tools/gpt-image.mjs`, style npc, 1024×1536), 55 lưới 3×3
  (b01–b55; b16, b55 chỉ 5 ô). 55 lần sinh, ước tính khoảng 11.700 đ (~212 đ/ảnh). Không lưới nào phải sinh lại.
  Meshy không dùng: key 2 còn 100 credit (dưới mức dự trữ), key 1 còn 0.
- Mô tả từng NPC: desc/bNN.tsv (all1–3.tsv là bản gộp). Màu theo phe: Thục xanh lá, Ngụy xanh đậm / đen,
  Ngô đỏ, Tấn tím, Viên vàng đất, Tây Lương bạc + lông thú, Kinh Châu xanh ngọc, Nam Man đồ bộ lạc. Dân thường đổi màu và mũ.
- Quy trình: `./gen.sh bNN` → raw/bNN.png → split_grid → npc/<mã>.png → make_npc_breath → sheets/.
  Lề trên mỗi ô được ghi trong prompt từ b03 trở đi.

Lỗi / lưu ý:
- split_grid báo "chạm mép ô" ở nhiều ô vì viền ô sáng màu trong ảnh lưới; kiểm sheet thì không ô nào bị cụt.
- Chu Du, Trình Phổ (b02): đỉnh mũ / chùm lông sát mép, cắt phẳng 1–2 px (lô trước khi thêm lề).
- Mạnh Hoạch, Đổng Đồ Na, Chúc Dung đội mũ lông vũ hơi giống mũ thổ dân châu Mỹ. Nếu cần thì sinh lại kiểu Nam Man khác.
- Một số NPC cầm hoặc dắt vật to (Lái ngựa Khương có ngựa, lính kéo xe có xe), nên người trông nhỏ hơn trong ô 128.

## Đợt 2 (cùng ngày): sửa hình đứng + chân dung
- r01 (1 lưới): Mạnh Hoạch, Đổng Đồ Na, Chúc Dung vẽ lại kiểu Nam Man (khăn vải, mũ mây đan, hình xăm, vòng nanh, da báo, không mũ lông vũ);
  Chu Du, Trình Phổ vẽ lại có lề trên. r02 (1 lưới đứng + 1 lưới chân dung): Sa Ma Kha cũng bị mũ lông vũ → mũ da hổ, áo da gấu.
- Chân dung: pdesc/p00–p53 (54 lưới 3×3, 1024², style portrait), cắt vào portraits/, chép client cạnh dài 256 (485 file).
  Mô tả lấy y như hình đứng. 16 mã biến thể dùng lại portrait_<gốc>.png; gia_cat_luong_td/gm vẽ mới (chưa có portrait gốc).
- Tổng đợt 2: 57 lần sinh (~12.100 đ).
