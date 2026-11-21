# Protocol — Anh Hùng Tam Quốc (server Rust ⇄ client Godot 4)

Transport: **WebSocket**, text frames, mỗi frame là **1 JSON object** có field `"t"` (type).
Server: `ws://HOST:7777/` (env `PORT`, mặc định 7777). Server-authoritative, tick 20Hz, snapshot 10Hz.
Đơn vị toạ độ: pixel thế giới, gốc (0,0) góc trên-trái, trục y hướng xuống. Thời gian: ms.

## 1. Data definitions (server gửi trong `welcome.defs`, client KHÔNG hardcode)

```jsonc
"defs": {
  "classes": { "chien": {"name":"Mãnh Tướng","desc":"..."}, "muu": {...}, "cung": {...} },
  "items": {
    "<item_id>": {
      "name": "Đại Đao Sắt",
      "kind": "weapon|armor|helmet|boots|ring|neck|cape|gloves|belt|jade|mount|material|consumable|quest",
      "cls": "chien" | null,          // giới hạn hệ, null = mọi hệ
      "lv": 1,                        // cấp yêu cầu
      "stack": 1,                     // >1 = xếp chồng được
      "price": 150,                   // giá mua ở shop (bán lại = price/4)
      "stats": {"atk":15,"def":0,"hp":0,"mp":0,"crit":0,"spd":0},  // spd = % tốc chạy
      "heal_hp": 0, "heal_mp": 0,     // consumable
      "desc": "...",
      "color": "#rrggbb",             // màu hiển thị placeholder theo độ hiếm
      "tier": 0,                      // phẩm hình 1..6 (Bố Y…Thiên Tướng, KE_HOACH_TRANG_BI §1.2); 0 = đồ cũ / tân thủ
      "wtype": "",                    // vũ khí sinh theo bậc: dao|thuong|quat|truong|cung|no
      "icon": "", "icon_alt": ""      // mã ảnh icon trong assets/sprites (vd icon_boots_cung_p2, weapon_dao_p3) + icon dự phòng
    }
  },
  "skills": {
    "<skill_id>": {
      "name":"Hỏa Kế","cls":"muu","unlock":1,"mp":20,"cd":6000,"range":260,
      "kind":"melee|single|aoe_self|aoe_target|buff|heal|dash",
      "radius":110,"mult":1.8,"basic":false,"desc":"...","color":"#ff7a2a",
      // suy ra từ các trường trên (docs/AUTO_BATTLE.md): 
      "skill_id":"m_1","icon":"skill_m_1","type":"basic|active","damage_type":"physical|magic|none",
      "mana_cost":20,"cooldown":6000,"cast_time":0,"target_type":"enemy|area|self_area|self",
      "animation":"atk|cast","effect_id":"m_1","unlock_level":1
    }
  },
  "monsters": { "<mon_id>": {"name":"Sói Xám","lv":3,"hp":140,"boss":false,"color":"#8a8a8a","size":1.0} },
  "npcs":   [ {"id":"luu_bi","name":"Lưu Bị","title":"Nhiệm vụ","x":2290,"y":1740,"color":"#2e8b57","services":["quest"],
               "line":"...","map":"trac_quan"} ],
                // services ⊂ quest|shop|forge|storage|market|guild|mount; `map` = bản đồ NPC đứng (toạ độ thuộc map đó).
                // Client chỉ vẽ NPC có map == bản đồ hiện tại; server chỉ cho tương tác NPC khi cùng map.
  "quests": { "<quest_id>": {"name":"...","npc":"luu_bi","desc":"...","kind":"talk|kill|gather|craft|collect|reach|defend|escort|duel|choose",
               // Sử Ký (0 / "" với nhiệm vụ cũ chưa có trong TSV): "year":190,"event":"e190_03","qtype":"chinh_su|than_binh|da_su",
               // "map":"<map có thật>","map_raw":"<mã trong TSV, có thể là map mới / biến thể map@x>","scene":false,"faction":null,"codex":"sk_190"|null
               "target":"soi_xam","count":8,"lv":1,"repeat":false,
               "rewards":{"exp":250,"gold":0,"items":[["giay_vai",1]]}} },
  "recipes": [ {"id":"r_ao_giap_da","out":"ao_giap_da","qty":1,"gold":100,"need":[["da_thu",8]],"lv":1} ],
  "shops":   { "tap_hoa": ["binh_hp","binh_mp",...], "ma_phu": ["ngua_nau"] },
  "nodes_kinds": { "quang_sat": {"name":"Mỏ Sắt","item":"quang_sat","color":"#7d8590"} },
  "craft": { "families":[{"id":"sat","name":"Sắt","premium":"bac","tiers":["quang_sat","nl_sat_2",...]}], "premium":[...],
             "merge":[[3,50],[4,70],[5,100]], "qualities":["Trắng","Xanh","Cam","Hoàn Mỹ"], "quality_colors":[...],
             "grades":["","Nhất phẩm",...], "stones":["da_ngu_hop","da_ngu_hop_cao","da_ngu_hop_tk"], "refine_rates":[100,75,50],
             "affixes":[["atk_pct","Tấn công","%"], ...] },
  // Ô đồ (bag/equip/storage/market): {"item","qty","plus"} + đồ chế có phẩm chất: "q" (0..3), "g" (cấp phẩm), "aff" [[mã, giá trị]], "el" (ngũ hành 1..5), "sock" [id Bảo Thạch | ""]
  "enhance": { "max":10, "rates":[100,95,90,80,70,60,50,40,30,20], "stone":"da_cuong_hoa", "stone_high":"da_cuong_hoa_cao", "high_from":5,  // plus>=high_from dùng stone_high
              
               "gold":[50,200,450,800,1250,1800,2450,3200,4050,5000], "pct_per_plus":8 },
  "guild": { "create_lv":5, "create_gold":1000, "max_lv":5, "exp":[0,1000,3000,7000,15000], "buff_pct":2 },
  "market_tax_pct": 5,
  "exp_table": [0, 100, 260, ...]      // exp_table[lv] = exp cần để lên lv+1
}
```

## 2. Bản đồ (`welcome.map`, `map_change.map`) và chỉ mục thế giới (`welcome.maps`)

Thế giới gồm **5 bản đồ**, mỗi bản đồ có hệ toạ độ riêng (4800×3600), nối nhau bằng **cổng ở mép map**:

```
                       [doi_bac  Đồi Bắc  lv5]
                                │ cổng N ↔ cổng S
[trai_khan_vang lv8–12] ─ W ↔ E ─ [trac_quan Thành Trác Quận] ─ E ↔ W ─ [rung_dong Rừng Đông lv1–3]
                                │ cổng S ↔ cổng N
                       [mo_da_nam Mỏ Đá Nam lv3–5]
```

Client chỉ giữ **bản đồ hiện tại**. `welcome.map` = bản đồ người chơi đang đứng; đi qua cổng thì nhận `map_change` với bản đồ mới.

```jsonc
"map": {
  "id":"trac_quan","name":"Thành Trác Quận","w":4800,"h":3600,
  "spawn":[2400,1850],                      // town: điểm hồi sinh / đăng nhập; map khác: điểm tới từ thành
  "safe":[x,y,w,h],                         // vùng an toàn (chỉ thành Trác Quận; map khác = [0,0,0,0])
  "lv_range":[1,1],                         // cấp quái thấp nhất / cao nhất trong map
  "camps":[ {"mon":"tho_rung","x":560,"y":450,"r":200,"n":4} ],  // bãi quái (docs/SPAWN_ZONE.md); r = 0: boss / tinh anh đứng một mình
  "zones":[ {"name":"Rừng Thưa","rect":[x,y,w,h],"ground":"forest|hill|mine|camp|town|grass",
             "poly":[[x,y],...]} ],         // `poly` (tuỳ chọn) = viền hữu cơ, `rect` = khung bao. Vùng SAU đè vùng TRƯỚC.
  "walls":[ [x,y,w,h], ... ],               // chướng ngại — client vẽ, server chặn
  "wall_kinds":[ "town_wall|house|cliff|fence|rock", ... ],   // cùng thứ tự với walls (gợi ý cách vẽ)
  "deco": [ {"k":"tree|rock|tent|fire|flag|well|lantern","x":..,"y":..} ],
  "nodes":[ {"id":1,"kind":"quang_sat","x":..,"y":..} ],     // id đánh lại từ 1 trong mỗi map
  "roads":[ {"k":"street|main|branch|trail","w":256|160|96,"pts":[[x,y],...]} ],  // polyline + bề rộng thật (px)
  "water":[ {"k":"river","w":200,"pts":[[x,y],...]} ],     // suối: server chặn đi qua, trừ trong `bridges`
  "bridges":[ [x,y,w,h], ... ],
  // (hero-pathfinding, thêm — client cũ bỏ qua được) hình va chạm theo CHÂN vật, server dùng để chặn:
  "obstacles":[ ["tree", ["c", x, y, r]], ["house_1", ["b", x, y, w, h]], ["rock", ["p", x0,y0, x1,y1, ...]], ... ],
  //   kind = wall_kind / deco kind / "npc"; c = tròn, b = hộp, p = đa giác. Bảng: server/assets/collision.json
  "nav": {"cell":32, "w":150, "h":113, "rle":"150x3x2g…", "cost":{"g":12,"r":10,"b":10}},
  //   lưới điều hướng, RLE theo hàng: <số lần><ký tự>, ký tự: g đất · r đường · b cầu (đi được) · x vật cản/mép · w nước · f cấm
  //   client dùng để A* (chạm-để-đi); server vẫn kiểm va chạm từng bước (docs/PATHFINDING.md)
  "portals":[ {"id":"to_rung_dong","rect":[x,y,w,h],"to":"rung_dong","to_pos":[230,1800],"label":"Rừng Đông"} ]
    // cổng: đứng trong `rect` (còn sống) → server chuyển sang map `to`, đặt ở `to_pos` (toạ độ của map đích,
    // trên đường, cách mép ~230px — ngoài cổng của map đích). Client vẽ cổng sáng + biển tên `label`.
}
```

`welcome.maps` — chỉ mục cho bản đồ thế giới (gửi 1 lần):
```jsonc
"maps":[ {"id":"trac_quan","name":"Thành Trác Quận","lv_range":[1,1],
          "gx":1,"gy":1,                   // ô trong lưới chữ thập (cột, hàng)
          "links":["doi_bac","mo_da_nam","rung_dong","trai_khan_vang"],   // map nối tới bằng cổng
          "ground":"town"}, ... ]           // nền chủ đạo (tô màu ô)
```

Bố cục trực quan: `docs/map_layout_<map_id>.svg` / `.png` cho từng map (có cổng + tên map đích) và
`docs/map_layout_world.svg` / `.png` (5 map nối nhau) — sinh bằng `tamquoc-server --dump-layout docs`.

## 3. Client → Server

| t | Fields | Ghi chú |
|---|---|---|
| `acc_login` | `user, pass, enter?` | Đăng nhập **tài khoản** (account.rs). Chưa có → tạo tài khoản (mật khẩu ≥ 6). Nhân vật cũ (tạo bằng `login`) cùng tên, chưa thuộc tài khoản nào → tài khoản nhận về nếu đúng mật khẩu nhân vật đó. Đúng → `chars`. Có `enter` (tên nhân vật) → vào thẳng nhân vật đó (`welcome`; client dùng khi tự kết nối lại). |
| `acc_token` | `token, enter?` | **Ghi nhớ đăng nhập**: như `acc_login` nhưng bằng mã phiên (nhận qua `session`) thay cho mật khẩu. Mã sai / hết hạn / tài khoản đã đổi mật khẩu → `err {code:"token"}` (client xoá mã, về ô nhập mật khẩu). |
| `char_create` | `name, cls, gender, hs?, hc?` | Sau `acc_login`: tạo nhân vật (tối đa 4/tài khoản; tên toàn server không trùng). `hs` = kiểu tóc (gear_draw.gd `HAIR_STYLES`), `hc` = màu tóc 0–5. Xong → `chars` mới. |
| `char_enter` | `name` | Sau `acc_login`: vào game bằng nhân vật thuộc tài khoản → `welcome`. |
| `login` | `name, pass, cls?, gender?` | Kiểu cũ (probe/bot): đăng nhập theo tên nhân vật. Tên chưa có → tạo nhân vật mới với `cls` và `gender` (`"nam"`/`"nu"`, mặc định `"nam"`). Có rồi → kiểm tra mật khẩu. Nhân vật thuộc tài khoản → `err` (phải dùng `acc_login`). |
| `input` | `dx, dy` | Vector joystick, đã normalize hoặc 0. Gửi khi thay đổi. Chạm-để-đi cũng chỉ gửi `input` (hướng tới waypoint kế tiếp) — server trượt dọc vật cản, không tin toạ độ client. |
| `cast` | `skill, target?` (entity id), `x?, y?`, `req?` | Dùng kỹ năng. Không có target → server tự chọn quái gần nhất trong tầm (**không bao giờ** chọn người chơi). `target` là người chơi → chỉ hợp lệ khi cả hai bật PK đã hiệu lực và không ở vùng an toàn (không thì `pvp_off` / `safe_zone`, không tự đổi mục tiêu). `target` là quái còn sống cùng bản sao nhưng ngoài tầm (`range+40`) → từ chối `range`. Có `req` (số bất kỳ) → server trả `cast_res` thay cho `toast`. Tối đa 8 lệnh `cast`/giây/người (thừa → `rate`). Bị từ chối thì **không** trừ nội lực, **không** tính hồi chiêu. |
| `skill_bar_set` | `order?, auto?, mode?` | Cấu hình thanh kỹ năng: `order` = hoán vị đủ 4 kỹ năng (không phải đòn thường) của hệ, `auto` = `{skill_id: bool}`, `mode` ∈ `nearest|lowest_hp|keep|in_range`. Sai → bỏ qua + `toast`. Lưu theo nhân vật, trả lại trong `me.skill_bar`. |
| `use` | `slot` | Dùng item ở túi (consumable) hoặc mặc trang bị / chọn thú cưỡi. |
| `unequip` | `slot` | slot ∈ armor/helmet/boots/ring/mount/neck/cape/gloves/belt/jade. `weapon` bị từ chối (toast) — vũ khí không bao giờ trống, chỉ đổi bằng `use` một vũ khí khác (đổi chỗ với ô túi); save thiếu vũ khí → server trao `kiem_go` khi vào game |
| `drop` | `slot, qty` | Huỷ item |
| `pk_toggle` | `on` (bool; thiếu → đảo trạng thái) | Bật/tắt cờ PK. Bật: cần cấp ≥ 10, hiệu lực sau 5 s. Tắt: chỉ khi đã 30 s không gây/nhận sát thương PvP. Trả `pk_res` + `toast`. |
| `ride` | — | Bật/tắt cưỡi thú (cần đã trang bị mount, không trong combat 3s) |
| `respawn` | — | Hồi sinh ở quảng trường thành Trác Quận khi chết (đang ở map khác → kèm `map_change`) |
| `gather` | `node` | Bắt đầu khai thác node (đứng ≤ 80px). Di chuyển sẽ huỷ. |
| `npc` | `npc` | Mở NPC (≤ 160px, cùng map với NPC). Server trả `npc_open`. Đồng thời tiến độ nhiệm vụ `talk`. |
| `quest_accept` | `quest` | |
| `quest_turnin` | `quest` | |
| `quest_abandon` | `quest` | |
| `quest_choose` | `quest, pick` | Sử Ký `kind=choose`: `pick` = chỉ số đáp án (0-based) trong `defs.su_ky.choices[target].options`. Server trả `quest_choose_res`. |
| `codex_list` | | Sử Ký: xin mục lục. Server trả `codex_list`. |
| `codex_page` | `id` | Sử Ký: xin nội dung trang `sk_<năm>` (chỉ trang đã mở). Server trả `codex_page` (chưa mở → `toast`). |
| `shop_buy` | `shop, item, qty` | |
| `shop_sell` | `slot, qty` | Bán cho NPC (phải đứng gần NPC có shop) |
| `craft` | `recipe` | Tại NPC forge |
| `enhance` | `slot`, `luck`?, `insure`? | `slot` là index túi (số) hoặc tên ô trang bị (string); `luck` dùng Đá May Mắn (+15 %), `insure` dùng Bảo Hiểm (từ +6 thất bại không tụt). Tại NPC forge |
| `merge` | `item`, `n` | Hợp thành `n` (3/4/5) viên nguyên liệu sơ cấp cùng loại cùng cấp → 1 viên cấp trên (50/70/100 %). Tại NPC forge (docs/CHE_TAO.md) |
| `refine` | `from` (`bag`\|`equip`), `slot`, `reroll` | Nâng phẩm chất đồ chế bằng đá Ngũ Hợp; `reroll: true` = luyện lại cấp phẩm + dòng phụ. Tại NPC forge | `lock`: [chỉ số dòng] khoá khi luyện lại (mỗi dòng 1 Ngọc Huyền Minh)
| `socket` | `from`, `slot` | Đục lỗ khảm tiếp theo (Đục cấp 4/5/6), tối đa 3. Tại NPC forge |
| `gem` | `from`, `slot`, `idx`, `gem` | Khảm Bảo Thạch vào lỗ `idx` (ngọc cũ vỡ). Tại NPC forge |
| `skill_up` | `skill` | Dùng 1 điểm kỹ năng |
| `storage_put` | `slot, qty` | Túi → kho (tại NPC storage) |
| `storage_take` | `slot, qty` | Kho → túi |
| `market_list` | `slot, qty, price` | Đăng bán (tại NPC market). Tối đa 10 tin/người |
| `market_buy` | `id` | |
| `market_cancel` | `id` | |
| `market_query` | `kind?, q?` | Trả về `market` |
| `guild_create` | `name` | Tại NPC guild |
| `guild_apply` | `name` | Xin vào bang |
| `guild_accept` | `name` | (bang chủ/phó) duyệt người xin |
| `guild_reject` | `name` | |
| `guild_leave` | — | Bang chủ rời = giải tán nếu còn 1 người, ngược lại chuyển cho người góp nhiều nhất |
| `guild_kick` | `name` | |
| `guild_promote` | `name` | member ↔ officer |
| `guild_donate` | `gold` | Góp vàng → exp bang + cống hiến |
| `guild_query` | — | Trả `guild_info` + `guild_list` |
| `chat` | `ch` (`world`/`guild`/`near`/`pm`), `text`, [`to`] | ≤ 120 ký tự, tối đa 1 tin / 1,5s. `near` (Gần): chỉ người cùng bản sao (map+kênh) trong bán kính AOI. `pm` (nhắn riêng): `to` = tên người nhận, không phân biệt hoa/thường, mọi map/kênh; offline/không có → toast "Người chơi không trực tuyến"; tự nhắn mình bị từ chối. Chỉ người đang online, không lưu tin. |
| `channel_list` | — | Trả `channels` (của map hiện tại) |
| `channel_switch` | `ch` (số kênh, từ 1) | Đổi kênh **trong map hiện tại**. Không được khi đang chiến đấu / đã chết / kênh đầy. Giữ nguyên vị trí. |
| `ping` | `c` | Server trả `pong` với cùng `c` |

## 4. Server → Client

### `welcome`
`{t:"welcome", id:<my entity id>, defs:{...}, map:{...bản đồ hiện tại}, maps:[...chỉ mục]}` rồi ngay sau đó là `me` và `channels`.

### `map_change` — sang bản đồ khác (đi vào cổng, hoặc hồi sinh khi đang ở ngoài thành)
`{t:"map_change", map:{...như welcome.map}, x, y, ch}` — `x, y` = vị trí mới (toạ độ map mới), `ch` = kênh ở map mới.
Client: tối màn hình, hiện tên map, **xoá mọi entity / node / vật thể**, dựng lại nền, minimap, tường, giới hạn camera,
đặt vị trí dự đoán = (x, y), rồi sáng lại. Ngay sau đó server gửi `channels`, và luồng `ent`/`snap` tiếp tục
từ đầu (server quên mọi entity client đã biết → gửi lại `ent` cho mọi thứ trong tầm nhìn mới, kể cả chính mình).
Sau khi đổi map, cổng bị bỏ qua 1,5s (không bị dội ngược).

### `channels` — kênh (mỗi (map, kênh) là một bản sao: quái, node, fx riêng; tài khoản, bang, chợ, chat thế giới dùng chung)
`{t:"channels", cur:<kênh hiện tại, từ 1>, map:"<map id>", list:[{id, count, cap}]}` — gửi khi login, khi đổi kênh,
khi đổi map và khi `channel_list`. `list` liệt kê mọi số kênh đang dùng ở bất kỳ map nào; `count` = số người ở
(map hiện tại, kênh đó) — 0 nếu bản sao chưa mở (vào là mở). `cap` (env `CHANNEL_CAP`, mặc định 150) tính **mỗi bản sao**.
- Đăng nhập: vào kênh ít người nhất còn chỗ của map đang đứng; đầy hết thì mở số kênh mới.
- Qua cổng: **giữ nguyên số kênh** (bản sao của map đích mở khi cần). Bản sao đó đầy → vào kênh khác của map đích + `toast` báo.
- Đổi kênh (`channel_switch`) chỉ trong map hiện tại; server gửi trước 1 `snap` có `gone` = mọi entity của kênh cũ.

### `chars` — danh sách nhân vật của tài khoản (sau `acc_login` / `char_create`)
`{t:"chars", acc:"Tên tài khoản", max:4, chars:[{name, cls, gender, lv, map:"Tên bản đồ", gear}]}` — `gear` cùng định dạng `ent.gear`
để màn chọn vẽ nhân vật đang mặc đồ hiện tại. Danh sách rỗng → client mở thẳng màn tạo nhân vật.

### `session` — mã phiên ghi nhớ đăng nhập (sau `acc_login` / `acc_token` đúng, gửi trước `chars` / `welcome`)
`{t:"session", token:"<acc_key>.<hết hạn unix giây>.<hmac hex>"}` — HMAC-SHA256 bằng khoá máy chủ `DATA_DIR/session.key`
(tạo lần đầu; xoá file = đăng xuất mọi máy), ký kèm pass_hash nên đổi mật khẩu là mã cũ mất hiệu lực. Hạn 30 ngày, gia hạn mỗi
lần đăng nhập. Client lưu trong `user://login.cfg` (nếu bật "Ghi nhớ đăng nhập"), lần sau gửi `acc_token`; không lưu mật khẩu.

### `err`
`{t:"err", msg:"Sai mật khẩu"}` (login lỗi → client ở lại màn login / màn chọn nhân vật).

### `me` — trạng thái người chơi, tối đa 5 lần/giây
Hai dạng:
- **Đầy đủ** (khi túi đồ / trang bị / nhiệm vụ / kỹ năng / bang... đổi): như dưới.
- **Một phần** `{t:"me", partial:true, lv, exp, exp_next, gold, hp, mhp, mp, mmp, stats, power, sp, cds, riding, buffs, dead, gathering, pk, x, y, ch, map}`
  (khi chỉ máu / nội lực / exp / hồi chiêu đổi) → client **gộp** các khoá vào `me` hiện có.
```jsonc
{t:"me", id, name, cls, gender, lv, exp, exp_next, gold, hp, mhp, mp, mmp,
 stats:{atk,def,crit,spd,hp,mp}, power:1234,       // power = Lực chiến
 sp: 2,                                             // điểm kỹ năng
 skills:{ "<skill_id>": lv },                       // chỉ các skill của hệ; lv 0 = chưa mở
 cds:{ "<skill_id>": ms_remaining },                // cả lúc vào game: hồi chiêu còn chạy khi thoát được lưu lại
 skill_bar:{ order:["c_1","c_2","c_3","c_4"], auto:{"c_1":true,...}, mode:"nearest" },  // chỉ ở `me` đầy đủ
 bag:[ null | {item:"dao_sat", qty:1, plus:0}, ... ],      // 30 ô
 equip:{ weapon:null|{item,plus}, armor, helmet, boots, ring, mount, neck, cape, gloves, belt, jade },  // luôn đủ 11 khoá
 riding:false,
 storage:[ null | {item,qty,plus} ... ],                   // 40 ô
 quests:{ active:[ {id, prog, done:bool} ], done:[ "q1", ... ] },
 guild: null | "Tên bang",
 buffs:[ {skill, ms} ],
 dead:false, gathering: null | {node, ms, total},
 pk:{ on, active, ready_ms, lock_ms, pts, red, killed_by:null|"Tên" },  // PK: cờ, đếm ngược bật, khoá tắt (giao tranh), điểm PK, đỏ tên, ai hạ mình (xoá khi hồi sinh)
 x, y,                                              // số nguyên, toạ độ trong map hiện tại
 ch: 1,                                             // kênh hiện tại (trong map hiện tại)
 map: "trac_quan" }                                 // id map đang đứng
```

### `ent` + `snap` — 10Hz, tối đa 80 entity gần nhất trong bán kính 1100px (luôn gồm chính mình)

Thông tin **tĩnh** và **động** gửi riêng; chỉ gửi phần **đã đổi** so với lần trước gửi cho client đó.

`ent` — thông tin tĩnh, gửi khi entity mới vào tầm nhìn hoặc thông tin tĩnh đổi (lên cấp, đổi bang, lên/xuống ngựa).
Luôn đến **trước** `snap` cùng tick.
```jsonc
{t:"ent", e:[
  {id, k:"p", n:"Tên", lv, c:"chien|muu|cung", s:"nam|nu", m:null|"ngua_nau", g:null|"Tên bang", pk:false, red:false},   // pk = cờ PK đang hiệu lực (tên cam), red = đỏ tên
  //   [gear]: {w:"dao_p3", a:3, h:3, c:0, r:"#4AA3FF"} — trang bị nhìn thấy: w = <loại vũ khí>_p<phẩm>, a/h/c = phẩm giáp/mũ/áo choàng,
  //   r = độ hiếm cao nhất (chỉ Hiếm/Sử thi/Huyền thoại). Chỉ ghi khoá khác 0; KHÔNG có `gear` = hình gốc (đồ cũ) → client xoá gear cũ.
  //   s: {h,a,b,g,l,c,n,j} = phẩm từng ô (trang bị v2, luôn có, {} = chưa mặc gì), hs = kiểu tóc, hc = màu tóc 0–5 (gear.rs look()).
  //   Đổi đồ → gửi lại `ent` (thông tin tĩnh đổi).
  {id, k:"m", n:"Sói Xám", lv, mt:"soi_xam"}
]}
```

`snap` — thông tin động dạng mảng, chỉ entity có thay đổi:
```jsonc
{t:"snap", ts:<server ms>,
 e:[ [id, x, y, hp, mhp, "a", f, "d"], ... ],   // x,y số nguyên; a: idle|walk|atk|cast|dead|gather|hurt; f: 1|-1; d: down|up|side
 gone:[ id, ... ],                               // rời tầm nhìn / chết quá 1,5s → client xoá
 nodes:[ [node_id, 0|1] ] }                      // 2 lần/giây (không phải snap nào cũng có); 1 = còn khai thác
```
Entity **không** có trong `e` = không đổi, client giữ nguyên trạng thái cũ. Không có gì đổi thì có thể không gửi `snap`
(mỗi giây vẫn gửi ít nhất 1 cái). Id quái = `1000000 + bản sao×100000 + chỉ số` (bản sao = chỉ số (map, kênh) nội bộ
của server; id quái là duy nhất trên toàn server). `snap.nodes` dùng id node của map hiện tại.

### `fx` — sự kiện hiệu ứng (broadcast cho người gần)
```jsonc
{t:"fx", k:"dmg",   id:<target>, v:123, crit:false, heal:false}
{t:"fx", k:"skill", src:<id>, skill:"m_1", x, y, tid:<target id|null>}
{t:"fx", k:"lvup",  id}
{t:"fx", k:"miss",  id}
```

### Khác
| t | Fields |
|---|---|
| `toast` | `msg, kind:"info|good|bad"` — thông báo nổi |
| `cast_res` | Trả lời `cast` có `req`: `{req, skill, ok:true, cd:<ms hồi chiêu>, mp:<nội lực còn>}` hoặc `{req, skill, ok:false, reason, msg, ms}` — `reason` ∈ `unknown|dead|locked|cooldown|mp|no_target|range|rate|pvp_off|safe_zone`; `ms` = hồi chiêu còn lại khi `cooldown`. |
| `pk_res` | Trả lời `pk_toggle`: `{ok, on, msg, ms, reason?}` — `reason` ∈ `level` (cấp < 10) `|combat` (đang giao tranh, `ms` = còn khoá); ok khi bật → `ms` = đếm ngược 5 s |
| `loot` | `items:[[item_id, qty]], gold` — vật phẩm nhặt được |
| `npc_open` | `npc` — mở bảng NPC |
| `market` | `listings:[ {id, seller, item:{item,qty,plus}, price} ], mine:[...]` |
| `guild_info` | `info`: `null` hoặc `{name, leader, lv, exp, exp_next, notice, members:[{name, rank:"leader|officer|member", contrib, online, lv}], applicants:[name]}` |
| `guild_list` | `list:[{name, lv, members, leader}]` |
| `chat` | `ch, from, text`, [`eid`], [`to`] | `eid` (id thực thể người nói) có ở `world`/`near` → client vẽ bong bóng chat trên đầu nhân vật nếu đang thấy. `pm`: gửi cho người nhận và gửi lại (echo) cho người gửi, có `to`. Client cũ bỏ qua trường lạ. |
| `pong` | `c` |
| `quest_story` | `quest, npc, name, text, portrait, lines:[{speaker, name, text, portrait}]` — khi trả nhiệm vụ: lời `done` của `npc` + hội thoại nhiều người (Sử Ký). `portrait` = mã người nói → `portrait_<mã>.png`. Gửi khi `text` hoặc `lines` không rỗng. |
| `codex_unlock` | `id, year, title` — vừa mở trang Sử Ký (trả nhiệm vụ có `codex`) |
| `codex_list` | `pages:[{id, year, title, open}]` |
| `codex_page` | `id, year, title, text` — `text` là markdown của `codex/<năm>.md` (bỏ dòng tiêu đề) |
| `quest_choose_res` | `quest, ok, explain?` — sai thì có `explain` (1 câu giải thích), chọn lại được |
| `quest_escort` | `quest, state:"run|done|fail|stop"`; khi `run`/`done` thêm `who, x, y, hp, max, to:[x,y]` — đoàn hộ tống (4 lần/giây, chỉ gửi người hộ tống; không phải entity trong `snap`, client tự vẽ) |

## 5. Quy tắc chính (server)

- Tốc chạy cơ bản 200 px/s × (1 + spd%/100), cưỡi ngựa cộng thêm % của mount.
- Combat: đánh/bị đánh → `in_combat` 4s → tự xuống ngựa, không lên ngựa được.
- Sát thương = `atk*mult*(1+0.12*(skill_lv-1))*rand(0.9..1.1) - def*0.6`, tối thiểu 1, chí mạng ×1.8.
- Chết: mất 2% exp hiện tại, nút hồi sinh → về quảng trường thành Trác Quận (`spawn` của map `trac_quan`) đầy máu.
- PK (pk.rs): chỉ hai người **cùng** bật cờ PK (đã qua 5 s) mới gây sát thương cho nhau (đòn thường, kỹ năng, AOE), sát thương PvP ×60%;
  toàn bộ map `trac_quan` + vùng an toàn = không PvP. Bang hội không ảnh hưởng. Hạ người không đỏ tên → +1 điểm PK; ≥ 3 điểm = đỏ tên;
  giảm 1 điểm / 10 phút online. Chết bởi người chơi: mất 2% exp cấp hiện tại (không tụt cấp, không rơi đồ); đỏ tên chết (bởi bất kỳ gì): 5%.
  Thông báo "X đã hạ gục Y" ở kênh Gần quanh nạn nhân + toast cho hai bên. Cờ + điểm PK lưu trong save nhân vật.
- Hồi phục ngoài combat: 2% máu/s, 3% nội lực/s.
- Vùng an toàn (chỉ trong thành Trác Quận): quái không vào, không bị tấn công.
- Cổng: đứng trong `portal.rect` (không chết, hết hồi cổng 1,5s) → `map_change`. Quái đang đuổi theo thì bỏ về.
- Mọi NPC đứng trong thành Trác Quận → các thao tác cần đứng cạnh NPC (shop, lò rèn, kho, chợ, lập bang...) chỉ làm được ở đó.
  Bang hội, chợ, chat thế giới vẫn là dữ liệu chung của toàn server.
- Item rơi tự động vào túi (`loot`); túi đầy → `toast` báo mất.
- Lưu: `data/players/<name>.json` (gồm `map` + `x, y` + `map_ver`), `data/guilds.json`, `data/market.json` — lưu rải đều trong mỗi 30s và khi thoát.
  `map_ver` khác bản hiện tại (hiện là 3 — tách 5 map), map không tồn tại hoặc vị trí bị chặn → đưa về quảng trường thành.
- Quy mô: mỗi bản sao (map, kênh) có lưới không gian 400px riêng cho tầm nhìn / aggro / AoE; quái cách mọi người chơi > 1500px
  trong bản sao thì "ngủ" (không chạy AI); bản sao không có ai thì không chạy AI, không gửi gì.

## 5b. Sử Ký (server/content/su_ky, server/src/su_ky.rs)

`welcome.defs.su_ky`:
```
{ "points":  { "pt_…": {"map","map_raw","x","y","r","desc"} },          // reach / defend
  "escorts": { "esc_…": {"who","map","map_raw","from":[x,y],"to":[x,y],"note"} },
  "choices": { "ch_…": {"question","options":["…"]} },                  // không có đáp án
  "codex":   [ {"id":"sk_184","year":184,"title":"…"} ] }
```
`me` (đầy đủ) có thêm `codex: ["sk_184", …]` — các trang đã mở.

Loại nhiệm vụ mới (tiến độ vẫn ở `me.quests.active[].prog`):
- `reach`: vào bán kính `r` của điểm `target` trên đúng map → xong.
- `defend`: đứng trong bán kính `r`, `prog` = số giây đã giữ (`count` giây). Rời xa hơn 2.5·r → `prog` về 0. Mỗi 12 s sinh 2 quái đánh vào (quái riêng của người chơi).
- `escort`: tới gần `from` (≤ 200px) để bắt đầu; đoàn đi theo đường tới `to` khi người chơi ở gần (≤ 320px), mỗi 15 s có 2 quái phục kích, quái sát đoàn làm mất máu. Hết máu / rời map / chết → thất bại (`quest_escort state=fail`), quay lại `from` để làm lại.
- `duel`: như `kill` số lượng 1 (boss/tướng).
- `choose`: gửi `quest_choose`.
- `scene=1` + kiểu `kill` / `duel` / `collect` — **bản sao cảnh** (mỗi người một bản; chưa có tổ đội):
  - Vào: ra ngoài khu an toàn trên đúng `map` của nhiệm vụ đang nhận (tự động), hoặc client gửi `{"t":"scene_enter","quest":"<id>"}` khi đang ở `map` đó. Server chuyển người chơi sang một instance riêng dựng từ map gốc (không có quái thường, không nằm trong danh sách `channels`, không đổi kênh được), gửi `map_change` (cùng map, `ch` = kênh cũ) rồi `{"t":"scene","state":"enter","quest","name","map","lv"}`. Quái nhiệm vụ sinh riêng quanh người chơi, cấp = cấp người chơi.
  - Chết trong cảnh: `respawn` hồi sinh ngay tại chỗ vào cảnh, `prog` về 0 (làm lại).
  - Ra: nhiệm vụ xong (`result":"done"`), hủy nhiệm vụ hoặc client gửi `{"t":"scene_leave"}` (`"result":"leave"`) → về đúng map / kênh / toạ độ trước khi vào: `map_change` + `channels` rồi `{"t":"scene","state":"leave","quest","result"}`. Thoát game trong cảnh → lưu ở chỗ cũ.
  - Client: khi `scene enter` hiện tên cảnh + nút "Rời cảnh" (gửi `scene_leave`); ẩn khi `scene leave`.
- Kiểu khác có `scene=1` (talk / reach / defend / escort…) và quái mới chưa có bãi trên map thường: quái riêng cho người nhận (chỉ người đó đánh được) trên map chung, quanh người chơi; xoá khi xong / hủy / rời kênh.

## 6. Sprite override (client)

Nếu có `res://assets/sprites/<code>_<dir>.png` (hero: `hero_<cls>_<nam|nu>_<dir>.png`) (xem `docs/YEU_CAU_SPRITE.md`), client dùng sprite sheet thật
(hàng × frame theo bảng trong tài liệu). Không có thì vẽ placeholder procedural. Texture nền, decal, VFX `fx_*`, icon `skill_*`
và manifest `sprites.json`: xem `client/assets/sprites/README.md`.
