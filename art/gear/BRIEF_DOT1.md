# Quy tắc chung cho agent — hoàn thiện trang bị đợt 1 (P1–P4), 2026-11-06

Nguồn: `docs/KE_HOACH_TRANG_BI.md`, `docs/STYLE_GUIDE.md` (§6 bảng màu, §10 kiểm tra), `art/gear/notes.md` (M0 + quy tắc màu + cỡ mũ).
KHÔNG làm P5/P6 hay Giai đoạn 2.

## Credit (bắt buộc)
- Chỉ gọi Meshy qua `uv run -q --python 3.12 python gear/tools/gen.py <agent> <out.png> --key 2 --prompt-file <TUYỆT ĐỐI> --model nano-banana|nano-banana-pro --aspect .. --ref <TUYỆT ĐỐI> ...` (chạy từ `art/`).
  `<agent>` = tên nhánh (gen.py tự thêm tiền tố `K2:`). Giá cố định: nano 3, pro 9.
- exit 3 = vượt ngân sách nhánh → dừng tạo ảnh; exit 4 = hết credit → dừng ngay, không thử lại; exit 5 = 429 hàng chờ đầy (0 credit) → chờ 30–60 s rồi gọi lại.
- Không gọi `tools/meshy-image.mjs` trực tiếp.

## Thư mục
- Chỉ ghi vào thư mục nhánh `art/gear/<nhánh>/...` (copy tool/spec cần sửa vào đó). Được đọc mọi thứ.
- KHÔNG sửa file chung: `art/gear/tools/*`, `art/gear/specs/*`, `art/rig/*` (đã có sẵn khoá tuỳ chọn `fig_h`, `feet_y`, `crop_full` trong rig_build — dùng chúng).
- RIG_GODOT riêng: `art/gear/<nhánh>/godot` (copy `art/rig/godot/project.godot` + `render.gd`).
- KHÔNG đụng: `client/assets/sprites/sprites.json`, `client/assets/sprites/hand_anchor.json`, `docs/*` (CHECKLIST), `art/gear/work/meshy_archive`. Luồng chính gộp.
- Không commit.

## Render Godot
- Docker image `hero-rig-render`. Nếu một lượt `rig/render.sh` chạy quá 5 phút thì coi là treo: KHÔNG chờ, KHÔNG dừng container (không có quyền) —
  dùng render Python (`rig/run_py.sh` sinh `frames_py`) cho biến thể đó, assemble từ `frames_py`, ghi rõ trong notes.
- Chạy nhiều render cùng lúc dễ treo: trong nhánh chạy các lượt render TUẦN TỰ.

## Quy trình giáp (mẫu: M0 `art/gear/` + nhánh B `art/gear/B/<hệ>/` + D `art/gear/D/<hero>/`)
Mỗi hero × phẩm × 3 hướng:
1. Ảnh gốc: phác nano hướng down (3) → pro 3 hướng (27). ref1 = ảnh rig gốc hero đúng hướng
   (`art/buoc2/source/raw/<hero>_<dir>_rig_v*.png` theo `src` của spec), ref2 = bản phác (hoặc ảnh pro của giới kia cùng phẩm làm tham chiếu
   thiết kế — khi đó có thể bỏ phác). Giữ đúng tư thế/khung/tay không/chân hở/mặt/tóc như prompt rig gốc (`art/buoc2/source/prompts/`).
2. Căn khung (prep), chỉnh tông (`tone.py` bản copy: dải chất liệu theo phẩm + màu nhận diện hệ ở viền: chien đỏ, muu lam/trắng, cung xanh lá/nâu),
   tách mũ/mặt (`split_helm` bản copy; thu mũ side 92% / up 85% cho mũ cứng P2–P4 nếu mũ to; up không rộng hơn vai), lớp tóc dùng chung
   `hair_<hero>_<dir>` đã có (đừng xuất lại).
3. Spec biến thể (face/full/hair/mask a/b + bản xem trước cầm vũ khí cùng phẩm), `crop_full: True`, `fig_h`/`feet_y` theo ảnh rig gốc.
4. Lớp bằng hiệu ảnh, fg, kiểm tra: 0 màu ngoài §6 (1x và @2x), không chạm mép, không mảnh rời, đáy idle y=119, IoU Godot/Python ≥ 0,998,
   ghép lại khớp, chồng cũ/mới (thân lệch tâm ≤ ~2 px).
5. Tên file client: `hero_<hệ>_<giới>_p<n>_<dir>.png`, `helm_<hệ>_p<n>_<dir>.png` (nam) / `helm_<hệ>_p<n>_nu_<dir>.png` (nữ),
   `hero_<hệ>_<giới>_p<n>_fg_<dir>.png`. Chỉ chép bản 1x vào `client/assets/sprites/`.
6. Ảnh duyệt trong thư mục nhánh: `preview_<hero>_p<n>.png` (như preview_p3_chien_nam), `preview_overlay_<hero>_p<n>.png`, GIF.
7. `notes.md` + `sprites_entries.json` (mục cho luồng chính gộp, theo mẫu các mục p1/p3 trong sprites.json).

## Chủ đề phẩm (KE_HOACH_TRANG_BI §1.2)
- P2 Bì Giáp: giáp da thuộc, đinh đồng; nâu đỏ, đồng. Mũ: mũ da / khăn da có đinh đồng.
- P3 Thiết Giáp: giáp vảy sắt, mũ trụ sắt; xám thép SÁNG lạnh (tone exponent 0.45 như chien_nam P3), viền màu hệ.
- P4 Tinh Cương: giáp lá thép bóng, viền đồng; thép sáng, đồng. Mũ trụ thép bóng viền đồng.

## Báo cáo cuối (ngắn)
Xong/chưa từng món, credit theo sổ, số liệu kiểm tra, vấn đề cần AD xem, đường dẫn ảnh duyệt.
