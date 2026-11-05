# Giai đoạn 1.4 — 9 NPC (hướng down: idle + talk)

Ngày: 2026-11-05 · Theo YEU_CAU_SPRITE §4, PROMPT_MESHY (bảng NPC), STYLE_GUIDE §6.
Bản 1x đã copy vào `client/assets/sprites/` (khớp `NPC_ROWS` trong `client/scripts/sprite_sheet.gd`).

## Giao
`sprites/npc_<tên>_down.png` (+ `@2x`): ô 128×128, **2 hàng × 4 cột**: hàng 1 idle (4 frame, lặp), hàng 2 talk (4 frame, lặp), 10 fps.
GIF từng hàng trong `sprites/preview/`. Ảnh duyệt: `preview_npc_2x.png` (idle + talk, có tên), `preview_npc_scene.png` / `_50pct.png` (đứng cạnh nhà trong thành và hero).

| Mã | NPC | Đồ cầm |
|---|---|---|
| npc_luu_bi | Lưu Bị | song kiếm đeo hông |
| npc_truong_phi | Trương Phi | xà mâu dựng đứng |
| npc_quan_vu | Quan Vũ | Thanh Long Đao dựng đứng |
| npc_tap_hoa | Lão Trương | bàn tính |
| npc_tho_ren | Thợ rèn Mã | búa |
| npc_ma_phu | Mã phu Tô Song | roi ngựa |
| npc_thu_kho | Thủ kho Lý | chùm chìa khóa |
| npc_thuong_nhan | Thương nhân Chân | túi tiền |
| npc_bang_hoi | Quan bang hội | cờ lệnh |

## Cách làm
1. Ảnh gốc: Meshy image-to-image, tham chiếu style = ảnh chuẩn Mãnh Tướng (`buoc1/source/raw/hero_chien_nam_v2_armorfix.png`).
   **nano-banana-pro** cho Lưu Bị, Quan Vũ, Trương Phi (PROMPT_MESHY G3); **nano-banana** cho 6 NPC phụ. Tất cả dùng bản v1, không phải tạo lại.
   Prompt: `source/prompts/npc_*.txt`; task id, model và prompt: `source/raw/npc_*_v1.json` (Meshy không có seed).
   Tư thế rig: tay cầm đồ ở bên trái màn hình, đứng ngoài thân; tay bên phải màn hình để trống, dùng để vung tay khi nói.
2. Rig cắt bộ phận Godot Skeleton2D (`rig/specs/npc_common.py` + `rig/specs/npc_<tên>.py`, file gốc `.tscn` trong `rig/godot/`):
   - **đầu** (gồm râu, mũ) xoay quanh cổ;
   - **tay rảnh** xoay quanh vai;
   - **thân** gồm chân, tay cầm đồ và vũ khí dựng; bone đặt ở gốc chân nên khi thở chỉ co giãn, bàn chân không nhấc;
   - kiếm Lưu Bị là một mảnh riêng gắn vào thân, nằm trên tay;
   - chỗ bị che (cổ, vai, phần tay dưới kiếm) đã tô bù.
   - idle: thở, đầu nhấp nhẹ, tay đung đưa.
   - talk: tay vung ra rồi lên theo 2 nhịp, đầu gật/nghiêng, thân hơi nhún.
3. Render bằng Godot 4.7.2 trong Docker (`sh rig/run_npc.sh npc_<tên> npc/sprites godot`), ghép bằng `rig/assemble.py`.
   Sửa chung trong `rig_build.py`: mẩu nhỏ bị tách khỏi thân (đầu ngón tay) nhập về bộ phận nằm sát nó, để không còn mảnh vụn đứng yên khi tay vung.

## Checklist §10 (đã đo bằng máy)
- 0 màu ngoài bảng §6. Áo Thương nhân Chân dùng tím `#5A2E8F` / `#B36BFF`, đã có trong §6 (bảng nguyên tố/độ hiếm), bảng màu không thêm mã nào.
- Người cao 96 px (idle frame 0). Đáy y = 119 ở mọi frame, tức pivot giữa chân cách đáy 8 px. Không frame nào chạm mép ô, không có mảnh rời.
- Bản Godot khớp bản render Python (IoU ≥ 0.9998). Viền `#2A1A12`, cel 2 tông, sáng từ trên-trái, không bóng đổ.

Credit Meshy: tốn 45, còn 519.
