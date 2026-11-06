# GĐ2 đợt B — NPC vùng 4 (nhánh npc_b), 2026-11-06

## Giao (1x đã chép vào `client/assets/sprites/`, không trùng tên; mục cần gộp: `sprites_entries.json`)
| File | Ai | Cầm (tay bên TRÁI màn hình) | Ghi chú |
|---|---|---|---|
| `npc_dao_khiem_down.png` | Đào Khiêm, lão thứ sử Từ Châu | gậy gỗ dựng đất | râu + tóc bạc `#D8D2C4`, mũ quan đen, áo ngọc bích `#2E8B57` viền xanh đậm `#1F4E5F`, đai vàng |
| `npc_mi_truc_down.png` | Mi Trúc, thương nhân | túi tiền buộc dây đỏ | mũ thương nhân nâu đai vàng, áo nâu `#8A5A34`/bóng `#6B3A22`, viền + đai vàng |
| `npc_tran_dang_down.png` | Trần Đăng, văn sĩ trẻ | quạt giấy xoè nửa | áo trắng ngà `#EFE8D8` viền lam `#3A6EA5`, khăn búi trắng ngà |

Ô 128, 2 hàng × 4 (idle 4, talk 4, 10 fps), pivot (64,120), 512×256 như `npc_luu_bi_down`. `@2x` + GIF trong `sprites/` (không chép client).

## Cách làm (y quy trình `gd2/npc/`, tool chép sang `tools/`, đổi đường dẫn)
1. Meshy nano ×3 (`tools/gen1.sh`, prompt `source/prompts/`, ref style `source/ref_style_luu_bi.png`). Prompt khung GĐ1: đồ cầm tay
   bên trái màn hình, tay phải màn hình rảnh để phẩy khi nói. Cả 3 ra đúng bên ngay lần 1 → **không lật ảnh** (nguồn sáng trên-trái, đúng GĐ1).
2. `cutout_src.py` → `flatten.py` (như đợt A).
3. Sửa gốc 0 credit: `tools/hair_silver.py` (Meshy vẽ tóc Đào Khiêm đen → đổi tóc dưới mũ sang bạc §6);
   `tools/fix_v4.py` (khe nan quạt Trần Đăng sót tím từ nền magenta → `#D8C3A0`; áo gấm Mi Trúc ra đỏ đục + hoa văn lấm tấm →
   lọc đa số 25 px, ép 2 tông nâu phẳng).
4. Rig `specs/npc_common.py` + `specs/params.py` (Đào Khiêm: râu dài nằm trong mảnh đầu). `sh gd2/npc_b/tools/run.sh npc_<tên> [godot]`.
5. Render Godot qua `render_locked.sh` (project `godot/`), ảnh duyệt `tools/preview.py`.

## Kiểm tra §10 (`tools/check.py`)
0 px ngoài §6 (1x, @2x) cả 3 · cao idle#0 96 px · đáy y=119 mọi frame · không chạm mép, không mảnh rời ·
IoU Godot/Python min: dao_khiem 0,9998 · mi_truc 0,9999 · tran_dang 0,9998.

## Credit (sổ `gear/credit_ledger.md`, K2:gd2-npc_b): **9 / 70** (nano 3 × 3). Không vẽ lại. Vùng 5 còn 61.

## Ảnh duyệt
`preview_npc_v4.png` (×2): hero P1 | mỗi NPC hàng 1 idle 0-3, hàng 2 talk 0-3. GIF: `sprites/preview/npc_*_down_{idle,talk}.gif`.

## AD cần xem
- Trần Đăng có ria + chòm râu nhỏ (prompt xin mặt nhẵn) — để vậy, trông vẫn trẻ.
- Đào Khiêm: tóc bạc do script đổi màu; râu dài thuộc mảnh đầu nên khi gật đầu râu lắc theo (~2 px ở 1x).
- Mi Trúc: áo đã bỏ hoa văn gấm (luật "không hoa văn nhỏ"), gấm chỉ còn gợi bằng viền/đai vàng.

---
# Vùng 5 — doanh trại Quan Độ (phe Tào), cùng nhánh

| File | Ai | Cầm (tay bên TRÁI màn hình) | Ghi chú |
|---|---|---|---|
| `npc_truong_lieu_down.png` | Trương Liêu (Văn Viễn) | binh khí cán dài dựng đất (lưỡi đao-thương, Meshy không ra kích chuẩn) | mũ tướng đen chùm lông đỏ, giáp lam đen `#2B2A30`/`#4A5A78` viền đồng, áo choàng đỏ, râu ngắn |
| `npc_hua_du_down.png` | Hứa Du | cuộn bản đồ (Ô Sào) | áo văn quan nâu đất `#7A5230` viền vàng đất `#E0B23A`, **chân trần**, cười đắc ý, râu dê |
| `npc_tuan_du_down.png` | Tuân Du | bó thẻ tre | áo trắng ngà viền xanh đậm `#1F4E5F`, mũ văn sĩ đen |

Cách làm y vùng 4: 3 nano (ref Lưu Bị), cả 3 ra đúng bên ngay lần 1 → không lật; cutout + flatten, không cần sửa gốc thêm.
Toạ độ trong `specs/params.py`. Ảnh duyệt: `preview_npc_v5.png` (`tools/preview.py v5`).
§10: 0 px ngoài §6 (1x, @2x), cao 96, đáy 119, không chạm mép / mảnh rời; IoU min truong_lieu 0,9998 · hua_du 0,9999 · tuan_du 0,9998.
Credit vùng 5: 9 (nano 3 × 3). **Cả nhánh: 18 / 70.**
AD xem: Trương Liêu giáp còn vân lá giáp mảnh (đọc như ô lưới ở 1x); binh khí là đao-thương chứ không phải kích có nhánh ngang.
