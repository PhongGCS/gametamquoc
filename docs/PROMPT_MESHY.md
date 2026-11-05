# Prompt cho agent thiết kế ảnh — làm sprite bằng Meshy

> Dán toàn bộ file này cho agent / người làm ảnh. Gửi kèm 3 file: `STYLE_GUIDE.md`, `YEU_CAU_SPRITE.md`, `COT_TRUYEN.md`.

---

## PHẦN A — Nhiệm vụ của bạn (agent)

Bạn làm toàn bộ sprite 2D cho game mobile **Anh Hùng Tam Quốc** (Map 1: Trác Quận, năm 184, loạn Khăn Vàng).
Công cụ chính: **Meshy** để tạo model 3D, gắn khung xương và animation, sau đó **render ra sprite 2D** trong Blender.

Kết quả bàn giao phải **nhìn như hình vẽ tay 2D**: tô màu cel-shade 2 tông, viền nâu đậm, đúng `STYLE_GUIDE.md`.
Không được trông giống ảnh render 3D.

Quy tắc bắt buộc:

1. Đọc `STYLE_GUIDE.md` (style, bảng màu hex, tỉ lệ, viền, ánh sáng) và `YEU_CAU_SPRITE.md` (kích thước ô, pivot, số hàng và frame, tên file) trước khi làm.
2. **Làm ảnh chuẩn trước** (Mãnh Tướng, Sói Xám, mảnh nền). Gửi cho chủ dự án duyệt. **Chưa được duyệt thì chưa làm hàng loạt.**
3. Mọi prompt Meshy phải bắt đầu bằng **khối STYLE** ở phần B. Tạo concept bằng Text to Image trước, sau đó dùng **Image to 3D** từ concept đã duyệt. Cách này giữ hình đồng bộ hơn Text to 3D trực tiếp.
4. Ảnh đã duyệt thì dùng làm ảnh tham chiếu cho mọi lần tạo tiếp theo. Ghi lại model, seed và cấu hình đã dùng.
5. Ảnh 2D luôn tạo trên nền magenta `#FF00FF` rồi xoá nền (Phần G1). Bản đồ = ảnh nền liền + vật thể rời, không cần tileset (Phần G2).
6. Màu cuối cùng phải nằm trong bảng màu. Màu Meshy tạo ra bị lệch thì sửa texture, hoặc ép màu (palette map) ở bước render.

---

## PHẦN B — Khối STYLE (dán đầu mọi prompt Meshy)

**Text to Image (concept 2D):**
```
Chibi game character concept, Three Kingdoms ancient China Han dynasty 184 AD, 2.5 heads tall,
big head, big simple eyes, cel shaded 2-tone, thick dark brown outline, warm saturated colors,
light from top-left, full body, front view, A-pose, no text,
on a solid flat pure magenta #FF00FF background, no shadow, no gradient, no floor
```

**Text to 3D / Image to 3D (model):**
```
Stylized chibi low-poly game character, 2.5 heads tall, big head, short limbs, hand-painted flat colors,
simple shapes, clean silhouette, A-pose, ancient Chinese Han dynasty costume, game-ready
```

Nếu tool có ô negative prompt, dùng:
```
realistic, photorealistic, Japanese samurai armor, katana, modern clothes, extra limbs,
noisy texture, gradient background, text, watermark
```

> Meshy giới hạn độ dài prompt. Nếu quá dài, giữ khối STYLE ngắn ở trên và cắt bớt phần mô tả.

---

## PHẦN C — Prompt cho từng đối tượng (ghép sau khối STYLE)

### Nhân vật người chơi (humanoid → dùng Auto Rig của Meshy)

| Mã file | Prompt mô tả |
|---|---|
| `hero_chien_nam` | `young male warrior, dark red lamellar armor with bronze trim, red headband, brown leather belt, holding a long guandao glaive in right hand, sturdy build, determined face` |
| `hero_muu_nam` | `young male strategist, ivory white long robe with blue trim, scholar cloth hat, holding a feather fan, calm smart face, yellow talisman paper at belt` |
| `hero_cung_nam` | `young male archer, short green tunic, light brown leather armor, quiver of arrows on back, holding a large wooden bow, sharp eyes` |
| `hero_chien_nu` | `young female warrior, fitted dark red lamellar armor with bronze trim, high ponytail tied with red ribbon, holding a long spear, athletic, fierce eyes, modest full armor` |
| `hero_muu_nu` | `young female strategist, ivory white long hanfu dress with blue trim, high hair bun with jade hairpin, holding a feather fan, graceful calm face` |
| `hero_cung_nu` | `young female archer, fitted short green tunic, light brown leather armor, long braided hair, quiver on back, holding a wooden bow, agile, confident smile` |

> Nam và nữ trong cùng một hệ: **cùng màu hệ, cùng loại vũ khí**. Tạo nhân vật nữ sau khi nhân vật nam đã duyệt, và dùng ảnh nam làm ảnh tham chiếu để giữ đồng bộ.
> Trang phục kín đáo, phù hợp mọi lứa tuổi. Không gợi cảm hoá.

### NPC (humanoid, chỉ cần idle và talk)

| Mã file | Prompt mô tả |
|---|---|
| `npc_luu_bi` | `Liu Bei, kind noble man, jade green robe, small official hat, long earlobes, twin swords at waist` |
| `npc_truong_phi` | `Zhang Fei, burly fierce man, dark tanned skin, wild black tiger beard, black armor, snake spear` |
| `npc_quan_vu` | `Guan Yu, tall man, red face, very long black beard, green robe over armor, green dragon crescent blade` |
| `npc_tap_hoa` | `chubby old shopkeeper, apron, holding an abacus, friendly smile` |
| `npc_tho_ren` | `muscular blacksmith, bare arms, leather apron, holding a hammer` |
| `npc_ma_phu` | `horse keeper, short brown tunic, holding a horse whip` |
| `npc_thu_kho` | `warehouse clerk, grey official robe, ring of keys` |
| `npc_thuong_nhan` | `wealthy merchant, purple brocade robe, merchant hat, holding a coin pouch` |
| `npc_bang_hoi` | `military officer, red and black armor, holding a command flag` |

### Quái vật

| Mã file | Prompt mô tả | Rig |
|---|---|---|
| `mon_son_tac` | `mountain bandit, ragged grey-brown clothes, dull red face mask, short axe, hunched` | Auto Rig humanoid |
| `mon_khan_vang` | `Yellow Turban rebel peasant soldier, yellow headscarf, rough brown tunic, bamboo spear, thin, angry` | Auto Rig humanoid |
| `boss_trinh_vien_chi` | `huge Yellow Turban general boss, brass-bronze heavy armor, ochre yellow cape, giant spiked mace, glowing red eyes, very wide shoulders, intimidating` | Auto Rig humanoid, scale 2× |
| `mon_tho_rung` | `chubby round brown wild rabbit, cream belly, cute but mischievous` | **Không phải humanoid** → xem Phần D |
| `mon_soi_xam` | `lean grey wolf, light grey belly, yellow eyes, snarling` | **Không phải humanoid** → xem Phần D |

### Thú cưỡi (vẽ yên trống, không có người ngồi)

| Mã file | Prompt mô tả |
|---|---|
| `mount_ngua_nau` | `chibi brown war horse, short legs, big head, plain leather saddle, no rider` |
| `mount_ngua_o` | `chibi black war horse with blue sheen, silver-trimmed saddle, no rider` |
| `mount_xich_tho` | `chibi legendary red hare horse, bright red coat, flame-like orange-yellow mane and tail, golden saddle, no rider` |

### Điểm khai thác và đạo cụ (Text to 3D tĩnh, không rig)

`node_quang_sat` grey rock with dark iron veins · `node_quang_dong` rock with orange copper veins ·
`node_cay` small pine tree (+ bản stump đã chặt) · `node_thao_duoc` herb bush with purple flowers ·
**Node quý** (có hào quang nhẹ, mỗi cái thêm bản "đã cạn"): `node_cay_co_thu` huge ancient gnarled tree, mossy twisted trunk, faint green glow ·
`node_mach_ngoc` cracked rock wall with glowing emerald jade crystals · `node_huyen_thiet` black meteorite rock with purple glowing cracks ·
`node_linh_chi` cluster of glossy red-brown lingzhi mushrooms on a rotten stump, tiny golden fireflies ·
Tileset: Han dynasty house with grey-blue tiled roof, blacksmith forge with chimney, yellow canvas army tent,
yellow flag, campfire, well, paper lantern, wooden spiked fence, peach blossom tree.

> **Hiệu ứng skill (VFX), icon và UI không làm bằng Meshy.** Vẽ 2D trực tiếp (hoặc AI 2D) theo bảng màu VFX
> trong STYLE_GUIDE §6. Icon có thể render từ model 3D (góc 3/4, cùng shader) để đồng bộ.

---

## PHẦN D — Animation

**Humanoid** (hero, NPC, Sơn Tặc, Khăn Vàng, boss): dùng **Meshy Auto Rigging**, sau đó chọn animation trong thư viện của Meshy.
Thiếu động tác nào thì lấy từ Mixamo hoặc tự key trong Blender:

| Hàng sprite | Động tác gợi ý |
|---|---|
| idle | Idle / Breathing |
| walk | Run (chibi chạy trông đẹp hơn đi bộ) |
| attack | Sword Slash / Spear Thrust / Bow Shoot / Spell Cast (theo vũ khí) |
| cast | Spell Cast / Power Up |
| hurt | Hit Reaction |
| die | Death |
| gather | Mining / Pickaxe |
| ride_idle, ride_walk | Sitting / Riding (chỉnh tư thế ngồi khớp **điểm yên ngựa**) |
| talk (NPC) | Talking / Gesture |

**Thỏ, sói, ngựa** (4 chân): Auto Rig humanoid của Meshy không dùng được cho thú 4 chân.
Rig trong Blender (Rigify, mẫu quadruped) rồi key các động tác idle, walk, attack, hurt, die bằng tay.
Chibi nên động tác cần to, rõ.

---

## PHẦN E — Render 3D thành sprite 2D trong Blender (bắt buộc để ra đúng style)

1. **Import** GLB/FBX từ Meshy. Scale sao cho người cao **96 px** trong ô 128 (boss 200 px trong ô 256). Chân đặt ở gốc toạ độ.
2. **Camera:** **Orthographic**, nghiêng xuống **35–40°**. Cố định Ortho Scale cho mọi nhân vật để tỉ lệ đồng bộ.
3. **Render 3 hướng** bằng cách xoay model, giữ nguyên camera:
   - `down` = mặt hướng camera
   - `up` = quay lưng 180°
   - `side` = quay sang phải 90°
4. **Ánh sáng:** 1 Sun light từ **trên-trái**, không dùng HDRI.
5. **Shader toon:** Shader to RGB, rồi Color Ramp **Constant** 2 bậc (sáng / tối). Thêm highlight nhỏ cho kim loại.
   Bóng: lấy màu nền, xoay hue khoảng 15° về tím/đỏ và giảm sáng 25% (STYLE_GUIDE §5).
6. **Viền:** Inverted Hull (Solidify + flip normals, vật liệu màu `#2A1A12`), hoặc Freestyle. Độ dày tương đương **3 px ở 128**.
7. **Tắt** bóng đổ xuống đất, ambient occlusion, bloom, motion blur. Film → **Transparent**.
8. **Render ở 2× (ô 256)**, sau đó thu nhỏ về 128 bằng Lanczos. Giữ cả bản @2x.
9. Chạy **10 fps** (attack và cast 12 fps). Lấy đúng số frame theo bảng trong `YEU_CAU_SPRITE.md`. Frame trúng đòn của attack là **frame 4**.
10. **Ghép sprite sheet:** mỗi hàng là một animation, theo đúng thứ tự trong `YEU_CAU_SPRITE.md`. Pivot ở giữa cạnh dưới ô, **cách đáy 8 px**. Tên file `<mã>_<down|up|side>.png`.
11. **Kiểm tra màu:** đối chiếu với bảng màu STYLE_GUIDE §6. Lệch thì sửa texture rồi render lại.

---

## PHẦN F — Bàn giao

- Thư mục `sprites/`: các file PNG sheet và bản `@2x`
- Thư mục `source/`: file `.blend`, GLB/FBX gốc từ Meshy, prompt và seed đã dùng
- File `notes.md` gồm:
  - số frame thực tế của từng hàng (nếu khác bảng trong `YEU_CAU_SPRITE.md`)
  - toạ độ **điểm yên** của từng con ngựa
  - Ortho Scale của camera
- Đánh dấu đủ checklist ở STYLE_GUIDE §10 cho từng file
- Thứ tự giao: ảnh chuẩn → 3 hero → quái và boss → NPC → ngựa → điểm khai thác → tileset (VFX, icon, UI làm 2D riêng)

---

## PHẦN G — Nếu tạo ảnh 2D trực tiếp (nano-banana / text-to-image), không qua 3D

### G1. Nền và xoá nền

- Trong prompt, **không yêu cầu nền trong suốt**. Model không làm được, sẽ trả nền trắng hoặc xám.
- Yêu cầu **nền một màu phẳng, màu magenta `#FF00FF`**. Thêm vào cuối prompt:
  `on a solid flat pure magenta #FF00FF background, no shadow, no gradient, no floor`
- **Không dùng nền trắng hoặc xám**, vì trùng với áo trắng ngà của Quân Sư, lông bạc của sói và màu đá.
  Magenta không có trong bảng màu game nên tách nền sạch.
- **Bước xoá nền (bắt buộc):**
  1. Tách nền: dùng chức năng Remove Background có sẵn, hoặc chroma key màu `#FF00FF` (dung sai thấp).
  2. Xoá viền ám hồng (de-fringe hay defringe 1–2 px).
  3. Kiểm tra mép: phải là viền nâu `#2A1A12` liền mạch, không còn chấm hồng, xám hay trắng.
  4. Cắt sát nhân vật, đặt vào ô đúng kích thước. Pivot ở giữa chân, cách đáy 8 px.
- Lập trình sẽ có công cụ tự động xoá nền magenta và đóng sheet. Nếu bạn giao ảnh có nền magenta sạch, phần này có thể để lập trình xử lý.

### G2. Bản đồ — texture nền lặp + decal + vật thể (KHÔNG cần tileset, KHÔNG vẽ ảnh nền liền)

Map 1 rộng **9600×7200 px** cho game online đông người. Game tự ghép nền từ texture lặp, nên **không vẽ một ảnh nền liền** (xem `YEU_CAU_SPRITE.md` mục 8).

- **Texture nền `terrain_<loại>.png`** (512×512, **liền mép**): grass, forest, hill, mine, camp, town, road, water.
  Prompt nên có: `seamless tileable top-down ground texture, flat even lighting, low contrast, no objects, no shadows, hand-painted cel style`.
  Sau khi tạo, kiểm tra bằng cách ghép thử 2×2 ô. Nếu thấy đường nối thì sửa mép (offset ảnh nửa ô rồi tô lại phần giữa), hoặc tạo lại.
  Texture nền dùng nano-banana thường là đủ, không cần bản pro.
- **Decal `decal_<tên>.png`** (256×256, nền trong suốt): hoa dại, mảng cỏ, vết bùn, đá sỏi, lá rụng, tro bếp. Tạo trên nền magenta rồi xoá nền như G1.
- **Vật thể** (nhà, cây, lều, vách đá, đèn lồng...): mỗi vật tạo riêng một ảnh trên nền magenta, rồi xoá nền như G1.
  Tất cả cùng góc nhìn 3/4, nguồn sáng từ trên-trái.
- **Bố cục:** `docs/map_layout_<map_id>.png` (5 map, mỗi map 4800×3600) và `docs/map_layout_world.png` xuất thẳng từ server. Dùng để biết vùng nào cần texture và vật thể gì, **không phải vẽ lại**.
- Ảnh map liền và mẩu nền ở Bước 1 **vẫn dùng làm mẫu màu và không khí** cho texture.

### G3. Chọn model (tiết kiệm credit)

| Dùng **nano-banana-pro** (chất lượng cao) | Dùng model thường (rẻ) |
|---|---|
| 3 ảnh chuẩn (style anchor) | Thử nghiệm, phác ý tưởng, chỉnh prompt |
| 6 hero nam và nữ (frame tư thế chính) | Icon vật phẩm, icon nguyên liệu thường (nguyên liệu quý `huyet_ngoc`, `huyen_thiet`, `ngoc_bich` nên dùng nano-banana-pro) |
| Boss Trình Viễn Chí | Điểm khai thác, vật trang trí nhỏ |
| Lưu Bị, Quan Vũ, Trương Phi | NPC phụ, quái thường (khi đã có ảnh tham chiếu tốt) |
| Logo, ảnh nền bản đồ | Các frame trung gian đã có tư thế chính làm tham chiếu |

Thử prompt trên model rẻ trước. Khi bố cục và tư thế đã ổn mới chạy bản cuối bằng nano-banana-pro, dùng ảnh chuẩn làm tham chiếu.

### G4. Animation khi làm 2D bằng AI

AI 2D rất khó giữ nhân vật giống nhau qua từng frame. Có 2 cách làm:

- **(Khuyên dùng)** Tạo 1 ảnh nhân vật chuẩn bằng AI, rồi **tách bộ phận** (đầu, thân, tay, chân, vũ khí) và làm chuyển động trong **Spine / DragonBones / Godot Skeleton2D**. Cách này đồng bộ tuyệt đối và nhẹ.
- Hoặc tạo từng frame bằng AI, **luôn kèm ảnh chuẩn làm tham chiếu**. Sau đó ép màu về bảng màu và sửa tay các frame bị lệch.
  Mỗi animation phải xem chạy lặp thử trước khi giao.
