# Nhánh quai_v6 — quái thường vùng 6 (Kinh Châu / Xích Bích), 2026-11-06

Làm theo `BRIEF_GD2A.md`, `BRIEF_GD2B.md` và `BRIEF_GD2C.md` (có kiểm tím Độc).
- Sheet MON 768×640: ô 128, pivot (64,120), 5 hàng (idle 4 · walk 6 · attack 6 · hurt 2 · die 6). Side quay phải.
- Đã chép bản 1x vào `client/assets/sprites/`. Cả 18 tên đều mới, không đè file nào. Bản @2x để ở `sprites/` (giao long: `ranS/sprites/`).
- `sprites_entries.json`: 18 mục `{"cell":[128,128],"pivot":[64,120]}`.
- Tinh anh và kỵ binh HR vùng 6 thuộc nhánh `quai_v6b`, nhánh này không làm.

## Màu
- **Quân Tào:** giáp lam đen `#4A5A78`/`#1F4E5F`, xám thép `#8C8579`/`#7F8287`, khăn/cờ đen `#2B2A30`, áo xám `#6E6A62`. Không có đỏ (tránh trùng Thục).
- **Thủy quân Kinh Châu:** áo nâu `#7A5230`/`#5A4632`, khăn và đai lục `#5E8F45`, quần lục `#3E8E4E`. Băng tay đen = đã hàng Tào.
- **Giao long:** vảy lam lục `#1F4E5F`/`#2E8B57`, vây `#4FA3C7`, bụng kem `#EAD9B5`, sừng ngà `#D8D2C4`, râu và mắt vàng `#E8C547`.

## Bảng giao

| Mã | Cấp | Rig / nguồn | Vũ khí (0 credit) | Đòn (frame 4 = trúng) | Cao idle |
|---|---|---|---|---|---|
| mon_thanh_chau_binh | 120 | H: nano down + pro up/side | đao ngắn `w_dao_ngan` (quai_v4) | bổ đao (`chop`) | 97–100 |
| mon_thuy_quan_kinh_chau | 123 | H: nano down + pro up/side | lao móc `w_lao_moc` (quai_v4) | đâm lao (`thrust`) | 95–98 |
| mon_thiet_lien_binh | 132 | H to con (giáp xích, xích quấn ngực): nano down + pro up/side | rìu `w_axe` (quai_v3) | bổ rìu (`chop`) | 100–103 |
| mon_cung_thu_chien_thuyen | 137 | H: nano down + pro up/side; ống tên sau lưng | cung `w_bow_v1` (quai_v1b) | `bow_shoot` (mới): nâng cung, kéo dây 2–3, **frame 4 bắn** -> `fx_mon_mui_ten` có sẵn; down/up cung dựng trước ngực | 96–99 |
| mon_giao_long | 141 | **S: dùng lại rig `ran_S`** (`ranS/`), 1 pro 3 hướng, k 0,16 (rắn 0,13) | — | `spit` (mới): rướn cổ ngửa đầu 1–2, **frame 4 vươn tới phun** phép nước vùng | down 86 · up 87 · side 67×103 |
| mon_hoa_thuyen_cam_tu | 144 | H: nano down + pro up/side | bình dầu cháy `w_binh_dau` (quai_v5) | `charge` (mới): khom giơ bình 1–2, lao tới chìa bình 3–4 (**frame 4**); **die = nổ**: bình ẩn từ frame 1 | 94–97 |

Rắn đầm lầy để so: down 65, up 68, side 48×80. Giao long to hơn khoảng 1,3× nhưng vẫn cách mép ô ≥ 6 px.

Ảnh duyệt:
- Tổng: `preview_quai_v6.png` (6 quái × 3 hướng × idle/walk/attack/hurt/die, cạnh hero P1).
- Từng con: `preview/preview_<mã>.png`.

## §10 (`tools/check.py`, bản Godot; giao long `ranS/tools/check_preview.py` + `iou.py`)
- 0 màu ngoài bảng §6 (1x và @2x).
- Đáy idle ở y=119.
- 0 frame chạm mép, 0 mảnh rời.
- IoU Godot/Python ≥ 0,9996.
- Die nằm ngang: đáy tới 122–123 ở vài con (vẫn trong ô).
- Giao long attack down: đáy ≤ 121.

## Kiểm tím Độc #5A2E8F (`tools/purple.py [--fix HEX]`)
- **1x (bản vào client):** 0 px ở cả 18 sheet.
- **@2x:** có px tím ở viền hồng sót lại (giữa lông tên, dải khăn) và đã đổi hết về 0.

| Sheet @2x | Trước | Đổi sang | Sau |
|---|---|---|---|
| cung thủ side | 43 | `#6B3A22` | 0 |
| hỏa thuyền side | 24 | `#5A4632` | 0 |
| hỏa thuyền up | 12 | `#5A4632` | 0 |
| giao long side | 4 | `#1F4E5F` | 0 |

## Cách làm
- **Quái H:**
  - Tool và spec chép từ quai_v5 (`tools/*`, `specs/h_auto.py`, `h_common.py`), đổi đường dẫn sang quai_v6. Ref style là `work/ref_kv_*` của quai_v5.
  - Đòn mới viết trong spec từng con: `bow_shoot`, `charge`, `boom`.
- **Giao long:**
  - `ranS/` là bản chép rig S của `ran_S`, đã sửa đường dẫn (`parents[...]`, cd art). Gồm `tools/rig_build_s.py`, `specs/rig_s_common.py` và godot riêng.
  - Spec: `ranS/specs/mon_giao_long.py`.
  - Sừng, râu và vây cổ nằm trong `head_poly` nên đi theo đầu.
  - Hurt side giật lùi 0,4× và die side đổ cổ nhẹ hơn rắn, để thân dài không chạm mép.
- Render Godot qua `render_locked.sh`, lần nào cũng lấy được khoá; có lúc chờ quai_v6b dưới 1 phút. Không dùng render Python làm bản giao.

## Credit (sổ `gear/credit_ledger.md`, K2:gd2-quai_v6): **114** / 150
- 5 nano = 15: 5 ảnh down.
- 11 pro = 99: 5 side + 5 up + 1 tấm giao long 3 hướng.
- 2 lần gọi lỗi lúc đầu do zsh không tách tên. Hai lần này không ra ảnh, sổ ghi "lỗi".
- Không vẽ lại ảnh nào.

## FX cho nhánh icon_vfx_c
- **Cung thủ:** `fx_mon_mui_ten` có sẵn, ra ở frame 4.
- **Giao long:** cần fx phép nước vùng, ra ở frame 4 (đầu vươn tới, miệng hướng trước).
- **Hỏa thuyền:**
  - Attack: lao tới, chìa bình cháy ở frame 4 (nên có fx lửa/va chạm).
  - Die: cần fx nổ phủ từ frame 1 (bình đã ẩn).
- Thanh Châu binh, thủy quân, thiết liên binh đánh cận chiến, dùng fx va chạm chung.

## AD cần xem
- **Hỏa thuyền:** ảnh nano down vẽ mặt đen nhẻm bồ hóng cả mặt; side/up là da sạm, chỉ lem nhem. Đều trong bảng màu.
- **Cung thủ:**
  - Cung khá mảnh ở 1x.
  - Down/up khi bắn: cung dựng trước ngực, vai trái có vài px viền gợn chỗ tay rời thân.
- **Giao long:**
  - Down: thân cuộn sau đầu, nên khúc thân sau sừng đi theo đầu. Die down: đầu ngả nghiêng 65° (như rắn).
  - Attack side: cổ vươn ngang về trước, không chúi đất.
- **Thiết liên binh side:** sải chân rộng (ảnh pro vẽ bước dài).
