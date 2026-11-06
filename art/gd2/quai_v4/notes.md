# Nhánh quai_v4 — quái thường vùng 4 (Từ Châu / Hạ Phì), 2026-11-06

Theo `art/gd2/BRIEF_GD2A.md` + `BRIEF_GD2B.md`. Sheet MON 768×640 (ô 128, pivot (64,120), 5 hàng idle4·walk6·attack6·hurt2·die6), side quay phải.
Bản 1x đã chép vào `client/assets/sprites/` (tên mới, không trùng); @2x ở `sprites/`. Mục meta: `sprites_entries.json` (18 mục `{"cell":[128,128],"pivot":[64,120]}`).
Tinh anh + kỵ binh HR vùng 4 thuộc nhánh `quai_v4b` (không làm ở đây).

## Bảng giao

| Mã | Cấp | Rig / nguồn | Vũ khí | Đòn (frame 4 = trúng) | Ảnh duyệt |
|---|---|---|---|---|---|
| mon_quan_vien_thuat | 74 | H: nano down + pro up/side | giáo `w_thuong` (dùng lại, rút ngắn 0.76) | đâm giáo (`thrust`) | preview/preview_mon_quan_vien_thuat.png |
| mon_dao_tac_mang_dang | 68 | H gầy: nano down + pro up/side | dao ngắn (nano `w_dao_ngan`) | đâm/chém nhanh (`thrust`, không trượt) | preview/preview_mon_dao_tac_mang_dang.png |
| mon_thuy_tac_hoai_ha | 60 | H: nano down + pro up/side | lao móc (nano `w_lao_moc`) | ném lao (`chop` sửa = `throw`): 1–2 giơ qua vai, 3 phóng, **4 thả lao** (lao trong tay ẩn frame 4–5) | preview/preview_mon_thuy_tac_hoai_ha.png |
| mon_ca_sau_song_hoai | 64 | Q2 mới: nano side + nano down/up (ref = side); animation của sói `mon_soi_xam` chỉnh (bước ngắn, đớp ngẩng mõm, đuôi quẫy; die down/up = nằm bẹp chân xoè, không lăn) | — | vồ đớp (của sói, frame 3 trúng như sói) | preview/preview_mon_ca_sau_song_hoai.png |
| mon_ham_tran_doanh | 77 | H giáp nặng: nano down + pro up/side; to hơn lính thường (H 98) | đao ngắn `w_dao_ngan` (to hơn) + khiên lớn (nano `w_khien`, side = bản ép ngang 42%) | chém (`chop`) | preview/preview_mon_ham_tran_doanh.png |
| mon_phuong_si_vien_thuat | 85 | H: nano down + pro up/side; râu dài cắt theo đầu | kiếm gỗ đào (nano `w_kiem_dao`) | vung kiếm (`chop`) — **frame 4 tung phép** | preview/preview_mon_phuong_si_vien_thuat.png |

Ảnh duyệt tổng: `preview_quai_v4.png` (6 quái × 3 hướng × idle/walk/attack/hurt/die, cạnh hero P1).

## §10 (`tools/check.py`, bản Godot)
Cả 6 × 3 hướng: 0 màu ngoài bảng §6 (1x và @2x) · đáy idle y=119 · 0 chạm mép · 0 mảnh rời · IoU Godot/Python ≥ 0.9997.
Chiều cao idle: người 92–101 (Hãm Trận 98–101, đạo tặc 92–95); cá sấu down 56 / up 64 / side 36 (dài ~84 px).
Render Godot được khoá ngay (không phải chờ) — không dùng render Python làm bản giao.

## Cách làm (khác quai_v3)
- Tool chép từ quai_v3 (`tools/`), thêm: `tools/build.sh` (rig_build + peek), `tools/deliver.sh` (chép 1x, kiểm trùng tên, ghi sprites_entries, preview), `tools/sheet.py`.
- **`specs/h_auto.py`**: dựng dict hướng H từ vài mốc (cổ, vai, mép trong tay, hông, đũng, chân) thay vì gõ tay đa giác; `head_poly`/`torso_fill` ghi đè khi cần (râu dài). Phụ kiện qua `extra` + `extra_bones` (khiên).
- Đọc toạ độ phải trên ảnh lưới từng ảnh riêng (`work/grid_*.png`), không đọc trên ảnh ghép thu nhỏ (lỗi 1 lần ở đạo tặc).
- `demagenta.py --wide --hue` cho side thủy tặc (nền lọt lưới đánh cá) và side phương sĩ.

## Credit (sổ `gear/credit_ledger.md`, K2:gd2-quai_v4): **126** / 200
12 nano (5 down + 3 cá sấu + 4 vũ khí) = 36 · 10 pro (5 up + 5 side) = 90. 2 lần gọi lỗi lúc đầu (sai tách tham số, không tốn). Không vẽ lại ảnh nào.

## FX cho nhánh icon_vfx_b
- thuy_tac_hoai_ha: `fx_mon_lao_moc` — lao móc bay ngang (cán gỗ nâu, đầu sắt có ngạnh, cuộn dây thừng) — ra ở frame 4 đòn đánh, từ tay (side: ngang ngực, phía trước).
- phuong_si_vien_thuat: fx nổ vùng (bùa vàng + khói) — frame 4 đòn đánh.
- Còn lại cận chiến, dùng fx va chạm chung.

## AD cần xem
- Cá sấu: bảng §6 không có xanh rêu → ép màu ra nâu ô liu (down/up nâu hơn side). Nếu muốn xanh hơn cần thêm màu "cá sấu" vào §6.
- Cá sấu die down/up chỉ nằm bẹp + chân xoè (lăn 90° như sói thì dài quá, chạm mép); idle chưa làm "nằm phục".
- Quân Viên Thuật: giáo dùng lại (cán đỏ, chùm tua đỏ lớn của Khăn Vàng) — rút ngắn để đâm side không chạm mép.
- Hãm Trận side: khiên nhìn nghiêng (ép ngang), đặt trước bụng; hướng up khiên sau lưng tối màu.
- Thủy tặc: lao trong tay biến mất frame 4–5 (đã thả); idle frame sau hiện lại. Side tư thế ném chỉnh riêng.
- Phương sĩ: ống tay rộng, tay không tách hẳn thân (ảnh nano) — vung kiếm vẫn đọc được.
