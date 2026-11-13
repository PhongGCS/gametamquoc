# Sử Ký — việc lập trình (server + Godot)

Thiết kế: `docs/KE_HOACH_SU_KY.md` mục 3. Chưa làm cho đến khi chủ dự án duyệt mục 7.

## Server (Rust)

- [ ] **T1 Dữ liệu nhiệm vụ ra file.** Đọc `server/content/su_ky/quests/*.tsv` + `reg/*/*.tsv` + `codex/*.md` lúc khởi động. Định dạng: `docs/su_ky/DINH_DANG_DU_LIEU.md` (19 cột). Không dùng `server/data/` (dữ liệu lúc chạy, gitignore). Thưởng vẫn tính bằng `reward(rk, lv)`. Chuyển 100 nhiệm vụ trong `data/gd2.rs` + `data.rs` sang TSV (giữ nguyên mã). Lỗi dữ liệu (NPC/quái/vật phẩm không tồn tại) phải báo rõ dòng nào lúc khởi động.
- [ ] **T2 Trường mới trong `QuestDef`:** `year: u16`, `chapter: String`, `faction: Option<String>` (áo lính, tùy chọn), `scene: Option<String>`, `next: Option<String>` (xong tự nhận), `lines: Vec<(speaker, text)>`, `codex: Option<String>`.
- [ ] **T3 Loại nhiệm vụ mới:** `reach` (vào bán kính điểm), `escort` (NPC đi theo đường, chết = thất bại), `defend` (giữ điểm N giây, quái đánh vào), `duel` (1v1 trong bản sao), `choose` (gửi lựa chọn hội thoại, đúng mới xong).
- [ ] **T4 Thân binh:** KHÔNG có NPC chiến đấu/đồng hành. Trong `scene` người chơi tự làm việc; quái theo cấp người chơi; người chơi chết = thua, làm lại ngay. Tùy chọn: khoác lớp áo lính theo `faction`. `escort` chỉ hộ tống NPC không đánh nhau (dân, xe lương, thuyền).
- [ ] **T5 Bản sao cảnh** (`scene`): map riêng mỗi người (hoặc mỗi tổ đội), dựng từ map có sẵn + danh sách spawn trong TSV cảnh.
- [ ] **T6 Sử Ký:** lưu các trang `codex` đã mở cho mỗi người chơi; gói tin gửi danh sách.

## Client (Godot)

- [ ] **T7 Hội thoại nhiều người** với chân dung (`portrait_<npc>.png`), nút chọn cho `choose`.
- [ ] **T8 Sách Sử Ký:** dòng thời gian 184–280, trang theo năm, tranh minh họa, chân dung nhân vật đã gặp, ô "Sử thật / Diễn nghĩa".
- [ ] **T9 Cảnh thân binh:** vào/ra cảnh, áo lính theo phe (tùy chọn), thanh nhiệm vụ hiển thị năm/chương.
- [ ] **T10 Sổ nhiệm vụ** lọc theo năm, theo loại (Chính sử / Thân binh / Dã sử).

## Tích hợp ảnh Sử Ký (thêm 2026-11-13)

Ảnh đã làm: `art/su_ky/mau184/` (lô mẫu) và `art/su_ky/lo2_184_191/` (xem NOTES.md). Tên file = mã trong dữ liệu.

- [ ] **T11 Chân dung hội thoại:** chép `portraits/*.png` → `client/assets/sprites/portrait_<mã>.png` (1x, cạnh dài ~256px). Hội thoại (T7) hiện chân dung theo mã NPC/người nói trong `lines`; thiếu thì dùng chân dung mặc định.
- [ ] **T12 NPC đứng mới:** cần sheet `npc_<mã>_down.png` 512×256 (8 khung 128px, idle). Ảnh tĩnh ở `npc/` → làm sheet thở (art), rồi đặt NPC theo `reg/*/npcs.tsv` (map, vị trí mô tả).
- [ ] **T13 Icon vật phẩm nhiệm vụ:** `icons/*.png` → `icon_<mã>.png`; đăng ký item theo `reg/*/items.tsv` (loại `quest`, không bán).
- [ ] **T14 Quái mới:** `mon_<mã>_{down,side,up}.png` → thêm MonDef theo `00_DANH_MUC.md` mục 4.2 (cấp theo cảnh/map).
- [ ] **T15 Map mới** `uyen_thanh`, `luong_chau`, `truong_sa`, `dich_kinh` (+ biến thể `@an_hy`, `@nguyen`, `@hien_son`, `@gioi_kieu`, `dong_lua_hoang@lua`): mapgen mới theo khuôn `mapgen/v*.rs`, nền `terrain_*`, tường/cổng/đồ vật trong `map/<mã>/`. Góc tường ghép bằng `art/tools/make_wall_corner.py`.
- [ ] **T16 Tranh Sử Ký:** `sk/*.png` + `mau184/sk_184_*.png` → `client/assets/su_ky/sk_<năm>_*.png` (không phải sprite, nén webp), dùng trong sách Sử Ký (T8).

## Tiến độ 184–192 (2026-11-13)

- [x] T14 quái mới 184–192: MonDef thật trong `server/src/data/gd2.rs` (hac_son_tac, khuong_ky, khuong_cung_ky, bach_ba_tac, tay_vien_binh, ngu_lam_quan, thap_thuong_thi tinh anh, loan_binh_truong_an). Năm 193+ vẫn quái tạm.
- [x] T15 5 map `server/src/mapgen/v8.rs` (uyen_thanh, luong_chau, dich_kinh, truong_sa, truong_an); biến thể @hien_son → Uyển Thành, @gioi_kieu → Dịch Kinh; @an_hy / @nguyen / @lua = đồ vật ở map gốc (`server/content/su_ky/placements.tsv`, dòng prop).
- [x] Vị trí NPC / điểm / hộ tống / node 184–192 đặt tay: `server/content/su_ky/placements.tsv`. Năm sau: thêm dòng vào file này (test `su_ky_184_192_playable` mẫu cho kiểm tra).
- [x] Năm 193+: NPC / điểm / hộ tống / node đặt trong placements.tsv (xem mục 193–280 dưới).

## Tiến độ 193–280 (2026-11-13)

- [x] Cả 2000 nhiệm vụ 184–280 qua test chơi được: `su_ky_{184_192,193_200,201_210,211_220,221_235,236_255,256_280}_playable` (hàm chung `playable(lo, hi, min)`).
- [x] placements.tsv 193–280: NPC (trước nhà / phủ / lều gần khu an toàn), điểm reach/defend (theo từ khoá mô tả: cổng, bến, trại, kho, rừng, núi…), 82 đường hộ tống (có đường trọn, 900–2600 px), node khai thác (3 chỗ gần nhau). Sinh bằng test bỏ qua `su_ky::gen::gen_placements` (`SK_GEN=lo-hi SK_OUT=file cargo test --release gen_placements -- --ignored`), rồi chép vào file. Dòng `npc` cho NPC đã có không cần dòng reg (thêm chỗ đứng ở map khác).
- [x] Món chế thiếu công thức → công thức `r_sk_<mã>` sinh lúc nạp (nguyên liệu = vật phẩm gather cùng sự kiện / nêu trong cột source / sắt + gỗ).
- [x] 26 vật phẩm collect không nguồn → node `nd_<mã>` trong reg/*/nodes.tsv; 9 node gather dùng lại ở map khác → node `<vật phẩm>_<map>`.
- [x] Kill/duel quái không có bãi trên map hoặc lệch cấp > 10 → `scene=1` (quái riêng theo cấp người chơi), 63 nhiệm vụ.
- [x] 5 quái tạm → MonDef thật (gd2.rs) + ảnh mới (lo7 raw/g8–g10, GPT Image low, lưới 3x2): vuong_kinh, nhac_lam, tu_ma_tru, thu_co_nang, ton_ham.
- [ ] Vị trí sinh tự động: nên xem lại bằng mắt từng map (ảnh mẫu `art/su_ky/preview_maps/nv_*.png`); nhiều NPC dồn về dãy nhà khu phố phía nam map.
- [ ] Cảnh (`scene=1`) vẫn là bản tối giản (quái riêng quanh người chơi), chưa có map bản sao (T5).

