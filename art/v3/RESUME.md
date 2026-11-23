# Quái 3D (v3) — trạng thái tạm dừng (2026-11-22)

User tạm dừng việc quái 3D giữa Phase A. Không có thay đổi nào trong `client/`, chưa commit gì. Không còn task Meshy nào đang chạy.

## Credit (Meshy KEY3)
- Pilot 1 (tướng v3): 59 · Pilot 2 (quái/boss/NPC): 260 · Phase A: 85 (bộ clip dùng chung 15 + Cung Thủ 35 + Phù Thủy 35).
- Phase A: 2,574 → **2,489**. Tổng từ đầu: 2,893 → 2,489 = 404. Chi tiết từng task: `work/manifest.tsv`, nhật ký gọi API: `work/meshy/tasks.log`.

## Đã xong
- Cấu trúc bền: script ở `art/v3/tools/`, dữ liệu nặng ở `art/v3/work/` (đã gitignore qua `art/*/work/`). GLB đã rig: `work/godot/glb/` (+ `hero/anims.glb` = thư viện clip của tướng v3, `clips_v3.glb` = 5 clip mua chung).
- Phân loại 149 quái: `art/v3/classify_149.tsv` (foot 57, named 55, cavalry 13, quadruped 11, other 13; vũ khí blade/spear/bow/brute/caster). Danh sách đợt 1 (60 quái người đầu tiên theo cấp 5→142): `art/v3/batch1_list.tsv`, ước tính còn ~1,960 credit (56 × 35).
- Model + rig đã trả tiền, chưa render bằng pipeline Phase A: `hua_chu`, `cung_thu_khan_vang` (cung), `khan_vang_phu_thuy` (pháp sư). Tham chiếu Muse chung (không cần mô tả tay) chạy tốt: `work/muse/`.
- Pipeline (chạy được): `muse_ref.py` → `mk_body.py` + `meshy.mjs post` → `flow.sh` (3D → rig) → `fit.py` (khớp tỉ lệ thân theo trục) → `jobgen.py` (mẫu vũ khí) → `run3d.sh render2` → `assemble.py` (1 tỉ lệ/sheet, lề ≥2 px, chân theo đường chân cũ, nâng riêng khung nằm) → `qa.py` (kích thước/bố cục, lề, khung rỗng, hướng mặt từ xương, bóng ±12%, ΔE) → `work/qa/<id>_contact.png`.
- Đã sửa theo review: mặt luôn thấy ở hướng nghiêng (kẹp yaw ±35°/+15°, cúi ≤25°) — QA đo 63 khung khan_vang không lỗi hướng; vũ khí không chui xuống đất; khung chết nằm được nâng lên đường chân.

## Đang dở (khan_vang render rồi, QA còn FAIL: bề rộng hướng lên −12.5%)
Ghi chú review cuối của lead — áp cho MẪU, không riêng khan_vang:
1. **Đâm thương**: clip Thrust_Slash đâm bằng tay TRÁI (tay không). Đã thêm (chưa chạy thử) retarget gương `"mirror": true` và chế độ hướng vũ khí theo hàng `weapon.aim = {"atk": "level"}` (thương nằm ngang về phía trước khung 3–5); kiếm `"arm"` (lưỡi nối đường vai→tay, thấy vệt chém); cung/gậy `"perp_up"` (cung giơ lên, vuông góc cẳng tay). Cần: đặt `mirror`/`aim` trong `jobgen.py` cho từng mẫu, kiểm tay nào giương cung trong Archery_Shot_1.
2. **Vũ khí quá mảnh**: cần làm dày ảnh vũ khí (viền tối 1 px ở độ phân giải gốc, phóng ×4 nearest) + `weapon.wscale` ~1.8 (đã có trong render2.gd), thương dài ~1.0 chiều cao nhân vật; mục tiêu cán 2–3 px + đầu rõ ở ô 128.
3. **Tóc gần đen**: lấy màu tóc từ vùng đầu sheet cũ (cụm tối nhất không phải viền) rồi kéo các điểm tối trong vòng đầu (vị trí xương Head/head_end có trong meta.json mỗi khung) về màu đó — làm trong assemble.py, không nâng đen toàn cục.
4. **Chết hướng xuống co thành cục**: đã thêm `proc_dir` + `pitch`/`roll`/`center` trong render2.gd; cần dựng hàng dead trong jobgen: down/up ngã nghiêng (roll ~90°, thân nằm ngang màn hình), side ngã ngửa (pitch), căn giữa.
5. **Bề rộng phải đạt bằng tỉ lệ dựng**: fit.py khớp idle ±3%, nhưng sheet co ~10% để vừa ô → bề rộng tuyệt đối hụt. Cần vòng kín: sau assemble đo tỉ lệ W thật mỗi hướng → chỉnh sx/sz → render lại (không nới ngưỡng QA).
Sau đó chạy lại khan_vang, rồi hua_chu, cung thủ, pháp sư; đưa contact sheet + GIF cho lead duyệt trước khi chi đợt 1.

## Tiếp tục
`cd art/v3/tools; python3.14 fit.py <id>; J=$(python3.14 jobgen.py <id>); bash run3d.sh render2 <id> $J; python3.14 assemble.py <id>; python3.14 qa.py <id>` (python = /opt/homebrew/bin/python3.14; Docker image hero-rig-render).
