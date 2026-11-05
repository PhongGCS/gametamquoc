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
      "kind": "weapon|armor|helmet|boots|ring|mount|material|consumable|quest",
      "cls": "chien" | null,          // giới hạn hệ, null = mọi hệ
      "lv": 1,                        // cấp yêu cầu
      "stack": 1,                     // >1 = xếp chồng được
      "price": 150,                   // giá mua ở shop (bán lại = price/4)
      "stats": {"atk":15,"def":0,"hp":0,"mp":0,"crit":0,"spd":0},  // spd = % tốc chạy
      "heal_hp": 0, "heal_mp": 0,     // consumable
      "desc": "...",
      "color": "#rrggbb"              // màu hiển thị placeholder theo độ hiếm
    }
  },
  "skills": {
    "<skill_id>": {
      "name":"Hỏa Kế","cls":"muu","unlock":1,"mp":20,"cd":6000,"range":260,
      "kind":"melee|single|aoe_self|aoe_target|buff|heal|dash",
      "radius":110,"mult":1.8,"basic":false,"desc":"...","color":"#ff7a2a"
    }
  },
  "monsters": { "<mon_id>": {"name":"Sói Xám","lv":3,"hp":140,"boss":false,"color":"#8a8a8a","size":1.0} },
  "npcs":   [ {"id":"luu_bi","name":"Lưu Bị","title":"Nhiệm vụ","x":1600,"y":1180,"color":"#2e8b57","services":["quest"]} ],
                // services ⊂ quest|shop|forge|storage|market|guild|mount
  "quests": { "<quest_id>": {"name":"...","npc":"luu_bi","desc":"...","kind":"talk|kill|gather|craft|collect",
               "target":"soi_xam","count":8,"lv":1,"repeat":false,
               "rewards":{"exp":250,"gold":0,"items":[["giay_vai",1]]}} },
  "recipes": [ {"id":"r_ao_giap_da","out":"ao_giap_da","qty":1,"gold":100,"need":[["da_thu",8]],"lv":1} ],
  "shops":   { "tap_hoa": ["binh_hp","binh_mp",...], "ma_phu": ["ngua_nau"] },
  "nodes_kinds": { "quang_sat": {"name":"Mỏ Sắt","item":"quang_sat","color":"#7d8590"} },
  "enhance": { "max":10, "rates":[100,95,90,80,70,60,50,40,30,20], "stone":"da_cuong_hoa", "stone_high":"da_cuong_hoa_cao", "high_from":5,  // plus>=high_from dùng stone_high
              
               "gold":[50,200,450,800,1250,1800,2450,3200,4050,5000], "pct_per_plus":8 },
  "guild": { "create_lv":5, "create_gold":1000, "max_lv":5, "exp":[0,1000,3000,7000,15000], "buff_pct":2 },
  "market_tax_pct": 5,
  "exp_table": [0, 100, 260, ...]      // exp_table[lv] = exp cần để lên lv+1
}
```

## 2. Map (`welcome.map`)

```jsonc
"map": {
  "id":"trac_quan","name":"Trác Quận","w":9600,"h":7200,
  "spawn":[4800,3650],
  "safe":[x,y,w,h],                         // vùng an toàn (thành 2200×1600 ở giữa)
  "zones":[ {"name":"Rừng Đông","rect":[x,y,w,h],"ground":"forest|hill|mine|camp|town|grass"} ],  // không phủ = grass
  "walls":[ [x,y,w,h], ... ],               // chướng ngại — client vẽ, server chặn
  "wall_kinds":[ "town_wall|house|cliff|fence|rock", ... ],   // cùng thứ tự với walls (gợi ý cách vẽ)
  "deco": [ {"k":"tree|rock|tent|fire|flag|well|lantern","x":..,"y":..} ],
  "nodes":[ {"id":1,"kind":"quang_sat","x":..,"y":..} ],
  "roads":[ {"k":"street|main|branch|trail","w":256|160|96,"pts":[[x,y],...]} ],  // polyline + bề rộng thật (px)
  "water":[ {"k":"river","w":200,"pts":[[x,y],...]} ],     // suối: server chặn đi qua, trừ trong `bridges`
  "bridges":[ [x,y,w,h], ... ]
}
```

Bố cục trực quan: `docs/map_layout.svg` / `.png` — sinh bằng `tamquoc-server --dump-layout docs/map_layout.svg`.

## 3. Client → Server

| t | Fields | Ghi chú |
|---|---|---|
| `login` | `name, pass, cls?, gender?` | Tên chưa có → tạo nhân vật mới với `cls` và `gender` (`"nam"`/`"nu"`, mặc định `"nam"`). Có rồi → kiểm tra mật khẩu. |
| `input` | `dx, dy` | Vector joystick, đã normalize hoặc 0. Gửi khi thay đổi. |
| `cast` | `skill, target?` (entity id), `x?, y?` | Dùng kỹ năng. Không có target → server tự chọn quái gần nhất trong tầm. |
| `use` | `slot` | Dùng item ở túi (consumable) hoặc mặc trang bị / chọn thú cưỡi. |
| `unequip` | `slot` | slot ∈ weapon/armor/helmet/boots/ring/mount |
| `drop` | `slot, qty` | Huỷ item |
| `ride` | — | Bật/tắt cưỡi thú (cần đã trang bị mount, không trong combat 3s) |
| `respawn` | — | Hồi sinh ở thành khi chết |
| `gather` | `node` | Bắt đầu khai thác node (đứng ≤ 80px). Di chuyển sẽ huỷ. |
| `npc` | `npc` | Mở NPC (≤ 160px). Server trả `npc_open`. Đồng thời tiến độ nhiệm vụ `talk`. |
| `quest_accept` | `quest` | |
| `quest_turnin` | `quest` | |
| `quest_abandon` | `quest` | |
| `shop_buy` | `shop, item, qty` | |
| `shop_sell` | `slot, qty` | Bán cho NPC (phải đứng gần NPC có shop) |
| `craft` | `recipe` | Tại NPC forge |
| `enhance` | `slot` | `slot` là index túi (số) hoặc tên ô trang bị (string). Tại NPC forge |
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
| `chat` | `ch` (`world`/`guild`), `text` | ≤ 120 ký tự, tối đa 1 tin / 1,5s |
| `channel_list` | — | Trả `channels` |
| `channel_switch` | `ch` (số kênh, từ 1) | Không được khi đang chiến đấu / đã chết / kênh đầy. Giữ nguyên vị trí. |
| `ping` | `c` | Server trả `pong` với cùng `c` |

## 4. Server → Client

### `welcome`
`{t:"welcome", id:<my entity id>, defs:{...}, map:{...}}` rồi ngay sau đó là `me` và `channels`.

### `channels` — kênh (mỗi kênh là một bản sao của map: quái, node, fx riêng; tài khoản, bang, chợ, chat thế giới dùng chung)
`{t:"channels", cur:<kênh hiện tại, từ 1>, list:[{id, count, cap}]}` — gửi khi login, khi đổi kênh và khi `channel_list`.
Server vào kênh ít người nhất còn chỗ; mọi kênh đầy (env `CHANNEL_CAP`, mặc định 150) thì mở kênh mới.
Khi đổi kênh, server gửi trước 1 `snap` có `gone` = mọi entity của kênh cũ.

### `err`
`{t:"err", msg:"Sai mật khẩu"}` (login lỗi → client ở lại màn login).

### `me` — trạng thái người chơi, tối đa 5 lần/giây
Hai dạng:
- **Đầy đủ** (khi túi đồ / trang bị / nhiệm vụ / kỹ năng / bang... đổi): như dưới.
- **Một phần** `{t:"me", partial:true, lv, exp, exp_next, gold, hp, mhp, mp, mmp, stats, power, sp, cds, riding, buffs, dead, gathering, x, y, ch}`
  (khi chỉ máu / nội lực / exp / hồi chiêu đổi) → client **gộp** các khoá vào `me` hiện có.
```jsonc
{t:"me", name, cls, gender, lv, exp, exp_next, gold, hp, mhp, mp, mmp,
 stats:{atk,def,crit,spd,hp,mp}, power:1234,       // power = Lực chiến
 sp: 2,                                             // điểm kỹ năng
 skills:{ "<skill_id>": lv },                       // chỉ các skill của hệ; lv 0 = chưa mở
 cds:{ "<skill_id>": ms_remaining },
 bag:[ null | {item:"dao_sat", qty:1, plus:0}, ... ],      // 30 ô
 equip:{ weapon:null|{item,plus}, armor, helmet, boots, ring, mount },
 riding:false,
 storage:[ null | {item,qty,plus} ... ],                   // 40 ô
 quests:{ active:[ {id, prog, done:bool} ], done:[ "q1", ... ] },
 guild: null | "Tên bang",
 buffs:[ {skill, ms} ],
 dead:false, gathering: null | {node, ms, total},
 x, y,                                              // số nguyên
 ch: 1 }                                            // kênh hiện tại
```

### `ent` + `snap` — 10Hz, tối đa 80 entity gần nhất trong bán kính 1100px (luôn gồm chính mình)

Thông tin **tĩnh** và **động** gửi riêng; chỉ gửi phần **đã đổi** so với lần trước gửi cho client đó.

`ent` — thông tin tĩnh, gửi khi entity mới vào tầm nhìn hoặc thông tin tĩnh đổi (lên cấp, đổi bang, lên/xuống ngựa).
Luôn đến **trước** `snap` cùng tick.
```jsonc
{t:"ent", e:[
  {id, k:"p", n:"Tên", lv, c:"chien|muu|cung", s:"nam|nu", m:null|"ngua_nau", g:null|"Tên bang"},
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
(mỗi giây vẫn gửi ít nhất 1 cái). Id quái = `1000000 + kênh×100000 + chỉ số`.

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
| `loot` | `items:[[item_id, qty]], gold` — vật phẩm nhặt được |
| `npc_open` | `npc` — mở bảng NPC |
| `market` | `listings:[ {id, seller, item:{item,qty,plus}, price} ], mine:[...]` |
| `guild_info` | `null` hoặc `{name, leader, lv, exp, exp_next, notice, members:[{name, rank:"leader|officer|member", contrib, online, lv}], applicants:[name]}` |
| `guild_list` | `[{name, lv, members, leader}]` |
| `chat` | `ch, from, text` |
| `pong` | `c` |

## 5. Quy tắc chính (server)

- Tốc chạy cơ bản 200 px/s × (1 + spd%/100), cưỡi ngựa cộng thêm % của mount.
- Combat: đánh/bị đánh → `in_combat` 4s → tự xuống ngựa, không lên ngựa được.
- Sát thương = `atk*mult*(1+0.12*(skill_lv-1))*rand(0.9..1.1) - def*0.6`, tối thiểu 1, chí mạng ×1.8.
- Chết: mất 2% exp hiện tại, nút hồi sinh → về `spawn` đầy máu.
- Hồi phục ngoài combat: 2% máu/s, 3% nội lực/s.
- Vùng an toàn: quái không vào, không bị tấn công.
- Item rơi tự động vào túi (`loot`); túi đầy → `toast` báo mất.
- Lưu: `data/players/<name>.json`, `data/guilds.json`, `data/market.json` — lưu rải đều trong mỗi 30s và khi thoát.
- Quy mô: lưới không gian 400px cho tầm nhìn / aggro / AoE; quái cách mọi người chơi > 1500px trong kênh thì "ngủ" (không chạy AI).

## 6. Sprite override (client)

Nếu có `res://assets/sprites/<code>_<dir>.png` (hero: `hero_<cls>_<nam|nu>_<dir>.png`) (xem `docs/YEU_CAU_SPRITE.md`), client dùng sprite sheet thật
(hàng × frame theo bảng trong tài liệu). Không có thì vẽ placeholder procedural. Texture nền, decal, VFX `fx_*`, icon `skill_*`
và manifest `sprites.json`: xem `client/assets/sprites/README.md`.
