# GĐ2 — Hình ảnh đợt A (vùng 1 bổ sung + vùng 2 + vùng 3) — luật chung cho agent, 2026-11-06

## Nguồn chuẩn (đọc trước, đọc phần liên quan nhánh mình)
- `docs/KICH_BAN_NHIEM_VU.md` (vùng, cấp, quái, NPC, mô tả), `docs/KE_HOACH_GD2.md` §2 (họ rig H/HR/Q/Q2/S/B, kiểu đánh), §5.
- `docs/YEU_CAU_SPRITE.md`, `docs/STYLE_GUIDE.md` (§3 tỉ lệ, §6 bảng màu, §10 kiểm tra), `docs/PROMPT_MESHY.md`.
- Pipeline GĐ1 đã chạy được (đọc notes.md trước khi làm, dùng lại tool/spec):
  - quái thú: `art/mon/` + `art/rig/specs/mon_tho_rung.py` (Q), `mon_soi_xam.py` (Q2); người: `art/mon_human/` + `rig/specs/mon_son_tac.py`, `mon_khan_vang.py` (H);
  - boss: `art/boss/` (ô 256, hàng skill); ngựa: `art/mount/` (mount_ngua_nau / ngua_o / xich_tho, ô 160×128, `saddle`); hero rig `rig/specs/hero_*.py`;
  - NPC: `art/npc/` + `rig/specs/npc_*.py`, `npc_common.py`, `rig/run_npc.sh`;
  - map: `art/map/` (terrain/decal: `art/tools/make_seamless.py`, `proc_terrain.py`, `make_decals.py`), prop: `art/props_zones/`, `art/tools/make_wall_corner.py`;
  - icon: `art/icons/` (make_icons.py, check_icons.py); VFX: `art/vfx/` (vẽ bằng script).
  - Ảnh gốc GĐ1 bị xoá khỏi đĩa: lấy lại từ `art/gear/work/meshy_archive/` (tasks.json: id → prompt) nếu cần làm ref. KHÔNG xoá kho này.
- Client chỉ được ĐỌC để khớp quy ước (vd `client/scripts/sprite_sheet.gd`, `entity_view.gd` MON_ROWS); KHÔNG sửa .gd/.rs, KHÔNG sửa docs (trừ: luồng chính sửa CHECKLIST mục H).

## Credit (bắt buộc)
- CHỈ qua `cd art && uv run -q --python 3.12 python gear/tools/gen.py gd2-<nhánh> <out.png> --key 2 --prompt-file <TUYỆT ĐỐI> --model nano-banana|nano-banana-pro --aspect .. --ref <TUYỆT ĐỐI> ...` (sổ ghi `K2:gd2-<nhánh>`). Giá: nano 3, pro 9.
- exit 3 = hết ngân sách nhánh → `CẦN QUYẾT:` xin luồng chính, không tự vượt; exit 4 = hết credit → dừng; exit 5 = 429 → chờ 30–60 s.
- Ưu tiên RẺ: nano cho phác/prop/texture/icon; pro chỉ cho sheet nhân vật 3 hướng. Tinh anh = rig quái thường cùng vùng + đổi màu + phụ kiện (mũ, áo choàng, cờ lưng) — có thể 0 credit hoặc 1 nano; kỵ binh HR = rig ngựa mount_* + rig người; NPC phụ = đổi màu NPC có sẵn; texture/decal/VFX/icon đơn giản = script (0 credit) nếu được.
- Vẽ lại tối đa 2 lần / ảnh, quá thì ghi TỒN.

## Render Godot — KHOÁ TOÀN CỤC
- Mọi lượt Godot: `RIG_GODOT=<thư mục godot riêng của nhánh> sh art/gd2/tools/render_locked.sh <code>` (thay cho `rig/render.sh`). Không 2 nhánh render cùng lúc.
- exit 9 (chờ khoá > 15 phút) hoặc render > 5 phút → dùng render Python (`rig/run_py.sh` → frames_py), ghi notes.
- KHÔNG viết vòng chờ tự `pgrep` (từng tự khớp chính nó → treo). Chạy nền thì chờ bằng file kết quả / log.
- Không sửa file chung `art/rig/*`, `art/tools/*` (copy vào nhánh nếu cần sửa). RIG_SPECS riêng nhánh được.

## Quy ước giao (client đọc theo quy ước này)
- Quái thường + tinh anh: `mon_<mã>_<down|side|up>.png`, ô 128×128, pivot (64,120) (đáy chân y=119); hàng: idle 4 · walk 6 · attack 6 · hurt 2 · die 6 (như GĐ1: sheet 6 cột × 5 hàng = 768×640).
  Tinh anh thêm hàng 6 "skill" 8 frame (sheet rộng 8 cột = 1024 × 768; hàng 1–5 giữ số frame cũ, ô thừa trong suốt). Vẽ cùng cỡ ô 128, game tự phóng 1,2× → chừa khoảng trống, không chạm mép.
- Boss: `boss_<mã>_<dir>.png`, ô 256×256, 5 hàng + hàng skill 8 frame (như boss_trinh_vien_chi: 2048×1536).
- Rắn S: rig mới, 3 hướng, cùng bố cục hàng; side vẽ hướng PHẢI.
- Kỵ binh HR: ô 160×128, pivot (80,120); người ngồi liền ngựa trong 1 sheet (cùng 5 hàng; tinh anh + hàng skill).
- NPC: `npc_<mã>_down.png`, ô 128, idle 4 + talk 4 (như npc_luu_bi_down 512×256).
- Đạn/chiêu quái: `fx_mon_<tên>.png`, 1 hàng 12 fps, cùng kiểu fx_* có sẵn (vd fx_arrow 64×16, fx_phu_chu 256×64). Vòng báo trước phép vùng KHÔNG cần.
- Map: `terrain_<biome>.png` 512 liền mép · `decal_<biome>_<tên>.png` 256 trong suốt (3–4 mẫu/biome) · `prop_<tên>.png` pivot giữa chân cách đáy 8 px (nhỏ 128, cây/nhà 256, công trình 384–512); prop có animation thêm `prop_<tên>_anim.png` (frame xếp ngang như prop_flag_anim 1024×256 = 4×256).
- Icon: `icon_<mã>.png` 64×64, không khung độ hiếm.
- Prop nhìn thẳng top-down 3/4 (không isometric); chữ Hán phồn thể (漢).
- **Mục sprites_entries bắt buộc cho sheet khác mặc định** (client `sprite_sheet.gd`: `rows_for` đọc `rows` trong sprites.json, `cell_size` đọc `cell`; mặc định mon_* = MON_ROWS 5 hàng, boss_* = BOSS_ROWS có skill):
  - tinh anh mon_*: `{"cell":[128,128],"pivot":[64,120],"rows":{"idle":[0,4],"walk":[1,6],"atk":[2,6],"hurt":[3,2],"dead":[4,6],"skill":[5,8]}}` (key mỗi hướng: `mon_<mã>_down` …);
  - kỵ binh HR: thêm `"cell":[160,128],"pivot":[80,120]` (+ `rows` có skill nếu tinh anh); rắn S / Q / Q2 / H thường: `{"cell":[128,128],"pivot":[64,120]}`.
- Chỉ chép bản 1x vào `client/assets/sprites/`. KHÔNG sửa sprites.json — ghi `sprites_entries.json` trong nhánh (1 mục/file, theo mẫu mục cùng loại đang có trong sprites.json; nếu loại đó chưa có mục thì ghi tối thiểu `{"cell":[w,h],"pivot":[x,y]}`), nhánh tổng hợp gộp.

## Kiểm tra trước khi chép (§10)
0 màu ngoài §6 (1x) · 0 mảnh rời · không chạm mép · đáy chân đúng pivot · side quay phải · 3 hướng cùng thiết kế (ảnh side chỉ lấy ref side; ref chính diện kéo side về chính diện) · terrain đặt 2×2 không thấy mép · IoU Godot/Python ≥ 0,998 khi dùng rig.

## Ảnh duyệt (bắt buộc)
- Quái/boss: 3 hướng × vài hàng, cạnh hero P1 (`hero_chien_nam_p1_*` + `hair_chien_nam_*`) để so cỡ; GIF từng hàng.
- NPC: idle + talk cạnh hero. Map: mẫu 2×2 terrain + decal + prop đặt thử.
- `notes.md` trong nhánh (cách làm, credit thật theo sổ, số đo, tồn, AD cần xem).

## GIAO TIẾP (luồng chính giám sát MỖI PHÚT; kẹt / lặp vòng → bị dừng và chạy lại)
`art/gd2/<nhánh>/STATUS.md` — APPEND 1 dòng mỗi bước, và ≥ mỗi 3 phút khi chạy dài, NỘI DUNG PHẢI ĐỔI (tiến độ cụ thể, vd "render 4/14"; không lặp y hệt):
`HH:MM | <món> | <bước> | <kết quả / số đo> | tiếp: <việc tiếp>`
- `CREDIT: <lý do> <số>` trước mỗi lần gọi Meshy; sau khi có ảnh: 1 dòng tự đánh giá (đúng thiết kế / hướng / tư thế?).
- `CẦN QUYẾT: <vấn đề> — đề xuất: ...` khi lệch quy ước / cần duyệt / cần thêm credit; làm món khác trong lúc chờ.
- Tin nhắn luồng chính đến sau mỗi lượt gọi tool: đọc, làm ngay, ghi `ĐÃ NHẬN: ...`.
- Xong mỗi món: `GIAO <tên file…>`. Xong nhánh: dòng `XONG` + báo cáo ngắn (bảng xong/tồn, credit thật, file mới, AD cần xem, đường dẫn ảnh duyệt).
