# Nhánh quai_v7: quái thường vùng 7 (Ích Châu / Hán Trung), 2026-11-06

Làm theo `BRIEF_GD2A.md`, `BRIEF_GD2B.md` và `BRIEF_GD2C.md` (có kiểm tím Độc).
- Sheet MON 768×640: ô 128, pivot (64,120), 5 hàng (idle 4 · walk 6 · attack 6 · hurt 2 · die 6). Side quay phải.
- Đã chép bản 1x vào `client/assets/sprites/` (21 tên mới, không đè file nào). Bản @2x để ở `sprites/` (trăn: `ranS/sprites/`).
- `sprites_entries.json`: 21 mục `{"cell":[128,128],"pivot":[64,120]}`.
- Tinh anh (Trương Nhiệm, Hạ Hầu Uyên) và boss thuộc nhánh khác.

## Bảng giao
| Mã | Cấp | Rig / nguồn | Vũ khí (0 credit) | Đòn (frame 4) | Cao idle |
|---|---|---|---|---|---|
| mon_ich_chau_binh | 150 | H: nano down + pro up/side | đao ngắn `w_dao_ngan` | bổ (`chop`) | 96–99 |
| mon_no_thu_lac_thanh | 153 | H: nano down + pro up/side (side vẽ lại 2 lần) | nỏ `w_no_ich` = `w_no` đổi báng đỏ sang nâu | `shoot`, **frame 4 bắn** -> `fx_mon_no` có sẵn | 95–98 |
| mon_bao_den_ba_thuc | 158 | Q2: rig + anim `mon_soi_xam`; 1 nano sửa ảnh 3 hướng sói thành báo đen, giữ bố cục | — | vồ cắn (của sói) | 58–60 (sói 58–60) |
| mon_tran_gam_thuc_son | 161 | S: rig `ran_S` chép ở `ranS/`; ảnh rắn đầm lầy tô lại hoa văn gấm bằng script, 0 credit; K 0,16 | — | mổ (`attack` rig S) | down 76–79 · up 81–83 · side 57–59 (rắn 65/68/48) |
| mon_nguy_binh_han_trung | 166 | H: nano down + pro up/side | giáo `w_thuong_nguy` + khiên `w_khien_nguy(_side)` (quai_v4, phần đỏ đổi sang lam đen/đen) | đâm (`thrust`) | 98–101 |
| mon_phuc_binh_dinh_quan | 169 | H: nano down + pro up/side, áo cỏ lá bịt mặt | đao ngắn `w_dao_ngan` | bổ (`chop`); ẩn thân = `fx_mon_khoi` của game | 96–99 |
| mon_ho_ve_quan | 175 | H to con: nano down + pro up/side, giáp đen, mũ có chùm lông, váy da hổ, giáp vai mặt hổ | đại đao `w_dai_dao` (0,56; 0,64 thì chạm mép lúc giơ) | bổ (`chop`) | 102–105 |

## Màu
- **Quân Ích Châu:** lục `#5E8F45`/`#3E8E4E`, nâu `#7A5230`/`#5A4632`, vải `#B9A27E`. Không có đỏ, không có lam.
- **Quân Ngụy / Hổ vệ:** lam đen `#4A5A78`/`#1F4E5F`, xám thép `#8C8579`/`#7F8287`, đen `#2B2A30`. Hổ vệ có thêm váy da hổ vàng `#E0B23A`.
- **Báo đen:** `#2B2A30`, ánh lam `#4A5A78` ở chỗ sáng, đốm mờ, mắt vàng.
- **Trăn gấm:** nền nâu `#7A5230`/`#5A4632`, mảng gấm vàng `#D4A537`/`#A87B2E` viền `#2B2321`, tâm `#8A5A34`, bụng `#EAD9B5`. Không có tím. Trong §6 không có màu "ô liu" thật nên nền ngả nâu đất.

## §10 (`tools/check.py`, bản Godot)
- 0 màu ngoài bảng §6 ở cả 1x và @2x.
- Đáy idle ở y=119; 0 frame chạm mép, 0 mảnh rời.
- IoU Godot/Python ≥ 0,9996.
- Die nằm ngang: đáy tới 121–123 ở vài con (vẫn trong ô).

## Kiểm tím Độc #5A2E8F (`tools/purple.py [--fix HEX]`)
- **1x (bản vào client):** 0 px ở cả 21 sheet.
- **@2x:** có px tím (viền hồng sót lại ở mép áo/tay) và đã đổi hết về 0.

| Sheet @2x | Trước | Đổi sang | Sau |
|---|---|---|---|
| Ngụy binh down / side / up | 15 / 17 / 14 | `#1F4E5F` | 0 |
| Phục binh up | 36 | `#5A4632` | 0 |
| Nỏ thủ side / up | 41 / 37 | `#5A4632` | 0 |
| Hổ vệ side | 1 | `#5A4632` | 0 |
| Báo đen, trăn gấm, Ích Châu binh | 0 | — | 0 |

## Cách làm
- **Quái H:** tool và spec chép từ quai_v6 (`tools/*`, `specs/h_auto.py`, `h_common.py`), đổi đường dẫn. Ref là `work/ref_kv_*`.
  - Prompt: `source/prompts/<tên>_<dir>_rig.txt` = `_head` + `_<dir>` + `d_<tên>`.
  - Thêm `tools/py.sh` (uv + pillow/numpy/scipy) và `tools/gridimg.py` (ảnh lưới toạ độ).
  - Thêm `tools/recolor_w.py` (đổi phần đỏ của vũ khí có sẵn sang màu phe).
- **Báo đen:** ghép 3 ảnh sói (rig GĐ1) lên nền hồng thành 1 tấm 2048², rồi 1 nano sửa ảnh -> `source/raw/bao_den_pack.png`.
  - Phóng ×2, tách nền, cắt về đúng toạ độ ảnh sói -> `work/rgba/bao_den_<dir>_v1.png`.
  - Spec `specs/mon_bao_den_ba_thuc.py`: side dùng nguyên xương sói. Down/up chỉnh chân và đuôi (đuôi mèo dài; up đuôi cong sang phải, tách riêng phần chóp).
- **Trăn gấm:** `ranS/` là bản chép rig S (quai_v6/ranS).
  - Tô màu bằng `ranS/tools/recolor_tran.py`. Spec ở `ranS/specs/mon_tran_gam_thuc_son.py`.
  - Side: lao mổ 0,3× và hurt giật lùi 0,4×, để thân dài không chạm mép.
  - Render bằng `ranS/tools/make_s.sh` (biến `PYONLY=1` chỉ chạy Python).
- Render Godot qua `render_locked.sh`; không lần nào phải chờ khoá lâu. Không dùng render Python làm bản giao.

## Credit (sổ `gear/credit_ledger.md`, K2:gd2-quai_v7): **126** / 150
- **6 nano = 18:** 5 ảnh down + 1 tấm báo đen 3 hướng.
- **12 pro = 108:** 5 side + 5 up + 2 lần vẽ lại side nỏ thủ.
- **Vẽ lại nỏ thủ side:**
  - Bản đầu: mũ vải nhọn, lệch với nón lá rộng vành ở down/up. Lỗi do mô tả `d_` ghi "cloth hat"; đã sửa.
  - Lần 1 hỏng: vòng đổi tên prompt đã đổi nhầm cả mẫu `_side.txt`, nên prompt thiếu câu "Side view" và ra ảnh chính diện.
  - Lần 2 đúng. Ảnh bỏ đi để ở `work/no_thu_side_v*_bo.png`.
- Trăn gấm 0 credit.

## FX cho nhánh icon_vfx_c
- **Nỏ thủ:** dùng `fx_mon_no` có sẵn, ra ở frame 4.
- **Phục binh:** ẩn thân dùng `fx_mon_khoi` có sẵn.
- **Trăn gấm:** đòn quấn làm chậm. Nếu cần hiệu ứng quấn/chậm thì nhánh fx làm; sprite chỉ có đòn mổ.
- Các con còn lại đánh cận chiến, dùng fx va chạm chung.

## AD cần xem
- **Nỏ thủ:**
  - Side đội nón chóp nhọn hơn bản down/up (down/up nón tròn vành rộng). Cùng màu và cùng ý.
  - Up khi bắn: nỏ bị thân che (giống nỏ thủ Tiên Đăng quai_v5).
- **Ích Châu binh:** mũ ở side xanh lục tươi hơn bản down/up (ảnh pro).
- **Ngụy binh:** mũ ở side/up xám thép, ở down xám lam.
- **Hổ vệ:** bản up có váy da hổ cả phía sau lưng; chùm lông ở side màu xám.
- **Phục binh:** áo cỏ to; tay vung kéo theo một mảng áo cỏ.
- **Trăn gấm:** dùng nguyên dáng rắn đầm lầy, chỉ to hơn ~1,23× và đổi hoa văn.
