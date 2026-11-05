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
   - **tay rảnh** = bắp tay (xoay quanh vai) + cẳng tay (xoay quanh khuỷu, xem mục "Đánh bóng: tách cẳng tay");
   - **thân** gồm chân, tay cầm đồ và vũ khí dựng; bone đặt ở gốc chân nên khi thở chỉ co giãn, bàn chân không nhấc;
   - kiếm Lưu Bị là một mảnh riêng gắn vào thân, nằm trên tay;
   - chỗ bị che (cổ, vai, phần tay dưới kiếm) đã tô bù.
   - idle: thở, đầu nhấp nhẹ, tay đung đưa.
   - talk: bắp tay dang nhẹ, cẳng tay gập khuỷu lên trước ngực theo 2 nhịp, đầu gật/nghiêng, thân hơi nhún.
3. Render bằng Godot 4.7.2 trong Docker (`sh rig/run_npc.sh npc_<tên> npc/sprites godot`), ghép bằng `rig/assemble.py`.
   Sửa chung trong `rig_build.py`: mẩu nhỏ bị tách khỏi thân (đầu ngón tay) nhập về bộ phận nằm sát nó, để không còn mảnh vụn đứng yên khi tay vung.

## Checklist §10 (đã đo bằng máy)
- 0 màu ngoài bảng §6. Áo Thương nhân Chân dùng tím `#5A2E8F` / `#B36BFF`, đã có trong §6 (bảng nguyên tố/độ hiếm), bảng màu không thêm mã nào.
- Người cao 96 px (idle frame 0). Đáy y = 119 ở mọi frame, tức pivot giữa chân cách đáy 8 px. Không frame nào chạm mép ô, không có mảnh rời.
- Bản Godot khớp bản render Python (IoU ≥ 0.9998). Viền `#2A1A12`, cel 2 tông, sáng từ trên-trái, không bóng đổ.

Credit Meshy: tốn 45, còn 519.

## Đánh bóng: tách cẳng tay (2026-11-05)
Hàng talk trước đây xoay nguyên cánh tay quanh vai như một khúc gỗ. Nay tay rảnh được tách làm 2 mảnh,
0 credit Meshy (chỉ sửa rig, không tạo ảnh mới).
- **Bắp tay** (`arm`, xoay quanh vai) + **cẳng tay** (`forearm`, gồm bàn tay, bone con của `arm`, xoay quanh khuỷu).
  Mỗi spec `rig/specs/npc_<tên>.py` có thêm `cut` (2 điểm của đường cắt ngang khuỷu, vuông góc trục vai→bàn tay)
  và `elbow` (điểm xoay). `npc_common.split_arm()` tự cắt đa giác tay thành 2 phần. Ảnh duyệt đường cắt:
  `work/cut_khuyu_npc.png` (vàng = cả tay, đỏ = cẳng tay, xanh = đầu khuỷu tô bù, chấm tím = khuỷu, chấm xanh lá = vai).
- **Giấu mối nối khuỷu**: bắp tay vẽ *trên* cẳng tay và tắt viền mép cắt (`cut_outline: False`) nên lúc nghỉ
  khuỷu liền mạch, không có vệt tối. Cẳng tay giữ viền (mép trong vẫn rõ khi đưa ngang qua thân) và được lan màu
  thêm nửa đĩa tròn phía trên đường cắt (bán kính = 3/4 nửa bề ngang tay): lúc nghỉ nằm khuất dưới bắp tay,
  khi gập lộ ra thành đầu khuỷu tròn có viền. Tay áo rộng (Thủ kho, Thương nhân) xoè nhẹ như tay áo buông — chủ ý.
- **talk** (4 frame, 10 fps): bắp tay dang −18/−26/−20/−28°, cẳng tay gập +112/+134/+120/+142° (2 nhịp co cao /
  hạ thấp), co dọc 0,92→0,85 như chĩa ra trước; bàn tay lên ngang ngực. Đầu gật, thân nhún như cũ.
  Khi nói tay vẽ trên kiếm đeo hông (Lưu Bị) nhưng dưới đầu/râu.
  Riêng: **Quan Vũ** tay vẽ trên cả đầu → vuốt râu (`talk.z`); **Trương Phi** cẳng tay thấp hơn (+92…+120°) để bàn tay
  không chui dưới râu. **idle** giữ nguyên, thêm cẳng tay đung đưa 0–2°.
- Ảnh gốc Quan Vũ (`work/rgba/npc_quan_vu_v1.png`): 375 px viền tím hồng (sót từ lúc tách nền, quanh tay) được thay
  bằng màu điểm gần nhất — khi tay gập chúng bị lượng tử thành chấm tím `#5A2E8F` ở khuỷu.
- Kiểm tra (`npc/tools/check.py`, cả 9 NPC): 0 px ngoài bảng §6 (1x và @2x); cao 96 px ở idle#0; đáy y = 119 mọi
  frame; assemble "OK: không frame nào chạm mép ô hay có mảnh rời."; IoU Godot/Python ≥ 0,9998 (mọi frame), màu
  khớp (thứ tự z giống nhau). Soi phóng to khuỷu từng frame talk: không vệt tối, không hở, bàn tay / đồ cầm nguyên.
- Công cụ: `tools/overlay_cut.py` (vẽ đường cắt), `tools/zoom_arm.py` (phóng vùng tay), `tools/check.py`,
  `tools/preview.py` (→ `preview_npc_2x.png`: cột = NPC, hàng = idle#0, talk#0–3). Project Godot riêng: `npc/godot/`.
  Dựng lại 1 NPC: `export RIG_GODOT=<ROOT>/art/npc/godot`, `sh rig/run_py.sh npc_<tên> npc/work/py`,
  `sh rig/render.sh npc_<tên>`, `assemble.py npc_<tên> $RIG_GODOT/frames npc/sprites`.
