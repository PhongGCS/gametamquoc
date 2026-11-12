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
