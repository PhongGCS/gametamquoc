# Nhánh quai_v3 — quái thường vùng 3 (Lạc Dương / Hổ Lao), 2026-11-06

Theo `art/gd2/BRIEF_GD2A.md`. Sheet MON 768×640 (ô 128, pivot (64,120), 5 hàng idle4·walk6·attack6·hurt2·die6), side quay phải.
Bản 1x đã chép vào `client/assets/sprites/`; @2x + GIF từng hàng ở `sprites/` + `sprites/preview/`.
Mục sprites.json: `sprites_entries.json` (18 mục, `{"cell":[128,128],"pivot":[64,120]}`) — nhánh tổng hợp gộp.
**Đã chuyển sang nhánh `quai_v3b` (luồng chính quyết):** `mon_tay_luong_ky` (HR), tinh anh `mon_ly_giac`, `mon_hoa_hung`.

## Bảng giao

| Mã | Rig / nguồn | Vũ khí | Đòn (frame 4 = trúng) | Ảnh duyệt |
|---|---|---|---|---|
| mon_cho_san | Q2 = rig sói GĐ1 nguyên vẹn, ảnh sói tô lại (lông nâu vàng, vòng cổ da đỏ đinh đồng) `tools/recolor_dog.py`, 0 credit | — | vồ cắn (của sói) | preview/preview_mon_cho_san.png |
| mon_tay_luong_binh | H mới: nano down + pro up + pro side (side sửa 2 lần nano: mũ, rồi râu/mặt → v3) | đao cán dài `gear/A weapon_dao_p2` (dùng lại) | đâm/chém kiểu giáo (`thrust`) | preview/preview_mon_tay_luong_binh.png |
| mon_no_thu_ho_lao | H mới: nano down + pro up/side | nỏ `gear/A weapon_no_p3` (dùng lại) | bắn nỏ (`shoot`, mới) — frame 4 bắn | preview/preview_mon_no_thu_ho_lao.png |
| mon_thich_khach | H mới: nano down + pro up/side | dao găm (nano mới, `source/raw/dagger.png`) | đâm nhanh (`thrust`, không trượt cán) | preview/preview_mon_thich_khach.png |
| mon_thiet_ve_dong_gia | H mới: nano down + pro up/side; giáp vai đi theo tay | rìu lớn `buoc2 axe_v1` (dùng lại, to hơn Sơn Tặc) | bổ rìu (`chop`) | preview/preview_mon_thiet_ve_dong_gia.png |
| mon_hoan_quan | H mới: nano down + pro up/side; áo dài che chân (chân = ống quần trắng + giày) | phất trần (nano mới, `source/raw/whisk.png`) | vung phất trần (`chop`) — frame 4 ném | preview/preview_mon_hoan_quan.png |

## §10 (bản Godot 1x/@2x, `tools/check.py`)
Cả 6 quái × 3 hướng: 0 màu ngoài bảng §6 (1x và @2x) · đáy idle y=119 · 0 chạm mép · 0 mảnh rời ·
IoU Godot/Python ≥ 0.9997. Chiều cao idle 94–97 (người; 1–3 px thừa là chùm tua mũ / tai mũ / vũ khí); chó 58–60.
Walk/attack lệch đáy ±1–3 px (chân nhấc / xoay) như sheet GĐ1; die nằm ngang nên đáy khác 119 (hoạn quan die 125, không chạm mép).

## Cách làm
- Ảnh: `tools/gen_batch.sh` (qua gen.py, key 2). Down nano với style ref `ref_kv_down` (Khăn Vàng GĐ1); up pro ref = down của chính con đó;
  side pro ref = ảnh rig side gốc Khăn Vàng (`work/ref_kv_side.png`, chỉ lấy tư thế/camera) + mô tả chữ (không đưa ảnh chính diện).
- Tách nền `tools/cutout_src.py` → `work/rgba/`; **`tools/demagenta.py`** dọn điểm ám magenta (nền lọt khe / viền) — bắt buộc,
  không có thì ép bảng màu ra đốm hồng (#E94B97). Hoạn quan KHÔNG dùng cờ `--wide --hue` (áo tím).
- Spec: `specs/mon_*.py`; đòn chung `specs/h_common.py` (thrust/chop/shoot/die_ chép + tham số hoá từ GĐ1; role `tilt`, `dtilt`,
  `slide`, `wz`). Godot project riêng `godot/` (RIG_GODOT), render qua `render_locked.sh`; `tools/make.sh <code>` = dựng + Python + Godot + assemble.
- Ảnh duyệt `tools/preview.py` (cạnh hero_chien_nam_p1 + hair, nền cỏ, 2x).

## Credit (sổ `gear/credit_ledger.md`, K2:gd2-quai_v3): **117** / 280
5 nano down (15) + 10 pro up/side (90) + 2 nano sửa side Tây Lương Binh (6) + 2 nano vũ khí (6). Không ảnh nào hỏng phải bỏ ngoài side v1/v2 Tây Lương Binh.

## FX cho nhánh icon_vfx (fx_mon_*)
- no_thu_ho_lao: `fx_mon_no_tien` — mũi tên nỏ ngắn (bolt) đuôi lông trắng, ~48×12, 1 hàng (tên lửa: thêm lửa đầu mũi cho q3_04 nếu muốn).
- hoan_quan: `fx_mon_binh_doc` — bình hồ lô độc xanh lục xoay khi bay (~32×32, 4–6 frame) + vỡ ra vũng/khói độc xanh-tím (phép vùng).
- thich_khach: (tuỳ chọn) `fx_mon_phi_tieu` — phi tiêu/dao ném nhỏ nếu cho đánh xa; ẩn thân làm bằng alpha ở client.
- thiet_ve_dong_gia, tay_luong_binh, cho_san: không cần đạn (cận chiến; chém/va chạm dùng fx chung).

## AD cần xem
- Nỏ thủ hướng down: nỏ chĩa chéo xuống trước (không chĩa thẳng camera — thử thẳng thì nỏ gần như mất hình).
- Hướng up: đòn đánh đi ra xa camera, vũ khí phần lớn khuất sau thân (như GĐ1).
- Nỏ thủ side: mũ vành rộng + lưới cổ hơi khác down (mũ tròn có tai) — cùng tông đen, chấp nhận.
- Thiết vệ side: đầu rìu lúc đứng bị khuất sau lưới cổ mũ, chỉ thấy cán; lúc bổ thì rõ.
- Hoạn quan: màu tím ép bảng ra tím-lam (#5A2E8F); mũ hướng up ra nâu sẫm (ảnh pro).
- Chó săn side: còn 1 mảng xám nhạt ở ngực (từ sói), ở 1x khó thấy.
