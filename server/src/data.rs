//! Static game definitions, the map registry (5 zone maps, see mapgen.rs) and the `defs` / `map` JSON sent to clients.

use serde_json::{json, Map, Value};
use std::collections::HashMap;

pub type Rect = [f32; 4];

pub(crate) mod gd2;


pub fn in_rect(r: &Rect, x: f32, y: f32) -> bool {
    x >= r[0] && x <= r[0] + r[2] && y >= r[1] && y <= r[1] + r[3]
}

#[derive(Clone, Copy, Default, Debug)]
pub struct St {
    pub atk: f32,
    pub def: f32,
    pub hp: f32,
    pub mp: f32,
    pub crit: f32,
    pub spd: f32,
    // dòng thuộc tính phụ của đồ chế (craft.rs AFFIXES), đơn vị % trừ `skill` (cấp kỹ năng cộng thêm)
    pub atk_pct: f32,
    pub def_pct: f32,
    pub crit_dmg: f32,
    pub pierce: f32,
    pub reflect: f32,
    pub red_phys: f32,
    pub red_mag: f32,
    pub skill: f32,
    /// Số cặp ngũ hành tương sinh đang kích hoạt (craft::wuxing_links).
    pub wx: f32,
}

impl St {
    pub fn add(&mut self, o: &St, k: f32) {
        self.atk += o.atk * k;
        self.def += o.def * k;
        self.hp += o.hp * k;
        self.mp += o.mp * k;
        self.crit += o.crit * k;
        self.spd += o.spd * k;
    }
    /// Cộng 1 dòng thuộc tính phụ (không nhân cường hoá).
    pub fn add_affix(&mut self, code: &str, v: f32) {
        match code {
            "atk_pct" => self.atk_pct += v,
            "def_pct" => self.def_pct += v,
            "crit" => self.crit += v,
            "crit_dmg" => self.crit_dmg += v,
            "pierce" => self.pierce += v,
            "reflect" => self.reflect += v,
            "red_phys" => self.red_phys += v,
            "red_mag" => self.red_mag += v,
            "skill" => self.skill += v,
            _ => {}
        }
    }
    pub fn to_json(&self) -> Value {
        let mut v = json!({
            "atk": self.atk.round() as i64, "def": self.def.round() as i64,
            "hp": self.hp.round() as i64, "mp": self.mp.round() as i64,
            "crit": self.crit.round() as i64, "spd": self.spd.round() as i64,
        });
        for (k, x) in [("atk_pct", self.atk_pct), ("def_pct", self.def_pct), ("crit_dmg", self.crit_dmg), ("pierce", self.pierce),
            ("reflect", self.reflect), ("red_phys", self.red_phys), ("red_mag", self.red_mag), ("skill", self.skill), ("wx", self.wx)] {
            if x != 0.0 {
                v[k] = json!((x * 10.0).round() / 10.0);
            }
        }
        v
    }
}

fn st(atk: f32, def: f32, hp: f32, mp: f32, crit: f32, spd: f32) -> St {
    St { atk, def, hp, mp, crit, spd, ..St::default() }
}

pub struct ItemDef {
    pub id: String,
    pub name: String,
    pub kind: String,
    pub cls: Option<String>,
    pub lv: u32,
    pub stack: u32,
    pub price: u64,
    pub stats: St,
    pub heal_hp: f32,
    pub heal_mp: f32,
    /// Heals this % of max hp AND max mp (Linh Chi Đan).
    pub heal_pct: f32,
    pub desc: String,
    pub color: String,
    /// Phẩm (visual tier 1..6, docs/KE_HOACH_TRANG_BI.md §1.2); 0 = old/starter item (base look).
    pub tier: u32,
    /// Weapon type (dao, thuong, quat, truong, cung, no) for generated weapons; "" otherwise.
    pub wtype: String,
    /// Icon texture code (client/assets/sprites/<icon>.png) and a fallback code; "" = client default.
    pub icon: String,
    pub icon_alt: String,
}

/// Equipment slots (old 6 first — keep order/IDs — then the 5 slots of KE_HOACH_TRANG_BI §1.4).
pub const EQUIP_SLOTS: [&str; 11] =
    ["weapon", "armor", "helmet", "boots", "ring", "mount", "neck", "cape", "gloves", "belt", "jade"];

impl ItemDef {
    pub fn is_equip(&self) -> bool {
        EQUIP_SLOTS.contains(&self.kind.as_str())
    }
    pub fn is_gear(&self) -> bool {
        self.is_equip() && self.kind != "mount"
    }
}

pub struct SkillDef {
    pub id: String,
    pub name: String,
    pub cls: String,
    pub unlock: u32,
    pub mp: f32,
    pub cd: u64,
    pub range: f32,
    pub kind: String,
    pub radius: f32,
    pub mult: f32,
    pub basic: bool,
    pub desc: String,
    pub color: String,
    pub dur: u64,
    pub buff_def: f32,
    pub buff_atk: f32,
    pub buff_crit: f32,
    pub heal_pct: f32,
    pub slow: bool,
}

pub struct DropDef {
    pub item: String,
    pub chance: f32,
    pub min: u32,
    pub max: u32,
}

pub struct MonDef {
    pub id: String,
    pub name: String,
    pub lv: u32,
    pub hp: f32,
    pub atk: f32,
    pub def: f32,
    pub exp: u64,
    pub aggro: f32,
    pub speed: f32,
    pub range: f32,
    pub atk_cd: u64,
    pub respawn: u64,
    pub boss: bool,
    pub color: String,
    pub size: f32,
    pub gold: (u64, u64),
    pub drops: Vec<DropDef>,
    /// Elite (tinh anh): own "skill" row, drawn 1.2× by the client.
    pub elite: bool,
    /// Ranged attacker: fx sheet flown from the monster to its target (empty = melee).
    pub proj: String,
    /// Boss slam / elite skill fx (empty = `fx_boss_slam`).
    pub skill_fx: String,
    /// Phép vùng: fx nổ tại chỗ mục tiêu đứng sau vòng báo trước (empty = không có).
    pub cast: String,
    /// Gọi quân: mã quái được gọi ra (empty = không gọi).
    pub summon: String,
    /// Đòn thường gây độc (mất máu theo thời gian).
    pub poison: bool,
    /// Hồi máu đồng đội quanh mình theo chu kỳ (mưu sĩ).
    pub heal: bool,
    /// Tự nổ khi áp sát (hỏa thuyền cảm tử): sát thương vùng rồi chết, không cho EXP.
    pub explode: bool,
    /// Ẩn thân khi chưa có mục tiêu (client vẽ mờ), lộ diện kèm khói.
    pub stealth: bool,
}

pub struct SpawnDef {
    pub mon: String,
    pub x: f32,
    pub y: f32,
    pub r: f32,
    pub count: u32,
}

pub struct NpcDef {
    pub id: String,
    pub name: String,
    pub title: String,
    pub x: f32,
    pub y: f32,
    pub color: String,
    pub services: Vec<String>,
    pub line: String,
    /// Map id the NPC stands in.
    pub map: String,
    /// Sprite code `npc_<sprite>` (same person in several regions: luu_bi_qt → luu_bi). Empty = id.
    pub sprite: String,
}

pub struct QuestDef {
    pub id: String,
    pub name: String,
    pub npc: String,
    pub desc: String,
    pub kind: String,
    pub target: String,
    pub count: u32,
    pub lv: u32,
    pub repeat: bool,
    pub prereq: Option<String>,
    pub exp: u64,
    pub gold: u64,
    pub items: Vec<(String, u32)>,
    /// What the NPC says when the quest is turned in (story beat). Empty = none.
    pub done: String,
    // ---- Sử Ký (server/content/su_ky, su_ky.rs). Nhiệm vụ cũ trong code: year 0, chuỗi rỗng.
    pub year: u16,
    /// Mã sự kiện (`e190_03`).
    pub event: String,
    /// `chinh_su` · `than_binh` · `da_su` ("" = nhiệm vụ cũ chưa có trong TSV).
    pub qtype: String,
    /// Map làm nhiệm vụ (đã ánh xạ về map có thật, su_ky::map_alias) và mã gốc trong TSV.
    pub map: String,
    pub map_raw: String,
    /// Chạy trong "cảnh" (bản tối giản: quái riêng cho người nhận, theo cấp người chơi).
    pub scene: bool,
    pub faction: Option<String>,
    /// Hội thoại thêm khi trả: (mã người nói, câu).
    pub lines: Vec<(String, String)>,
    /// Trang Sử Ký mở khi trả (`sk_<năm>`).
    pub codex: Option<String>,
    /// TẠM: mục tiêu chưa làm được trong game (vật phẩm không có nguồn / không có công thức) → xong ngay khi nhận.
    pub auto: bool,
}

pub struct Recipe {
    pub id: String,
    pub out: String,
    pub qty: u32,
    pub gold: u64,
    pub need: Vec<(String, u32)>,
    pub lv: u32,
}

pub struct NodeKind {
    pub id: String,
    pub name: String,
    pub item: String,
    pub color: String,
    pub charges: u32,
    pub respawn: u64,
    pub rare: bool,
    /// Extra item rolls on each successful gather: (item, chance 0..1).
    pub bonus: Vec<(String, f32)>,
}

pub struct NodeDef {
    pub id: u32,
    pub kind: String,
    pub x: f32,
    pub y: f32,
}

pub struct Zone {
    pub name: String,
    /// Bounding box (the whole zone when `poly` is empty).
    pub rect: Rect,
    pub ground: String,
    /// Organic outline; empty = plain rect.
    pub poly: Vec<(f32, f32)>,
}

/// Edge gate: walking into `rect` moves the player to map `to` at `to_pos`.
pub struct Portal {
    pub id: String,
    pub rect: Rect,
    pub to: String,
    pub to_pos: (f32, f32),
    pub label: String,
    /// Locked until the player reaches this level…
    pub min_lv: u32,
    /// …and has finished this quest.
    pub need_quest: Option<String>,
}

pub struct Road {
    pub kind: String,
    pub w: f32,
    pub pts: Vec<(f32, f32)>,
}

pub type NpcPos = (&'static str, f32, f32);

pub struct MapDef {
    pub id: String,
    pub name: String,
    pub w: f32,
    pub h: f32,
    pub spawn: (f32, f32),
    pub safe: Rect,
    pub zones: Vec<Zone>,
    pub walls: Vec<Rect>,
    pub wall_kinds: Vec<String>,
    pub deco: Vec<(String, f32, f32)>,
    pub nodes: Vec<NodeDef>,
    pub roads: Vec<Road>,
    pub water: Vec<Road>,
    pub bridges: Vec<Rect>,
    pub spawns: Vec<SpawnDef>,
    pub portals: Vec<Portal>,
    /// (min, max) monster level, filled by Data::new.
    pub lv_range: (u32, u32),
    /// Cell in the world-map cross (column, row) — inside its region.
    pub grid: (i32, i32),
    /// Region (vùng) 1..7; the world map shows one region, death respawns at the region's hub (safe map).
    pub region: u32,
    /// Town-wall art: "" = prop_wall_town*, "guangzong" = prop_wall_guangzong* …
    pub wall_skin: String,
    /// Static collision shapes (walls + deco footprints + NPCs), see nav.rs / assets/collision.json.
    pub col: crate::nav::Collision,
    /// Navigation grid (built from `col`, water, roads, bridges, forbidden zones).
    pub nav: crate::nav::NavGrid,
}

impl MapDef {
    /// True if a circle of radius `r` at (x,y) is outside the map, overlaps a static obstacle (wall, building, tree /
    /// rock / tent footprint, NPC) or is in water (not on a bridge).
    pub fn blocked(&self, x: f32, y: f32, r: f32) -> bool {
        if x < r || y < r || x > self.w - r || y > self.h - r {
            return true;
        }
        if self.col.hits(x, y, r) {
            return true;
        }
        self.in_water(x, y, r)
    }
    pub fn blocked_by_edge_or_water(&self, x: f32, y: f32, r: f32) -> bool {
        x < r || y < r || x > self.w - r || y > self.h - r || self.in_water(x, y, r)
    }
    pub fn in_water(&self, x: f32, y: f32, r: f32) -> bool {
        for river in &self.water {
            if crate::mapgen::poly_dist(x, y, &river.pts) < river.w / 2.0 + r * 0.5 {
                return !self.bridges.iter().any(|b| in_rect(b, x, y));
            }
        }
        false
    }
    /// (Re)build `col` + `nav` from walls, deco (collision table), NPC positions, water, roads and forbidden zones.
    pub fn build_nav(&mut self, npcs: &[(f32, f32)]) {
        use crate::nav::*;
        let cfg = config();
        let mut obs: Vec<Obstacle> = vec![];
        for (i, w) in self.walls.iter().enumerate() {
            let kind = self.wall_kinds.get(i).cloned().unwrap_or_else(|| "wall".into());
            obs.push(Obstacle { kind, shape: Shape::rect(w), deco: None });
        }
        for (i, (k, x, y)) in self.deco.iter().enumerate() {
            if let Some(shape) = cfg.props.get(k).and_then(|d| d.place(*x, *y)) {
                obs.push(Obstacle { kind: k.clone(), shape, deco: Some(i) });
            }
        }
        for &(x, y) in npcs {
            if let Some(shape) = cfg.npc.place(x, y) {
                obs.push(Obstacle { kind: "npc".into(), shape, deco: None });
            }
        }
        self.col = Collision::new(self.w, self.h, obs);
        let forbidden = cfg.forbidden.get(&self.id).cloned().unwrap_or_default();
        let m = &*self;
        self.nav = NavGrid::build(self.w, self.h, cfg.cell, |x, y| {
            let r = AGENT_R;
            if x < r || y < r || x > m.w - r || y > m.h - r {
                return (T_EDGE, None);
            }
            if forbidden.iter().any(|f| in_rect(f, x, y)) {
                return (T_FORBIDDEN, None);
            }
            if let Some(i) = m.col.first_hit(x, y, r) {
                return (T_OBSTACLE, Some(i));
            }
            if m.in_water(x, y, r) {
                return (T_WATER, None);
            }
            if m.bridges.iter().any(|b| in_rect(b, x, y)) {
                return (T_BRIDGE, None);
            }
            if m.roads.iter().any(|rd| crate::mapgen::poly_dist(x, y, &rd.pts) < rd.w / 2.0) {
                return (T_ROAD, None);
            }
            (T_GROUND, None)
        });
    }
    pub fn in_safe(&self, x: f32, y: f32) -> bool {
        self.safe[2] > 0.0 && in_rect(&self.safe, x, y)
    }

    /// Chân quái tại (x,y) bị vật cao che (tán cây, sau đá, sau nhà / lều) hoặc sát gốc / sát tường —
    /// vùng theo ảnh prop + khoảng chừa (assets/occlude.json, tools/gen_occlude.py). Tường / nhà: lên trên `h` ảnh cùng tên.
    pub fn hidden(&self, x: f32, y: f32) -> bool {
        let occ = occlude();
        for (k, px, py) in &self.deco {
            if let Some([w, h, pad]) = occ.get(k) {
                if (x - px).abs() <= w / 2.0 + pad && y >= py - h + 30.0 - pad && y <= py + pad {
                    return true;
                }
            }
        }
        for (i, r) in self.walls.iter().enumerate() {
            let k = self.wall_kinds.get(i).map(String::as_str).unwrap_or("");
            let up = occ.get(k).map(|o| o[1]).unwrap_or(120.0);
            const PAD: f32 = 64.0;
            if x >= r[0] - PAD && x <= r[0] + r[2] + PAD && y >= r[1] - up - PAD && y <= r[1] + r[3] + PAD {
                return true;
            }
        }
        false
    }

    /// Vị trí mọc quái hợp lệ: (1) không chạm vật / nước, có khoảng trống để đi (bán kính + 12),
    /// (2) không bị che khuất (`hidden`), (3) không trong thành / cổng, (4) cách NPC ≥ 250 và điểm khai thác ≥ 90.
    /// Vùng farm hợp lệ (5) = trong bán kính bãi, do người gọi chọn điểm.
    pub fn spawn_ok(&self, x: f32, y: f32, r: f32) -> bool {
        if self.blocked(x, y, r + 12.0) || self.in_safe(x, y) || self.portal_at(x, y).is_some() || self.hidden(x, y) {
            return false;
        }
        let near = |px: f32, py: f32, d: f32| (px - x).powi(2) + (py - y).powi(2) < d * d;
        if self.nodes.iter().any(|n| near(n.x, n.y, 90.0)) {
            return false;
        }
        !self.col.kind_near("npc", x, y, 250.0)
    }
    /// Index of the portal whose gate contains (x,y).
    pub fn portal_at(&self, x: f32, y: f32) -> Option<usize> {
        self.portals.iter().position(|p| in_rect(&p.rect, x, y))
    }
}

pub const MAX_LV: u32 = 300;
pub const ENH_MAX: u32 = 10;
pub const ENH_RATES: [u32; 10] = [100, 95, 90, 80, 70, 60, 50, 40, 30, 20];
pub const ENH_GOLD: [u64; 10] = [50, 200, 450, 800, 1250, 1800, 2450, 3200, 4050, 5000];
pub const ENH_PCT: f32 = 8.0;
pub const ENH_STONE: &str = "da_cuong_hoa";
pub const ENH_STONE_HIGH: &str = "da_cuong_hoa_cao";
/// Items whose current plus >= this use ENH_STONE_HIGH.
pub const ENH_HIGH_FROM: u32 = 5;
pub const GUILD_CREATE_LV: u32 = 5;
pub const GUILD_CREATE_GOLD: u64 = 1000;
pub const GUILD_MAX_LV: u32 = 5;
/// GUILD_EXP[lv] = total guild exp needed to reach lv+1 (index 0 unused).
pub const GUILD_EXP: [u64; 5] = [0, 1000, 3000, 7000, 15000];
pub const GUILD_BUFF_PCT: f32 = 2.0;
pub const MARKET_TAX_PCT: u64 = 5;

pub struct Data {
    pub classes: Vec<(String, String, String)>,
    pub items: HashMap<String, ItemDef>,
    pub skills: HashMap<String, SkillDef>,
    pub skill_order: Vec<String>,
    pub monsters: HashMap<String, MonDef>,
    pub npcs: Vec<NpcDef>,
    pub quests: HashMap<String, QuestDef>,
    pub quest_order: Vec<String>,
    pub recipes: Vec<Recipe>,
    pub shops: Vec<(String, Vec<String>)>,
    /// Generated gear (gear.rs): (level, item id), ascending by level.
    pub gear_list: Vec<(u32, String)>,
    pub node_kinds: HashMap<String, NodeKind>,
    /// Map registry; index 0 = town (login / respawn).
    pub maps: Vec<MapDef>,
    pub exp_table: Vec<u64>,
    pub defs_json: Value,
    /// `map` JSON per map (same index as `maps`).
    pub map_json: Vec<Value>,
    /// `welcome.maps` — world map index.
    pub maps_index: Value,
    /// Trạm dịch destinations: (hub map id, label, min level, quest that must be done).
    pub travel: Vec<(String, String, u32, Option<String>)>,
    /// Sử Ký: điểm / hộ tống / câu hỏi / trang codex (su_ky.rs).
    pub sk: crate::su_ky::SkData,
}

/// Base stats of a class at a level (before equipment).
pub fn class_base(cls: &str, lv: u32) -> St {
    let l = lv as f32;
    match cls {
        "chien" => st(14.0 + 3.2 * l, 8.0 + 2.2 * l, 180.0 + 32.0 * l, 50.0 + 6.0 * l, 5.0, 0.0),
        "muu" => st(16.0 + 3.6 * l, 4.0 + 1.4 * l, 120.0 + 20.0 * l, 100.0 + 14.0 * l, 5.0, 0.0),
        _ => st(15.0 + 3.4 * l, 5.0 + 1.7 * l, 140.0 + 24.0 * l, 70.0 + 9.0 * l, 12.0, 0.0),
    }
}

pub(crate) const C_COMMON: &str = "#E8E4D8"; // Thường
pub(crate) const C_GREEN: &str = "#5FC95F"; // Tốt
pub(crate) const C_BLUE: &str = "#4AA3FF"; // Hiếm
pub(crate) const C_PURPLE: &str = "#B36BFF"; // Sử thi
pub(crate) const C_GOLD: &str = "#FF9A2E"; // Huyền thoại

impl Data {
    pub fn new() -> Data {
        let mut d = Data {
            classes: vec![
                ("chien".into(), "Mãnh Tướng".into(), "Cận chiến, máu và thủ cao, đánh lan.".into()),
                ("muu".into(), "Quân Sư".into(), "Đánh xa bằng phép, đánh vùng, hồi máu.".into()),
                ("cung".into(), "Thần Xạ".into(), "Đánh xa, chí mạng cao, sát thương đơn mục tiêu lớn.".into()),
            ],
            items: HashMap::new(),
            skills: HashMap::new(),
            skill_order: vec![],
            monsters: HashMap::new(),
            npcs: vec![],
            quests: HashMap::new(),
            quest_order: vec![],
            recipes: vec![],
            shops: vec![],
            gear_list: vec![],
            node_kinds: HashMap::new(),
            maps: crate::mapgen::build_all(),
            exp_table: vec![],
            defs_json: Value::Null,
            map_json: vec![],
            maps_index: Value::Null,
            travel: vec![],
            sk: Default::default(),
        };
        d.items_init();
        d.gd2_items();
        crate::gear::gear_init(&mut d);
        d.skills_init();
        d.monsters_init();
        d.gd2_monsters();
        d.npcs_init();
        d.gd2_npcs();
        d.quests_init();
        d.gd2_quests();
        d.recipes_init();
        d.shops = vec![
            (
                "tap_hoa".into(),
                ["binh_hp", "binh_hp2", "binh_mp", "dao_sat", "quat_long", "cung_go", "ao_vai", "mu_vai", "giay_vai", "da_cuong_hoa"]
                    .iter()
                    .map(|s| s.to_string())
                    .collect(),
            ),
            ("ma_phu".into(), vec!["ngua_nau".into()]),
            ("tho_ren".into(), crate::gear::shop_list(&d, 10)),
        ];
        d.gd2_shops();
        let nk: [(&str, &str, &str, &str, bool, &[(&str, f32)]); 8] = [
            ("quang_sat", "Mỏ Sắt", "quang_sat", "#8C8579", false, &[("da_cuong_hoa", 0.10), ("huyen_thiet", 0.03)]),
            ("quang_dong", "Mỏ Đồng", "quang_dong", "#C9873A", false, &[("ngoc_bich", 0.04)]),
            ("cay", "Cây Thông", "go", "#5E8F45", false, &[("go_co_thu", 0.04)]),
            ("thao_duoc", "Bụi Thảo Dược", "thao_duoc", "#7DB35A", false, &[("linh_chi", 0.05)]),
            ("cay_co_thu", "Cây Cổ Thụ", "go_co_thu", "#4AA3FF", true, &[]),
            ("mach_ngoc", "Mạch Ngọc", "ngoc_bich", "#4AA3FF", true, &[("da_cuong_hoa_cao", 0.15)]),
            ("huyen_thiet", "Huyền Thiết", "huyen_thiet", "#4AA3FF", true, &[]),
            ("linh_chi", "Linh Chi", "linh_chi", "#4AA3FF", true, &[]),
        ];
        for (id, name, item, color, rare, bonus) in nk {
            d.node_kinds.insert(
                id.into(),
                NodeKind {
                    id: id.into(),
                    name: name.into(),
                    item: item.into(),
                    color: color.into(),
                    charges: if rare { 2 } else { 3 },
                    respawn: if rare { 600_000 } else { 30_000 },
                    rare,
                    bonus: bonus.iter().map(|(i, c)| (i.to_string(), *c)).collect(),
                },
            );
        }
        crate::su_ky::load(&mut d);
        d.exp_table = (0..=MAX_LV)
            .map(|lv| if lv == 0 || lv >= MAX_LV { 0 } else { (100.0 * (lv as f64).powf(1.6)).round() as u64 })
            .collect();
        for i in 0..d.maps.len() {
            let lvs: Vec<u32> = d.maps[i].spawns.iter().filter_map(|s| d.monsters.get(&s.mon)).map(|m| m.lv).collect();
            d.maps[i].lv_range = (lvs.iter().copied().min().unwrap_or(0), lvs.iter().copied().max().unwrap_or(0));
        }
        crate::craft::finalize(&mut d);
        d.defs_json = d.build_defs_json();
        d.map_json = d.maps.iter().map(build_map_json).collect();
        d.maps_index = Value::Array(
            d.maps
                .iter()
                .map(|m| {
                    let links: Vec<&str> = m.portals.iter().map(|p| p.to.as_str()).collect();
                    // dominant ground (town for the safe map) — colour of the box on the world map
                    let ground = if m.safe[2] > 0.0 { "town" } else { m.zones.first().map(|z| z.ground.as_str()).unwrap_or("grass") };
                    json!({"id": m.id, "name": m.name, "lv_range": [m.lv_range.0, m.lv_range.1],
                           "gx": m.grid.0, "gy": m.grid.1, "links": links, "ground": ground, "region": m.region})
                })
                .collect(),
        );
        d.validate();
        d
    }

    pub fn map_idx(&self, id: &str) -> Option<usize> {
        self.maps.iter().position(|m| m.id == id)
    }

    /// Sanity checks of the generated layout (printed, never fatal).
    fn validate(&self) {
        for m in &self.maps {
            // spawn zone: bãi khác loại / khác vị trí không được đè nhau (bãi trộn cùng tâm như Khăn Vàng + Phù Thủy là cố ý)
            for (i, a) in m.spawns.iter().enumerate() {
                for b in &m.spawns[i + 1..] {
                    let d = ((a.x - b.x).powi(2) + (a.y - b.y).powi(2)).sqrt();
                    if a.r > 0.0 && b.r > 0.0 && d > 1.0 && d < a.r + b.r {
                        eprintln!("[map] {}: bãi {} ({}, {}) đè bãi {} ({}, {}) — cách {:.0} < {:.0}", m.id, a.mon, a.x, a.y, b.mon, b.x, b.y, d, a.r + b.r);
                    }
                }
            }
            for s in &m.spawns {
                if m.blocked(s.x, s.y, 16.0) || m.in_safe(s.x, s.y) || m.portal_at(s.x, s.y).is_some() {
                    eprintln!("[map] {}: tâm trại {} ({}, {}) bị chặn", m.id, s.mon, s.x, s.y);
                }
            }
            for p in &m.portals {
                match self.map_idx(&p.to) {
                    None => eprintln!("[map] {}: cổng {} tới map không tồn tại {}", m.id, p.id, p.to),
                    Some(t) => {
                        let d = &self.maps[t];
                        if d.blocked(p.to_pos.0, p.to_pos.1, 14.0) || d.portal_at(p.to_pos.0, p.to_pos.1).is_some() {
                            eprintln!("[map] {}: điểm đến của cổng {} ({:?}) bị chặn / nằm trong cổng", m.id, p.id, p.to_pos);
                        }
                    }
                }
            }
        }
        // NPCs are solid (collision circle): check they can be reached on foot instead
        for n in &self.npcs {
            if let Some(m) = self.map_idx(&n.map).map(|i| &self.maps[i]) {
                let reach = m.nav.flood(m.nav.cell_of(m.spawn.0, m.spawn.1));
                if !m.nav.reach_near(&reach, n.x, n.y, 100.0) {
                    eprintln!("[map] NPC {} ({}, {}) không tới được", n.id, n.x, n.y);
                }
            }
        }
        let t = &self.maps[0];
        if t.blocked(t.spawn.0, t.spawn.1, 14.0) {
            eprintln!("[map] điểm hồi sinh bị chặn");
        }
    }

    #[allow(clippy::too_many_arguments)]
    pub(crate) fn item(
        &mut self,
        id: &str,
        name: &str,
        kind: &str,
        cls: Option<&str>,
        lv: u32,
        price: u64,
        stats: St,
        color: &str,
        desc: &str,
    ) {
        let stack = if matches!(kind, "material" | "consumable" | "quest" | "box") { 999 } else { 1 };
        self.items.insert(
            id.into(),
            ItemDef {
                id: id.into(),
                name: name.into(),
                kind: kind.into(),
                cls: cls.map(|s| s.into()),
                lv,
                stack,
                price,
                stats,
                heal_hp: 0.0,
                heal_mp: 0.0,
                heal_pct: 0.0,
                desc: desc.into(),
                color: color.into(),
                tier: 0,
                wtype: String::new(),
                icon: String::new(),
                icon_alt: String::new(),
            },
        );
    }

    fn items_init(&mut self) {
        let z = St::default();
        // Consumables
        self.item("binh_hp", "Bình Máu Nhỏ", "consumable", None, 1, 20, z, C_COMMON, "Hồi 150 máu.");
        self.item("binh_hp2", "Bình Máu Lớn", "consumable", None, 1, 80, z, C_GREEN, "Hồi 500 máu.");
        self.item("binh_mp", "Bình Nội Lực", "consumable", None, 1, 20, z, C_COMMON, "Hồi 100 nội lực.");
        self.items.get_mut("binh_hp").unwrap().heal_hp = 150.0;
        self.items.get_mut("binh_hp2").unwrap().heal_hp = 500.0;
        self.items.get_mut("binh_mp").unwrap().heal_mp = 100.0;
        // Weapons
        self.item("kiem_go", "Kiếm Gỗ", "weapon", None, 1, 10, st(5.0, 0.0, 0.0, 0.0, 0.0, 0.0), C_COMMON, "Kiếm tập luyện bằng gỗ.");
        self.item("dao_sat", "Đại Đao Sắt", "weapon", Some("chien"), 1, 150, st(15.0, 0.0, 0.0, 0.0, 0.0, 0.0), C_COMMON, "Đại đao rèn bằng sắt thường.");
        self.item("quat_long", "Quạt Lông", "weapon", Some("muu"), 1, 150, st(15.0, 0.0, 0.0, 20.0, 0.0, 0.0), C_COMMON, "Quạt lông vũ của nho sinh.");
        self.item("cung_go", "Cung Gỗ", "weapon", Some("cung"), 1, 150, st(15.0, 0.0, 0.0, 0.0, 1.0, 0.0), C_COMMON, "Cung gỗ dâu.");
        self.item("dao_tinh_cuong", "Đao Tinh Cương", "weapon", Some("chien"), 8, 1500, st(40.0, 0.0, 80.0, 0.0, 0.0, 0.0), C_BLUE, "Đao rèn từ thép tinh luyện.");
        self.item("quat_bat_quai", "Quạt Bát Quái", "weapon", Some("muu"), 8, 1500, st(40.0, 0.0, 0.0, 60.0, 0.0, 0.0), C_BLUE, "Quạt khắc đồ hình bát quái.");
        self.item("cung_truc", "Cung Trúc", "weapon", Some("cung"), 8, 1500, st(40.0, 0.0, 0.0, 0.0, 3.0, 0.0), C_BLUE, "Cung trúc dẻo, bắn xa.");
        self.item("thanh_long_dao", "Thanh Long Đao", "weapon", Some("chien"), 12, 8000, st(80.0, 0.0, 200.0, 0.0, 2.0, 0.0), C_PURPLE, "Thanh Long Yển Nguyệt Đao, nặng 82 cân.");
        self.item("vu_phien", "Vũ Phiến", "weapon", Some("muu"), 12, 8000, st(80.0, 0.0, 0.0, 150.0, 2.0, 0.0), C_PURPLE, "Quạt lông hạc thần diệu.");
        self.item("ban_vuong_cung", "Bá Vương Cung", "weapon", Some("cung"), 12, 8000, st(80.0, 0.0, 0.0, 0.0, 6.0, 0.0), C_PURPLE, "Cung của bậc bá vương.");
        // Armor
        self.item("ao_vai", "Áo Vải", "armor", None, 1, 80, st(0.0, 5.0, 20.0, 0.0, 0.0, 0.0), C_COMMON, "Áo vải thô.");
        self.item("ao_giap_da", "Áo Giáp Da", "armor", None, 5, 600, st(0.0, 18.0, 80.0, 0.0, 0.0, 0.0), C_GREEN, "Giáp may từ da thú.");
        self.item("giap_sat", "Giáp Sắt", "armor", None, 8, 1600, st(0.0, 35.0, 200.0, 0.0, 0.0, 0.0), C_BLUE, "Giáp vảy sắt.");
        // Helmets
        self.item("mu_vai", "Mũ Vải", "helmet", None, 1, 60, st(0.0, 3.0, 30.0, 0.0, 0.0, 0.0), C_COMMON, "Khăn quấn đầu.");
        self.item("mu_sat", "Mũ Sắt", "helmet", None, 6, 900, st(0.0, 12.0, 120.0, 0.0, 0.0, 0.0), C_GREEN, "Mũ trụ sắt.");
        // Boots
        self.item("giay_vai", "Giày Vải", "boots", None, 1, 60, st(0.0, 2.0, 0.0, 0.0, 0.0, 5.0), C_COMMON, "Giày vải nhẹ, +5% tốc chạy.");
        self.item("giay_da", "Giày Da", "boots", None, 5, 500, st(0.0, 6.0, 0.0, 0.0, 0.0, 8.0), C_GREEN, "Giày da bền, +8% tốc chạy.");
        // Rings
        self.item("nhan_dong", "Nhẫn Đồng", "ring", None, 3, 400, st(5.0, 0.0, 0.0, 0.0, 3.0, 0.0), C_GREEN, "Nhẫn đồng khắc hổ.");
        self.item("nhan_ngoc", "Nhẫn Ngọc", "ring", None, 8, 1500, st(12.0, 0.0, 0.0, 50.0, 6.0, 0.0), C_BLUE, "Nhẫn ngọc bích.");
        // Materials
        self.item("quang_sat", "Quặng Sắt", "material", None, 1, 8, z, C_COMMON, "Đào ở Mỏ Đá Nam.");
        self.item("quang_dong", "Quặng Đồng", "material", None, 1, 12, z, C_COMMON, "Đào ở Mỏ Đá Nam.");
        self.item("go", "Gỗ", "material", None, 1, 6, z, C_COMMON, "Chặt cây ở Rừng Đông.");
        self.item("thao_duoc", "Thảo Dược", "material", None, 1, 6, z, C_COMMON, "Hái ở Rừng Đông.");
        self.item("da_thu", "Da Thú", "material", None, 1, 8, z, C_COMMON, "Rơi từ thú rừng.");
        self.item("nanh_soi", "Nanh Sói", "material", None, 1, 15, z, C_GREEN, "Rơi từ Sói Xám.");
        self.item("da_cuong_hoa", "Đá Cường Hóa", "material", None, 1, 200, z, C_BLUE, "Dùng để cường hóa trang bị.");
        // Rare materials
        self.item("go_co_thu", "Gỗ Cổ Thụ", "material", None, 1, 120, z, C_BLUE, "Gỗ cây cổ thụ ngàn năm sâu trong Rừng Đông.");
        self.item("ngoc_bich", "Ngọc Bích", "material", None, 1, 150, z, C_BLUE, "Ngọc lấy từ Mạch Ngọc ở Mỏ Đá Nam.");
        self.item("huyen_thiet", "Huyền Thiết", "material", None, 1, 180, z, C_BLUE, "Thiên thạch đen, rèn binh khí thượng hạng.");
        self.item("linh_chi", "Linh Chi", "material", None, 1, 100, z, C_BLUE, "Nấm linh chi quý, luyện thành đan dược.");
        self.item("da_cuong_hoa_cao", "Đá Cường Hóa Cao Cấp", "material", None, 1, 800, z, C_BLUE, "Cường hóa trang bị từ +5 trở lên.");
        self.item("huyet_ngoc", "Huyết Ngọc", "material", None, 1, 2000, z, C_PURPLE, "Ngọc đỏ như máu, chỉ có trên người Trình Viễn Chí.");
        self.item("dan_linh_chi", "Linh Chi Đan", "consumable", None, 1, 300, z, C_BLUE, "Hồi 50% máu và nội lực.");
        self.items.get_mut("dan_linh_chi").unwrap().heal_pct = 50.0;
        // Quest
        self.item("khan_vang", "Khăn Vàng", "quest", None, 1, 0, z, C_COMMON, "Khăn chít đầu của quân Khăn Vàng.");
        // Mounts
        self.item("ngua_nau", "Ngựa Nâu", "mount", None, 5, 1000, st(0.0, 0.0, 100.0, 0.0, 0.0, 40.0), C_GREEN, "Ngựa thường, +40% tốc chạy khi cưỡi.");
        self.item("ngua_o", "Ngựa Ô", "mount", None, 8, 4000, st(10.0, 0.0, 300.0, 0.0, 0.0, 55.0), C_BLUE, "Ngựa đen bóng, +55% tốc chạy khi cưỡi.");
        self.item("xich_tho", "Xích Thố", "mount", None, 12, 20000, st(30.0, 0.0, 800.0, 0.0, 0.0, 70.0), C_GOLD, "Người trong có Lữ Bố, ngựa trong có Xích Thố. +70% tốc chạy.");
    }

    #[allow(clippy::too_many_arguments)]
    fn skill(
        &mut self,
        id: &str,
        name: &str,
        cls: &str,
        unlock: u32,
        mp: f32,
        cd: u64,
        range: f32,
        kind: &str,
        radius: f32,
        mult: f32,
        color: &str,
        desc: &str,
    ) {
        self.skill_order.push(id.into());
        self.skills.insert(
            id.into(),
            SkillDef {
                id: id.into(),
                name: name.into(),
                cls: cls.into(),
                unlock,
                mp,
                cd,
                range,
                kind: kind.into(),
                radius,
                mult,
                basic: id.ends_with("_basic"),
                desc: desc.into(),
                color: color.into(),
                dur: 0,
                buff_def: 0.0,
                buff_atk: 0.0,
                buff_crit: 0.0,
                heal_pct: 0.0,
                slow: false,
            },
        );
    }

    fn skills_init(&mut self) {
        // Mọi hệ đều đánh xa (Chiến: đao khí 240, Mưu: 260, Cung: 300). Chỉ khai thác mỏ / thảo dược mới phải đứng sát (GATHER_RANGE).
        self.skill("c_basic", "Đao Khí", "chien", 1, 0.0, 700, 240.0, "single", 0.0, 1.0, "#FFE2B0", "Vung đao phóng luồng đao khí bay tới mục tiêu.");
        self.skill("c_1", "Cuồng Phong Trảm", "chien", 1, 15.0, 5000, 260.0, "aoe_target", 120.0, 1.6, "#FF7A2A", "Phóng lốc đao lửa xoáy hai vòng tại vùng mục tiêu, gây 160% công cho kẻ địch trong vùng.");
        self.skill("c_2", "Trảm Kích", "chien", 3, 20.0, 8000, 320.0, "single", 0.0, 2.2, "#FF7A2A", "Chém ra đao khí lửa bay tới mục tiêu ở xa, gây 220% công.");
        self.skill("c_3", "Chiến Thần Giáng Lâm", "chien", 6, 25.0, 20000, 0.0, "buff", 0.0, 0.0, "#FFD34D", "Chiến thần nhập thể, tăng 50% phòng thủ trong 8 giây.");
        self.skill("c_4", "Vẫn Thạch Hỏa Vũ", "chien", 10, 40.0, 25000, 280.0, "aoe_target", 180.0, 3.5, "#FF7A2A", "Gọi mưa thiên thạch lửa xuống vùng mục tiêu, gây 350% công trong vùng lớn.");
        self.skill("m_basic", "Băng Châm", "muu", 1, 0.0, 900, 260.0, "single", 0.0, 1.0, "#8FD3FF", "Phóng mũi băng.");
        self.skill("m_1", "Tam Long Băng Phá", "muu", 1, 20.0, 6000, 260.0, "aoe_target", 110.0, 1.8, "#8FD3FF", "Ba rồng băng bổ xuống, gai băng trồi lên một vùng, gây 180% công.");
        self.skill("m_2", "Băng Long Xuất Hải", "muu", 3, 25.0, 7000, 260.0, "single", 0.0, 2.8, "#8FD3FF", "Gọi rồng băng bổ xuống một mục tiêu, gây 280% công.");
        self.skill("m_3", "Băng Long Hộ Thể", "muu", 6, 30.0, 15000, 0.0, "heal", 0.0, 0.0, "#8FD3FF", "Cầu băng rồng hộ thân, hồi 25% máu tối đa.");
        self.skill("m_4", "Băng Tinh Vẫn Lạc", "muu", 10, 50.0, 25000, 260.0, "aoe_target", 200.0, 3.2, "#8FD3FF", "Mưa tinh thể băng trút xuống một vùng, gây 320% công và làm chậm.");
        self.skill("k_basic", "Bắn Tên", "cung", 1, 0.0, 750, 300.0, "single", 0.0, 1.0, "#7EE07E", "Bắn một mũi tên.");
        self.skill("k_1", "Xuyên Tâm Tiễn", "cung", 1, 15.0, 5000, 300.0, "single", 0.0, 2.0, "#7EE07E", "Bắn 3 mũi tên ánh lục, tổng 200% công.");
        self.skill("k_2", "Vạn Tiễn Tề Phát", "cung", 3, 22.0, 7000, 300.0, "aoe_target", 130.0, 1.6, "#7EE07E", "Vạn mũi tên trút xuống một vùng, gây 160% công.");
        self.skill("k_3", "Ảnh Bộ", "cung", 6, 25.0, 22000, 0.0, "buff", 0.0, 0.0, "#7EE07E", "Thân pháp như bóng gió, tăng 20% công và 25% chí mạng trong 10 giây.");
        self.skill("k_4", "Thiên Tiễn Giáng Thế", "cung", 10, 40.0, 22000, 300.0, "single", 0.0, 4.5, "#7EE07E", "Mũi tên trời giáng, gây 450% công.");
        let s = self.skills.get_mut("c_3").unwrap();
        s.dur = 8000;
        s.buff_def = 50.0;
        let s = self.skills.get_mut("k_3").unwrap();
        s.dur = 10000;
        s.buff_atk = 20.0;
        s.buff_crit = 25.0;
        self.skills.get_mut("m_3").unwrap().heal_pct = 25.0;
        self.skills.get_mut("m_4").unwrap().slow = true;
    }

    fn monsters_init(&mut self) {
        let drops = |v: &[(&str, f32, u32, u32)]| -> Vec<DropDef> {
            v.iter().map(|(i, c, a, b)| DropDef { item: i.to_string(), chance: *c, min: *a, max: *b }).collect()
        };
        let mons = vec![
            MonDef {
                id: "tho_rung".into(), name: "Thỏ Rừng".into(), lv: 1, hp: 60.0, atk: 6.0, def: 1.0, exp: 12,
                aggro: 0.0, speed: 90.0, range: 40.0, atk_cd: 1500, respawn: 8000, boss: false,
                color: "#B98A5E".into(), size: 0.7, gold: (2, 6),
                drops: drops(&[("da_thu", 0.5, 1, 1), ("thao_duoc", 0.1, 1, 1)]),
                elite: false, proj: String::new(), skill_fx: String::new(), cast: String::new(), summon: String::new(), poison: false, heal: false, explode: false, stealth: false,
            },
            MonDef {
                id: "soi_xam".into(), name: "Sói Xám".into(), lv: 3, hp: 140.0, atk: 14.0, def: 4.0, exp: 30,
                aggro: 150.0, speed: 140.0, range: 50.0, atk_cd: 1200, respawn: 12000, boss: false,
                color: "#7F8287".into(), size: 0.9, gold: (5, 12),
                drops: drops(&[("da_thu", 0.6, 1, 2), ("nanh_soi", 0.4, 1, 1), ("binh_hp", 0.1, 1, 1), ("giay_vai", 0.02, 1, 1)]),
                elite: false, proj: String::new(), skill_fx: String::new(), cast: String::new(), summon: String::new(), poison: false, heal: false, explode: false, stealth: false,
            },
            MonDef {
                id: "son_tac".into(), name: "Sơn Tặc".into(), lv: 5, hp: 260.0, atk: 24.0, def: 8.0, exp: 55,
                aggro: 160.0, speed: 120.0, range: 55.0, atk_cd: 1400, respawn: 15000, boss: false,
                color: "#6E6A62".into(), size: 1.0, gold: (15, 35),
                drops: drops(&[
                    ("quang_sat", 0.3, 1, 2), ("binh_hp", 0.15, 1, 1), ("ao_vai", 0.05, 1, 1), ("mu_vai", 0.05, 1, 1),
                    ("dao_sat", 0.03, 1, 1), ("quat_long", 0.03, 1, 1), ("cung_go", 0.03, 1, 1),
                    ("nhan_dong", 0.02, 1, 1), ("da_cuong_hoa", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.02, 1, 1),
                ]),
                elite: false, proj: String::new(), skill_fx: String::new(), cast: String::new(), summon: String::new(), poison: false, heal: false, explode: false, stealth: false,
            },
            MonDef {
                id: "khan_vang".into(), name: "Lính Khăn Vàng".into(), lv: 8, hp: 480.0, atk: 38.0, def: 14.0, exp: 95,
                aggro: 170.0, speed: 120.0, range: 60.0, atk_cd: 1400, respawn: 15000, boss: false,
                color: "#E0B23A".into(), size: 1.0, gold: (25, 50),
                drops: drops(&[
                    ("khan_vang", 0.6, 1, 1), ("binh_hp2", 0.1, 1, 1), ("da_cuong_hoa", 0.08, 1, 1),
                    ("nanh_soi", 0.1, 1, 1), ("giay_da", 0.02, 1, 1), ("mu_sat", 0.02, 1, 1),
                    ("da_cuong_hoa_cao", 0.02, 1, 1),
                ]),
                elite: false, proj: String::new(), skill_fx: String::new(), cast: String::new(), summon: String::new(), poison: false, heal: false, explode: false, stealth: false,
            },
            MonDef {
                id: "trinh_vien_chi".into(), name: "Trình Viễn Chí".into(), lv: 12, hp: 6000.0, atk: 70.0, def: 25.0,
                exp: 1200, aggro: 220.0, speed: 110.0, range: 80.0, atk_cd: 1600, respawn: gd2::RESPAWN_BOSS, boss: true,
                color: "#E0B23A".into(), size: 1.8, gold: (800, 1500),
                drops: drops(&[
                    ("da_cuong_hoa", 1.0, 3, 5), ("thanh_long_dao", 0.15, 1, 1), ("vu_phien", 0.15, 1, 1),
                    ("ban_vuong_cung", 0.15, 1, 1), ("giap_sat", 0.3, 1, 1), ("nhan_ngoc", 0.2, 1, 1), ("ngua_o", 0.05, 1, 1),
                    ("huyen_thiet", 1.0, 2, 4), ("da_cuong_hoa_cao", 1.0, 1, 2), ("huyet_ngoc", 0.25, 1, 1),
                ]),
                elite: false, proj: String::new(), skill_fx: String::new(), cast: String::new(), summon: String::new(), poison: false, heal: false, explode: false, stealth: false,
            },
        ];
        for m in mons {
            self.monsters.insert(m.id.clone(), m);
        }
    }

    fn npcs_init(&mut self) {
        let n = |id: &str, name: &str, title: &str, x: f32, y: f32, color: &str, sv: &[&str], line: &str| NpcDef {
            id: id.into(),
            name: name.into(),
            title: title.into(),
            x,
            y,
            color: color.into(),
            services: sv.iter().map(|s| s.to_string()).collect(),
            line: line.into(),
            map: crate::mapgen::TOWN_ID.into(),
            sprite: String::new(),
        };
        self.npcs = vec![
            n("luu_bi", "Lưu Bị", "Nhiệm vụ", 1560.0, 1180.0, "#2E8B57", &["quest"], "Thiên hạ đại loạn, kẻ có chí há ngồi yên? Ngươi muốn theo ta dẹp giặc chăng?"),
            n("truong_phi", "Trương Phi", "Nhiệm vụ", 1660.0, 1180.0, "#1F4E5F", &["quest"], "Ha ha! Lại thêm một hảo hán! Uống với ta một chén rồi đi chém giặc!"),
            n("quan_vu", "Quan Vũ", "Gợi ý", 1310.0, 1270.0, "#2E8B57", &[], "Trình Viễn Chí dũng mãnh, chớ khinh địch. Hãy luyện thêm rồi hẵng đến."),
            n("tap_hoa", "Lão Trương", "Tạp hóa", 1830.0, 1110.0, "#D4A537", &["shop"], "Thuốc tốt, giá phải chăng, mua đi kẻo hết!"),
            n("tho_ren", "Thợ rèn Mã", "Đúc đồ", 1370.0, 1110.0, "#1F4E5F", &["forge", "shop"], "Thép tốt cần lửa mạnh. Đem quặng tới đây."),
            n("ma_phu", "Mã phu Tô Song", "Thú cưỡi", 1830.0, 1430.0, "#2E8B57", &["mount", "shop"], "Ngựa Tây Lương, chạy ngày ngàn dặm!"),
            n("thu_kho", "Thủ kho Lý", "Kho đồ", 1370.0, 1430.0, "#1F4E5F", &["storage"], "Đồ quý gửi ta, mất một đền mười."),
            n("thuong_nhan", "Thương nhân Chân", "Chợ", 1520.0, 1420.0, "#D4A537", &["market"], "Mua bán công bằng, chợ lấy 5% thuế."),
            n("tram_dich", "Dịch thừa", "Trạm dịch", 2700.0, 1960.0, "#D4A537", &["travel"], "Ngựa trạm sẵn sàng. Khách quan muốn đi đâu?"),
            n("bang_hoi", "Quan bang hội", "Bang hội", 1700.0, 1420.0, "#2E8B57", &["guild"], "Một cây làm chẳng nên non. Lập bang, tụ nghĩa!"),
        ];
        for (id, x, y) in crate::mapgen::npc_positions() {
            if let Some(n) = self.npcs.iter_mut().find(|n| n.id == id) {
                n.x = x;
                n.y = y;
            }
        }
    }

    #[allow(clippy::too_many_arguments)]
    fn quest(
        &mut self,
        id: &str,
        name: &str,
        npc: &str,
        kind: &str,
        target: &str,
        count: u32,
        lv: u32,
        prereq: Option<&str>,
        exp: u64,
        gold: u64,
        items: &[(&str, u32)],
        desc: &str,
    ) {
        self.quest_order.push(id.into());
        self.quests.insert(
            id.into(),
            QuestDef {
                id: id.into(),
                name: name.into(),
                npc: npc.into(),
                desc: desc.into(),
                kind: kind.into(),
                target: target.into(),
                count,
                lv,
                repeat: false,
                prereq: prereq.map(|s| s.into()),
                exp,
                gold,
                items: items.iter().map(|(a, b)| (a.to_string(), *b)).collect(),
                done: String::new(),
                year: 0,
                event: String::new(),
                qtype: String::new(),
                map: String::new(),
                map_raw: String::new(),
                scene: false,
                faction: None,
                lines: vec![],
                codex: None,
                auto: false,
            },
        );
    }

    fn quests_init(&mut self) {
        self.quest("q1", "Bảng cáo thị", "luu_bi", "talk", "truong_phi", 1, 1, None, 50, 100, &[("binh_hp", 5)],
            "Khăn Vàng sắp kéo tới Trác Quận. Hãy đến gặp em ta là Trương Phi để nhập ngũ nghĩa quân.");
        self.quest("q2", "Luyện tay", "truong_phi", "kill", "tho_rung", 5, 1, Some("q1"), 100, 50, &[],
            "Ra đồng cỏ ngoài thành Trác Quận diệt 5 con Thỏ Rừng để luyện tay chân.");
        self.quest("q3", "Sói dữ hại dân", "luu_bi", "kill", "soi_xam", 8, 2, Some("q2"), 250, 0, &[("giay_vai", 1)],
            "Sói xám ở Rừng Đông thường xuống bắt gia súc. Hãy diệt 8 con.");
        self.quest("q4", "Chuẩn bị binh khí", "luu_bi", "gather", "quang_sat", 5, 3, Some("q3"), 200, 0, &[("da_cuong_hoa", 3)],
            "Nghĩa quân thiếu binh khí. Hãy đến Mỏ Đá Nam đào 5 Quặng Sắt.");
        self.quest("q5", "Rèn giáp ra trận", "luu_bi", "craft", "ao_giap_da", 1, 3, Some("q4"), 300, 0, &[],
            "Đem da thú đến Thợ rèn Mã, đúc một bộ Áo Giáp Da.");
        self.quest("q6", "Dẹp sơn tặc", "luu_bi", "kill", "son_tac", 10, 4, Some("q5"), 600, 300, &[],
            "Bọn sơn tặc ở Đồi Bắc nhân loạn cướp bóc. Hãy diệt 10 tên.");
        self.quest("q7", "Khăn vàng phủ đất", "luu_bi", "collect", "khan_vang", 10, 6, Some("q6"), 1000, 0, &[("ngua_nau", 1)],
            "Đột nhập Doanh trại Khăn Vàng phía Tây, thu 10 Khăn Vàng làm chứng.");
        self.quest("q8", "Trảm Trình Viễn Chí", "luu_bi", "kill", "trinh_vien_chi", 1, 10, Some("q7"), 3000, 2000, &[],
            "Trình Viễn Chí cầm đầu năm vạn quân Khăn Vàng. Hãy trảm hắn!");
        self.quest("qd1", "Diệt Khăn Vàng", "truong_phi", "kill", "khan_vang", 15, 6, None, 800, 200, &[],
            "Lính Khăn Vàng còn nhiều lắm! Diệt 15 tên rồi về uống rượu với ta.");
        self.quests.get_mut("qd1").unwrap().repeat = true;
    }

    fn recipes_init(&mut self) {
        let r = |id: &str, out: &str, gold: u64, lv: u32, need: &[(&str, u32)]| Recipe {
            id: id.into(),
            out: out.into(),
            qty: 1,
            gold,
            need: need.iter().map(|(a, b)| (a.to_string(), *b)).collect(),
            lv,
        };
        self.recipes = vec![
            r("r_ao_giap_da", "ao_giap_da", 100, 1, &[("da_thu", 8)]),
            r("r_binh_hp2", "binh_hp2", 10, 1, &[("thao_duoc", 3)]),
            r("r_nhan_dong", "nhan_dong", 200, 3, &[("quang_dong", 8)]),
            r("r_giay_da", "giay_da", 200, 5, &[("da_thu", 6)]),
            r("r_mu_sat", "mu_sat", 300, 6, &[("quang_sat", 10)]),
            r("r_dan_linh_chi", "dan_linh_chi", 50, 1, &[("linh_chi", 2), ("thao_duoc", 2)]),
            r("r_giap_sat", "giap_sat", 600, 8, &[("quang_sat", 20), ("da_thu", 5), ("huyen_thiet", 1)]),
            r("r_dao_tinh_cuong", "dao_tinh_cuong", 500, 8, &[("quang_sat", 15), ("go", 5), ("nanh_soi", 5), ("huyen_thiet", 2)]),
            r("r_quat_bat_quai", "quat_bat_quai", 500, 8, &[("go", 15), ("thao_duoc", 10), ("quang_dong", 5), ("huyen_thiet", 2)]),
            r("r_cung_truc", "cung_truc", 500, 8, &[("go", 15), ("nanh_soi", 8), ("da_thu", 5), ("huyen_thiet", 2)]),
            r("r_nhan_ngoc", "nhan_ngoc", 800, 8, &[("quang_dong", 15), ("nanh_soi", 10), ("ngoc_bich", 3)]),
            r("r_ngua_o", "ngua_o", 3000, 8, &[("go", 20), ("da_thu", 15), ("thao_duoc", 10), ("go_co_thu", 5)]),
            r("r_thanh_long_dao", "thanh_long_dao", 5000, 12, &[("huyet_ngoc", 1), ("huyen_thiet", 5), ("go_co_thu", 3)]),
            r("r_vu_phien", "vu_phien", 5000, 12, &[("huyet_ngoc", 1), ("huyen_thiet", 5), ("go_co_thu", 3)]),
            r("r_ban_vuong_cung", "ban_vuong_cung", 5000, 12, &[("huyet_ngoc", 1), ("huyen_thiet", 5), ("go_co_thu", 3)]),
        ];
    }

    pub fn npc(&self, id: &str) -> Option<&NpcDef> {
        self.npcs.iter().find(|n| n.id == id)
    }

    fn build_defs_json(&self) -> Value {
        let mut classes = Map::new();
        for (id, name, desc) in &self.classes {
            classes.insert(id.clone(), json!({"name": name, "desc": desc}));
        }
        let mut items = Map::new();
        for it in self.items.values() {
            items.insert(
                it.id.clone(),
                json!({
                    "name": it.name, "kind": it.kind, "cls": it.cls, "lv": it.lv, "stack": it.stack,
                    "price": it.price, "stats": it.stats.to_json(),
                    "heal_hp": it.heal_hp as i64, "heal_mp": it.heal_mp as i64, "heal_pct": it.heal_pct as i64,
                    "desc": it.desc, "color": it.color,
                    "tier": it.tier, "wtype": it.wtype, "icon": it.icon, "icon_alt": it.icon_alt,
                }),
            );
        }
        let mut skills = Map::new();
        for s in self.skills.values() {
            let mut sj = json!({
                "name": s.name, "cls": s.cls, "unlock": s.unlock, "mp": s.mp as i64, "cd": s.cd,
                "range": s.range as i64, "kind": s.kind, "radius": s.radius as i64, "mult": s.mult,
                "basic": s.basic, "desc": s.desc, "color": s.color,
            });
            // derived spec fields (icon, type, damage_type, cast_time, target_type, animation, effect_id...)
            if let (Some(o), Value::Object(m)) = (sj.as_object_mut(), crate::skillbar::skill_meta(s)) {
                o.extend(m);
            }
            skills.insert(s.id.clone(), sj);
        }
        let mut monsters = Map::new();
        for m in self.monsters.values() {
            monsters.insert(
                m.id.clone(),
                json!({"name": m.name, "lv": m.lv, "hp": m.hp as i64, "boss": m.boss, "elite": m.elite, "color": m.color,
                       "size": m.size, "proj": m.proj, "skill_fx": m.skill_fx}),
            );
        }
        let npcs: Vec<Value> = self
            .npcs
            .iter()
            .map(|n| {
                json!({"id": n.id, "name": n.name, "title": n.title, "x": n.x, "y": n.y,
                       "color": n.color, "services": n.services, "line": n.line, "map": n.map,
                       "sprite": if n.sprite.is_empty() { &n.id } else { &n.sprite }})
            })
            .collect();
        let mut quests = Map::new();
        for q in self.quests.values() {
            let items: Vec<Value> = q.items.iter().map(|(i, n)| json!([i, n])).collect();
            quests.insert(
                q.id.clone(),
                json!({
                    "name": q.name, "npc": q.npc, "desc": q.desc, "kind": q.kind, "target": q.target,
                    "count": q.count, "lv": q.lv, "repeat": q.repeat, "prereq": q.prereq, "prev": q.prereq, "done": q.done,
                    "year": q.year, "event": q.event, "qtype": q.qtype, "map": q.map, "map_raw": q.map_raw, "scene": q.scene,
                    "faction": q.faction, "codex": q.codex,
                    "rewards": {"exp": q.exp, "gold": q.gold, "items": items},
                }),
            );
        }
        let recipes: Vec<Value> = self
            .recipes
            .iter()
            .map(|r| {
                let need: Vec<Value> = r.need.iter().map(|(i, n)| json!([i, n])).collect();
                json!({"id": r.id, "out": r.out, "qty": r.qty, "gold": r.gold, "need": need, "lv": r.lv})
            })
            .collect();
        let mut shops = Map::new();
        for (id, list) in &self.shops {
            shops.insert(id.clone(), json!(list));
        }
        let mut nk = Map::new();
        for k in self.node_kinds.values() {
            nk.insert(
                k.id.clone(),
                json!({"name": k.name, "item": k.item, "color": k.color, "rare": k.rare, "charges": k.charges, "respawn": k.respawn}),
            );
        }
        json!({
            "classes": classes,
            "items": items,
            "skills": skills,
            "skill_order": self.skill_order,
            "monsters": monsters,
            "npcs": npcs,
            "quests": quests,
            "quest_order": self.quest_order,
            "recipes": recipes,
            "craft": crate::craft::defs_json(),
            "shops": shops,
            "nodes_kinds": nk,
            "enhance": {"max": ENH_MAX, "rates": ENH_RATES, "stone": ENH_STONE, "stone_high": ENH_STONE_HIGH, "high_from": ENH_HIGH_FROM, "gold": ENH_GOLD, "pct_per_plus": ENH_PCT},
            "guild": {"create_lv": GUILD_CREATE_LV, "create_gold": GUILD_CREATE_GOLD, "max_lv": GUILD_MAX_LV,
                      "exp": GUILD_EXP, "buff_pct": GUILD_BUFF_PCT},
            "market_tax_pct": MARKET_TAX_PCT,
            "su_ky": self.sk.defs_json(),
            "exp_table": self.exp_table,
            "max_lv": MAX_LV,
            "travel": self.travel.iter().map(|(m, n, lv, q)| json!({"map": m, "name": n, "min_lv": lv, "need_quest": q})).collect::<Vec<_>>(),
        })
    }
}

/// `map` JSON for one map (`welcome.map`, `map_change.map`).
pub fn build_map_json(m: &MapDef) -> Value {
    let pts_json = |pts: &[(f32, f32)]| -> Vec<Value> { pts.iter().map(|(x, y)| json!([x, y])).collect() };
    let zones: Vec<Value> = m
        .zones
        .iter()
        .map(|z| {
            let mut v = json!({"name": z.name, "rect": z.rect, "ground": z.ground});
            if !z.poly.is_empty() {
                v["poly"] = Value::Array(pts_json(&z.poly));
            }
            v
        })
        .collect();
    let deco: Vec<Value> = m.deco.iter().map(|(k, x, y)| json!({"k": k, "x": x, "y": y})).collect();
    let nodes: Vec<Value> = m.nodes.iter().map(|n| json!({"id": n.id, "kind": n.kind, "x": n.x, "y": n.y})).collect();
    let road_json = |r: &Road| json!({"k": r.kind, "w": r.w, "pts": pts_json(&r.pts)});
    let roads: Vec<Value> = m.roads.iter().map(road_json).collect();
    let water: Vec<Value> = m.water.iter().map(road_json).collect();
    let portals: Vec<Value> = m
        .portals
        .iter()
        .map(|p| json!({"id": p.id, "rect": p.rect, "to": p.to, "to_pos": [p.to_pos.0, p.to_pos.1], "label": p.label,
                       "min_lv": p.min_lv, "need_quest": p.need_quest}))
        .collect();
    // bãi quái (spawn zone): tâm, bán kính, số con — bản đồ nhỏ / bản đồ lớn vẽ vùng để người chơi tìm chỗ farm
    let camps: Vec<Value> = m
        .spawns
        .iter()
        .map(|s| json!({"mon": s.mon, "x": s.x, "y": s.y, "r": s.r, "n": s.count}))
        .collect();
    json!({
        "id": m.id, "name": m.name, "w": m.w, "h": m.h, "camps": camps,
        "spawn": [m.spawn.0, m.spawn.1], "safe": m.safe, "lv_range": [m.lv_range.0, m.lv_range.1],
        "region": m.region, "wall_skin": m.wall_skin,
        "zones": zones, "walls": m.walls, "wall_kinds": m.wall_kinds, "deco": deco, "nodes": nodes,
        "roads": roads, "water": water, "bridges": m.bridges, "portals": portals,
        "obstacles": m.col.json(), "nav": m.nav.json(),
    })
}

impl Default for Data {
    fn default() -> Self {
        Self::new()
    }
}

#[cfg(test)]
mod tests {
    #[test]
    fn map_json_size_with_nav() {
        let d = super::Data::new();
        for (m, j) in d.maps.iter().zip(d.map_json.iter()) {
            let all = j.to_string().len();
            let nav = j["nav"].to_string().len();
            let obs = j["obstacles"].to_string().len();
            println!("{}: map json {} B (nav {} B, obstacles {} B)", m.id, all, nav, obs);
            assert!(all < 400_000);
        }
    }
}

/// Bảng vùng che của prop: kind → [w, h, pad] (assets/occlude.json).
pub fn occlude() -> &'static HashMap<String, [f32; 3]> {
    static O: std::sync::OnceLock<HashMap<String, [f32; 3]>> = std::sync::OnceLock::new();
    O.get_or_init(|| {
        let v: Value = serde_json::from_str(include_str!("../assets/occlude.json")).expect("assets/occlude.json");
        v["props"]
            .as_object()
            .map(|o| {
                o.iter()
                    .filter_map(|(k, a)| {
                        let a = a.as_array()?;
                        let g = |i: usize| a.get(i).and_then(|x| x.as_f64()).unwrap_or(0.0) as f32;
                        Some((k.clone(), [g(0), g(1), g(2)]))
                    })
                    .collect()
            })
            .unwrap_or_default()
    })
}
