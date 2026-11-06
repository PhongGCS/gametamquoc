# GĐ2 — Hình ảnh đợt B (vùng 4 + vùng 5) — luật chung cho agent, 2026-11-06

**Mọi luật của `art/gd2/BRIEF_GD2A.md` vẫn giữ nguyên.** Đọc file đó trước, rồi đọc phần thay đổi dưới đây.
Luật trong BRIEF_GD2A gồm: nguồn chuẩn, credit qua gen.py `--key 2`, khoá render, quy ước giao, §10, ảnh duyệt, STATUS.

## Khác / thêm so với đợt A
- **Nguồn:** `docs/KICH_BAN_NHIEM_VU.md`, mục "Vùng 4 — Từ Châu, Hạ Phì" (cấp 60–90) và "Vùng 5 — Quan Độ, Hà Bắc" (cấp 90–120).
- **Học từ đợt A, dùng lại tool/spec:**
  - Quái người H: `art/gd2/quai_v3/`. Tinh anh và kỵ binh HR: `art/gd2/quai_v3b/`, `art/gd2/quai_v1b/`. Thú Q2: `art/gd2/quai_v3/` (`cho_san`).
  - Boss: `art/gd2/boss/`. NPC: `art/gd2/npc/`.
  - Map: `art/gd2/map_v2/`, `art/gd2/map_v3/` (bảng tên biome/prop trong notes.md). Icon/fx: `art/gd2/icon_vfx/`.
  - Đọc notes.md của nhánh tương ứng TRƯỚC khi làm.
- **Font chữ Hán CHỈ OFL:** `art/ui/fonts/lxgwwenkaitc/LXGWWenKaiTC-Medium.ttf` hoặc MaShanZheng.
  - CẤM font hệ thống macOS (STHeiti, PingFang, Songti…).
  - Chữ phồn thể. Không vẽ âm dương. Chữ trên cờ/biển vẽ bằng font, không để AI vẽ chữ (AI hay vẽ sai nét).
- **Màu độc** nay đã có trong STYLE_GUIDE §6 (hàng "Độc"): lõi #F0FFE0, chính #7EE07E, viền tím #5A2E8F.
- **Meshy nano chỉ nhận aspect** 1:1, 4:3, 3:4, 16:9, 9:16 (3:2 → lỗi 400).
- **Render:** được dùng render Python (`rig/run_py.sh`) làm bản giao nếu khoá Godot bận > 5 phút; ghi notes.
- **Meta:**
  - Ghi `art/gd2/<nhánh>/sprites_entries.json` (1 mục/file, như đợt A).
  - KHÔNG chạy `tools/merge_sprite_entries.py` và KHÔNG sửa sprites.json. Luồng chính gộp 1 lần sau mỗi vùng.
- **Tên file không đè file có sẵn:** trước khi chép vào `client/assets/sprites/`, kiểm tra tên chưa tồn tại. Nếu trùng thì đặt tên khác có tiền tố biome.
- **Chỉ ghi vào thư mục nhánh mình** `art/gd2/<nhánh>/` và `client/assets/sprites/`. Không ghi vào thư mục nhánh khác hoặc `art/buoc2/`, `art/mon/`…: copy tool sang nhánh rồi sửa.
- **Thứ tự vùng:**
  - Nhánh nào được giao vùng 4 thì CHỈ làm vùng 4.
  - Xong thì ghi `V4 XONG` + báo cáo ngắn rồi dừng.
  - Vùng 5 sẽ được giao sau, bằng tin nhắn hoặc agent mới.
- **Ngân sách theo nhánh** (gen.py `K2:gd2-<nhánh>`): exit 3 = hết → `CẦN QUYẾT:`, không tự vượt.
- **Tốc độ:**
  - Làm thẳng, không thử nhiều phương án.
  - Mỗi món tối đa 2 lần vẽ lại, quá thì ghi TỒN và làm món khác.
  - Không chờ bận (busy-wait). Không render lại cả bộ nhiều lần.

## Quy ước giao (nhắc lại)
- **Quái thường:** `mon_<mã>_<down|side|up>.png`, ô 128, sheet 768×640.
- **Tinh anh:** 1024×768, 6 hàng, hàng skill có 8 frame.
- **Kỵ binh HR:** ô 160×128, pivot (80,120).
- **Boss:** `boss_<mã>_<dir>.png`, ô 256, 2048×1536.
- **NPC:** `npc_<mã>_down.png`, 512×256 (idle 4 + talk 4).
- **fx:** `fx_mon_<tên>.png`, 1 hàng. fx không vuông phải ghi `cell`/`frames` trong sprites_entries.
- **Map:**
  - Terrain: `terrain_<biome>.png`, 512, liền mép.
  - Decal: 4 cái/biome, `decal_<biome>_<tên>.png`, 256.
  - Prop: `prop_<tên>.png`, pivot giữa chân cách đáy 8 px. Prop có `_anim` thì frame xếp ngang.
  - Thành có tường: bộ `prop_wall_<skin>.png` (ngang) + `prop_wall_<skin>_v.png` (dọc) + `prop_wall_<skin>_corner.png` + `prop_gate_<skin>.png`, giống bộ `guangzong`. Client chọn ảnh theo `wall_skin`.
  - Bảng tên biome/prop ghi trong notes.md như `art/gd2/map_v3/notes.md`.
- **Icon:** `icon_<mã>.png`, 64×64.
