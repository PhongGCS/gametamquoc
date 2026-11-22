//! Sử Ký — nhiệm vụ theo năm 184–280 đọc từ `server/content/su_ky` (docs/su_ky/DINH_DANG_DU_LIEU.md).
//!
//! * `load` (lúc khởi động, trong `Data::new`): nạp `quests/*.tsv` (19 cột), `reg/*/*.tsv`, `codex/*.md`.
//!   Nhiệm vụ trùng mã nhiệm vụ cũ trong code (q1, q2_xx, sp…, qd…) → bản TSV thay bản code (giữ vị trí trong
//!   `quest_order`, tiến độ đã lưu theo mã vẫn đúng). Lỗi dữ liệu → log `file:dòng`, bỏ qua nhiệm vụ đó.
//! * Loại mới: reach · defend · escort · duel · choose (chạy ở `World::sk_tick`, gói tin trong docs/PROTOCOL.md).
//! * "Cảnh" (`scene=1`, kiểu kill / duel / collect) — BẢN SAO MAP (T5, docs/PROTOCOL.md §5b): ra khỏi vùng an toàn
//!   trên map nhiệm vụ (hoặc gói `scene_enter`) → vào một instance riêng (`Channel.scene`) dựng từ map gốc, không có
//!   quái thường; quái nhiệm vụ sinh riêng theo cấp người chơi. Xong / hủy / `scene_leave` → về chỗ cũ (map, kênh, x, y).
//!   Chết trong cảnh → hồi sinh tại chỗ vào cảnh, tiến độ về 0 (làm lại ngay). Chưa có tổ đội: mỗi người một bản.
//!   Instance trống được giữ lại dùng lần sau (`World.scene_free`). Kiểu khác có `scene=1` (talk / reach / defend…) chạy trên map chung.
//!
//! Vị trí: `content/su_ky/placements.tsv` (184–280 đủ: NPC / điểm / hộ tống / node / đồ vật biến thể; 193–280 sinh bằng
//! test bỏ qua `gen::gen_placements` rồi chép vào file); NPC đã có thêm chỗ đứng ở map khác bằng dòng `npc` (không cần reg).
//! Mã không có trong file → đặt tự động. Toạ độ tay bị chặn → dời + `SkData.place_warn` (test `su_ky_*_playable` đòi rỗng).
//!
//! Map: 5 map Sử Ký 184–192 có thật (mapgen/v8.rs). Biến thể `map@x` → `VARIANT_HOST` hoặc map gốc.
//! TẠM (năm 193+, art/su_ky/GODOT_TASKS.md):
//! * Map chưa có trong game → map có sẵn gần nhất (`NEW_MAPS`).
//! * Quái mới chưa có MonDef → quái tạm theo công thức chung (`placeholder_mon`). 184–192: MonDef thật trong data/gd2.rs.
//! * Vật phẩm thu thập không có nguồn → đưa luôn khi nhận; chế vật phẩm mới chưa có công thức → xong ngay khi nhận
//!   (`QuestDef.auto`). 184–280: không còn nhiệm vụ nào như vậy (món chế thiếu công thức → công thức `r_sk_<mã>` tự sinh).
//! * Quái đánh vào điểm giữ / đoàn hộ tống / quái rơi vật phẩm thu thập: `SkData.mob` (quái kill cùng sự kiện / quái rơi).

use crate::data::{gd2, Data, DropDef, MonDef, NodeDef, NodeKind, NpcDef, QuestDef, St, C_COMMON};
use crate::world::{dist, vs, vu, World};
use rand::Rng;
use serde_json::{json, Map, Value};
use std::collections::{BTreeMap, HashMap, HashSet};
use std::path::{Path, PathBuf};
use std::sync::{Mutex, OnceLock};

pub const COLS: [&str; 19] = [
    "id", "year", "event", "type", "name", "npc", "kind", "target", "count", "map", "scene", "lv", "prereq", "rk", "items",
    "faction", "desc", "done", "lines",
];

/// Map mới chưa có trong game → map có sẵn gần nhất về địa lý / giai đoạn (TẠM, đến khi làm map thật — T15).
pub const NEW_MAPS: &[(&str, &str)] = &[
    ("khan_vang", "trai_khan_vang"),
];

/// Biến thể `map@x` dựng trên map khác map gốc (map gốc ở vùng cấp quá cao so với nhiệm vụ / không hợp cảnh):
/// Hiện Sơn (gần Tương Dương) → rừng trúc phía nam Uyển Thành; Giới Kiều → bến sông phía đông Dịch Kinh.
/// Biến thể khác → map gốc (đồ vật đặc trưng đặt ở một khu riêng, dòng `prop` trong placements.tsv).
pub const VARIANT_HOST: &[(&str, &str)] = &[("rung_ba_thuc@hien_son", "uyen_thanh"), ("ben_dien_tan@gioi_kieu", "dich_kinh")];

/// Bán kính vào điểm reach / giữ điểm defend; rời quá `DEFEND_LEAVE` × r thì giữ lại từ đầu.
pub const POINT_R: f32 = 180.0;
const DEFEND_LEAVE: f32 = 2.5;
const ESCORT_SPEED: f32 = 75.0;
const ESCORT_FOLLOW: f32 = 320.0;
const ESCORT_START: f32 = 200.0;
const ESCORT_HP: f32 = 1000.0;

pub struct SkPoint {
    pub id: String,
    pub map: String,
    pub map_raw: String,
    pub x: f32,
    pub y: f32,
    pub r: f32,
    pub desc: String,
}

pub struct SkEscort {
    pub id: String,
    pub who: String,
    pub map: String,
    pub map_raw: String,
    pub from: (f32, f32),
    pub to: (f32, f32),
    /// Đường đi (điểm mốc, không gồm `from`).
    pub path: Vec<(f32, f32)>,
    pub note: String,
}

pub struct SkChoice {
    pub id: String,
    pub question: String,
    pub options: Vec<String>,
    pub answer: usize,
    pub explain: String,
}

pub struct SkPage {
    pub year: u16,
    pub title: String,
    pub text: String,
}

#[derive(Default)]
pub struct SkData {
    pub points: HashMap<String, SkPoint>,
    pub escorts: HashMap<String, SkEscort>,
    pub choices: HashMap<String, SkChoice>,
    /// `sk_<năm>` → trang.
    pub codex: BTreeMap<String, SkPage>,
    /// Tên hiển thị của mọi mã NPC trong reg (kể cả NPC đã có trong game) — cho người nói trong `lines`.
    pub names: HashMap<String, String>,
    /// Quái có bãi trên map thường (quái khác phải sinh riêng cho người nhận nhiệm vụ).
    pub spawned: HashSet<String>,
    /// Số nhiệm vụ nạp từ TSV / bị bỏ qua (lỗi dữ liệu).
    pub loaded: usize,
    pub skipped: Vec<String>,
    pub dir: Option<PathBuf>,
    /// Toạ độ đặt tay (placements.tsv) bị chặn / không tới được → đã dời (mã, lý do). Test yêu cầu rỗng.
    pub place_warn: Vec<String>,
    /// Mã đã đặt tay (`npc:id@map_raw`, `point:id`, `escort:id`, `node:id`).
    pub placed: HashSet<String>,
    /// Quái của nhiệm vụ defend / escort (đánh vào điểm / đoàn) và collect (quái rơi vật phẩm): nhiệm vụ → mã quái.
    pub mob: HashMap<String, String>,
}

impl SkData {
    pub fn speaker_name(&self, data: &Data, sp: &str) -> String {
        data.npc(sp).map(|n| n.name.clone()).or_else(|| self.names.get(sp).cloned()).unwrap_or_else(|| sp.to_string())
    }

    /// `defs.su_ky` — điểm, hộ tống, câu hỏi (không có đáp án), mục lục Sử Ký.
    pub fn defs_json(&self) -> Value {
        let mut pts = Map::new();
        for p in self.points.values() {
            pts.insert(p.id.clone(), json!({"map": p.map, "map_raw": p.map_raw, "x": p.x.round(), "y": p.y.round(), "r": p.r, "desc": p.desc}));
        }
        let mut esc = Map::new();
        for e in self.escorts.values() {
            esc.insert(
                e.id.clone(),
                json!({"who": e.who, "map": e.map, "map_raw": e.map_raw, "from": [e.from.0.round(), e.from.1.round()],
                       "to": [e.to.0.round(), e.to.1.round()], "note": e.note}),
            );
        }
        let mut ch = Map::new();
        for c in self.choices.values() {
            ch.insert(c.id.clone(), json!({"question": c.question, "options": c.options}));
        }
        let codex: Vec<Value> = self.codex.iter().map(|(id, p)| json!({"id": id, "year": p.year, "title": p.title})).collect();
        json!({"points": pts, "escorts": esc, "choices": ch, "codex": codex})
    }
}

/// Thư mục `content/su_ky`: $SU_KY_DIR, ./content/su_ky (Docker WORKDIR /app), ./server/content/su_ky,
/// cạnh file chạy, rồi thư mục mã nguồn lúc build (cargo run / cargo test).
pub fn content_dir() -> Option<PathBuf> {
    let mut c: Vec<PathBuf> = vec![];
    if let Ok(d) = std::env::var("SU_KY_DIR") {
        c.push(d.into());
    }
    c.push("content/su_ky".into());
    c.push("server/content/su_ky".into());
    if let Ok(exe) = std::env::current_exe() {
        if let Some(d) = exe.parent() {
            c.push(d.join("content/su_ky"));
            c.push(d.join("../../content/su_ky"));
        }
    }
    c.push(Path::new(env!("CARGO_MANIFEST_DIR")).join("content/su_ky"));
    c.into_iter().find(|p| p.join("quests").is_dir())
}

/// Đọc TSV: (số dòng 1-based, các ô). Bỏ dòng tiêu đề.
fn tsv(path: &Path) -> Vec<(usize, Vec<String>)> {
    let Ok(s) = std::fs::read_to_string(path) else {
        eprintln!("[su_ky] không đọc được {}", path.display());
        return vec![];
    };
    s.lines()
        .enumerate()
        .skip(1)
        .filter(|(_, l)| !l.trim().is_empty())
        .map(|(i, l)| (i + 1, l.trim_end_matches('\r').split('\t').map(|c| c.trim().to_string()).collect()))
        .collect()
}

fn files(dir: &Path, ext: &str) -> Vec<PathBuf> {
    let mut v: Vec<PathBuf> = std::fs::read_dir(dir)
        .map(|rd| rd.filter_map(|e| e.ok()).map(|e| e.path()).filter(|p| p.extension().map(|x| x == ext).unwrap_or(false)).collect())
        .unwrap_or_default();
    v.sort();
    v
}

fn col<'a>(r: &'a [String], i: usize) -> &'a str {
    r.get(i).map(|s| s.as_str()).unwrap_or("")
}

/// Mã map trong TSV → map có thật. Biến thể `map@x` → map gốc; map mới → `NEW_MAPS`; không biết → thành Trác Quận.
pub fn map_alias(d: &Data, raw: &str) -> String {
    if let Some((_, h)) = VARIANT_HOST.iter().find(|(v, _)| *v == raw.trim()) {
        if d.map_idx(h).is_some() {
            return h.to_string();
        }
    }
    let base = raw.split('@').next().unwrap_or("").trim();
    if base.is_empty() {
        return String::new();
    }
    if d.map_idx(base).is_some() {
        return base.to_string();
    }
    if let Some((_, to)) = NEW_MAPS.iter().find(|(f, _)| *f == base) {
        if d.map_idx(to).is_some() {
            return to.to_string();
        }
    }
    crate::mapgen::TOWN_ID.to_string()
}

#[derive(Clone, Copy, PartialEq)]
enum Spot {
    Npc,
    Point,
    Node,
    Far,
}

/// Đặt tự động (TẠM): vòng tròn quanh tâm khu an toàn (NPC) hoặc điểm vào map, chọn chỗ không chặn, đi tới được
/// từ điểm vào map, cách các chỗ đã đặt.
#[derive(Default)]
struct Placer {
    reach: HashMap<usize, Vec<bool>>,
    used: HashMap<usize, Vec<(f32, f32, Spot)>>,
    seq: HashMap<(usize, u8), u32>,
}

impl Placer {
    fn place(&mut self, d: &Data, mi: usize, kind: Spot) -> (f32, f32) {
        let m = &d.maps[mi];
        let reach = self.reach.entry(mi).or_insert_with(|| m.nav.flood(m.nav.cell_of(m.spawn.0, m.spawn.1)));
        let used = self.used.entry(mi).or_insert_with(|| {
            let mut v: Vec<(f32, f32, Spot)> = d.npcs.iter().filter(|n| n.map == m.id).map(|n| (n.x, n.y, Spot::Npc)).collect();
            v.extend(m.nodes.iter().map(|n| (n.x, n.y, Spot::Node)));
            v
        });
        let k = kind as u8;
        let n = self.seq.entry((mi, k)).or_insert(0);
        *n += 1;
        let (cx, cy) = if kind == Spot::Npc && m.safe[2] > 0.0 {
            (m.safe[0] + m.safe[2] / 2.0, m.safe[1] + m.safe[3] / 2.0)
        } else {
            m.spawn
        };
        let (r0, sep) = match kind {
            Spot::Npc => (140.0, 90.0),
            Spot::Point => (450.0, 260.0),
            Spot::Node => (320.0, 140.0),
            Spot::Far => (1100.0, 260.0),
        };
        let mut r = r0;
        while r < 4000.0 {
            for a in 0..24 {
                let ang = (a as f32 + *n as f32 * 0.37) / 24.0 * std::f32::consts::TAU;
                let (x, y) = (cx + ang.cos() * r, cy + ang.sin() * r);
                if x < 80.0 || y < 80.0 || x > m.w - 80.0 || y > m.h - 80.0 {
                    continue;
                }
                if m.blocked(x, y, 30.0) || m.portal_at(x, y).is_some() || !m.nav.reach_near(reach, x, y, 40.0) {
                    continue;
                }
                if kind != Spot::Npc && m.in_safe(x, y) {
                    continue;
                }
                if used.iter().any(|(ux, uy, _)| dist(*ux, *uy, x, y) < sep) {
                    continue;
                }
                used.push((x, y, kind));
                return (x.round(), y.round());
            }
            r += 45.0;
        }
        eprintln!("[su_ky] {}: không tìm được chỗ đặt — dùng điểm vào map", m.id);
        m.spawn
    }
}

/// Vai NPC để chọn chỗ đứng hợp vai (`RolePlacer`).
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Role {
    /// Tướng / quan / mưu sĩ / vua: phủ, cung, lầu trong thành; không có thì trướng trong doanh.
    Lord,
    /// Lính: cổng, doanh trại, cờ, giá binh khí.
    Soldier,
    /// Thuyền nhân / ngư dân: bến, thuyền, bờ nước.
    Boat,
    /// Dân: chợ, kho, ruộng, làng.
    Folk,
}

/// Vai theo tên + danh hiệu + cột `role` của reg/npcs.tsv.
pub fn npc_role(name: &str, title: &str, role: &str) -> Role {
    let t = format!(" {} {} ", name, title).to_lowercase().replace([',', '(', ')', '·'], " ");
    let words: Vec<&str> = t.split_whitespace().collect();
    let has = |ws: &[&str]| ws.iter().any(|w| if w.contains(' ') { t.contains(w) } else { words.contains(w) });
    if has(&["thuyền", "đò", "bến", "chài", "ngư", "lái đò", "thủy thủ", "phu thuyền", "lái buôn sông"]) {
        Role::Boat
    } else if has(&["lính", "binh", "gác", "thám", "hiệu úy", "đội trưởng", "đô úy", "quân hầu", "thân vệ", "vệ sĩ", "kỵ", "trinh sát", "lính gác", "đội"]) {
        Role::Soldier
    } else if role == "nguoi_dan"
        || title.is_empty()
        || has(&["dân", "lão", "bà", "ông", "nông", "thương", "buôn", "thợ", "tiểu nhị", "chủ quán", "đồng tử", "tiều", "phu", "mục đồng", "thầy thuốc", "lang", "cô", "nữ", "người", "kẻ", "hương", "phú thương", "nho sinh", "ẩn sĩ", "đạo sĩ", "sư"])
    {
        Role::Folk
    } else {
        Role::Lord
    }
}

/// Đặt NPC theo vai (đặt tự động lúc nạp, trước khu phố): neo = đồ vật trên map hợp vai (ngoài dải "Khu phố"),
/// chỗ đứng quanh neo không chặn, đi tới được, xa bãi quái, cách NPC khác. Không có chỗ → None (rơi về khu phố).
#[derive(Default)]
pub struct RolePlacer {
    reach: HashMap<usize, Vec<bool>>,
    used: HashMap<usize, Vec<(f32, f32)>>,
    /// Số NPC đã đặt ở mỗi neo (map, neo) — rải đều, mỗi neo tối đa 2.
    load: HashMap<(usize, i32, i32), u32>,
}

impl RolePlacer {
    fn kinds(r: Role) -> &'static [&'static str] {
        match r {
            Role::Lord => &["palace", "yamen", "tower", "stone_lions", "censer", "bronze_ding", "stele", "pavilion", "treasure", "altar", "throne", "shrine", "CITY"],
            Role::Soldier => &["gate", "tent", "yurt", "banner", "flag", "weapon_rack", "rampart", "palisade", "watchtower", "stakes", "spears", "PORTAL"],
            Role::Boat => &["jetty", "boat", "mooring", "warship", "fish_rack", "fish_traps", "cargo", "WATER"],
            Role::Folk => &["market_stall", "store", "haystack", "scarecrow", "rice_bund", "hut", "granary", "crates", "basket", "firewood", "tea_bushes", "bundles", "grain", "well", "house", "CITY"],
        }
    }
    fn anchors(d: &Data, mi: usize, r: Role) -> Vec<(f32, f32)> {
        let m = &d.maps[mi];
        let kp: Vec<[f32; 4]> = m.zones.iter().filter(|z| z.name == "Khu phố").map(|z| z.rect).collect();
        let in_kp = |x: f32, y: f32| kp.iter().any(|r| x >= r[0] && y >= r[1] && x <= r[0] + r[2] && y <= r[1] + r[3]);
        let mut out = vec![];
        for k in Self::kinds(r) {
            match *k {
                "PORTAL" => out.extend(m.portals.iter().map(|p| (p.rect[0] + p.rect[2] / 2.0, p.rect[1] + p.rect[3] / 2.0))),
                "WATER" => out.extend(m.water.iter().flat_map(|w| w.pts.iter().step_by(3).copied())),
                // trong thành (vùng nhỏ hơn nửa map, không phải khu phố): lưới 320 px
                "CITY" => {
                    for z in m.zones.iter().filter(|z| z.name != "Khu phố" && z.rect[2] * z.rect[3] < m.w * m.h * 0.5) {
                        let mut y = z.rect[1] + 200.0;
                        while y < z.rect[1] + z.rect[3] - 150.0 {
                            let mut x = z.rect[0] + 200.0;
                            while x < z.rect[0] + z.rect[2] - 150.0 {
                                out.push((x, y));
                                x += 320.0;
                            }
                            y += 320.0;
                        }
                    }
                }
                _ => out.extend(m.deco.iter().filter(|(dk, _, _)| dk.contains(k) && !dk.contains("burnt") && !dk.contains("wreck")).map(|(_, x, y)| (*x, *y))),
            }
        }
        out.retain(|&(x, y)| !in_kp(x, y));
        out
    }
    fn ok(&mut self, d: &Data, mi: usize, x: f32, y: f32) -> bool {
        let m = &d.maps[mi];
        let rc = self.reach.entry(mi).or_insert_with(|| m.nav.flood(m.nav.cell_of(m.spawn.0, m.spawn.1)));
        if !(x > 100.0 && y > 100.0 && x < m.w - 100.0 && y < m.h - 100.0) || m.blocked(x, y, 30.0) || m.portal_at(x, y).is_some() || !m.nav.reach_near(rc, x, y, 40.0) {
            return false;
        }
        if m.col.obs.iter().any(|o| o.shape.hits(x, y, 26.0)) || m.spawns.iter().any(|s| dist(s.x, s.y, x, y) < s.r + 260.0) {
            return false;
        }
        let used = self.used.entry(mi).or_insert_with(|| {
            let mut v: Vec<(f32, f32)> = d.npcs.iter().filter(|n| n.map == m.id).map(|n| (n.x, n.y)).collect();
            v.extend(m.nodes.iter().map(|n| (n.x, n.y)));
            v
        });
        !used.iter().any(|(ux, uy)| dist(*ux, *uy, x, y) < 110.0)
    }
    /// Giữ chỗ (NPC đặt tay) để NPC tự động không đứng chen.
    pub fn reserve(&mut self, d: &Data, mi: usize, x: f32, y: f32) {
        let m = &d.maps[mi];
        self.used
            .entry(mi)
            .or_insert_with(|| {
                let mut v: Vec<(f32, f32)> = d.npcs.iter().filter(|n| n.map == m.id).map(|n| (n.x, n.y)).collect();
                v.extend(m.nodes.iter().map(|n| (n.x, n.y)));
                v
            })
            .push((x, y));
    }
    /// Chỗ đứng cho NPC `id` vai `r` trên map `mi`.
    pub fn place(&mut self, d: &Data, mi: usize, id: &str, r: Role) -> Option<(f32, f32)> {
        let order: &[Role] = match r {
            Role::Lord => &[Role::Lord, Role::Soldier],
            Role::Soldier => &[Role::Soldier, Role::Lord],
            Role::Boat => &[Role::Boat, Role::Folk],
            Role::Folk => &[Role::Folk],
        };
        let h = id.bytes().fold(7u32, |a, b| a.wrapping_mul(31).wrapping_add(b as u32));
        for (pass, &rr) in order.iter().enumerate() {
            let mut an = Self::anchors(d, mi, rr);
            if an.is_empty() {
                continue;
            }
            let n = an.len();
            an.rotate_left(h as usize % n);
            for cap in 1..=3u32 {
                for &(ax, ay) in an.iter() {
                    let key = (mi, ax as i32, ay as i32);
                    if self.load.get(&key).copied().unwrap_or(0) >= cap {
                        continue;
                    }
                    let mut rad = 70.0;
                    while rad <= 230.0 {
                        for a in 0..16 {
                            let ang = (a as f32 + (h % 16) as f32 * 0.5 + pass as f32) / 16.0 * std::f32::consts::TAU;
                            let (x, y) = (ax + ang.cos() * rad, ay + ang.sin().abs() * rad * if a % 2 == 0 { 1.0 } else { -0.6 });
                            if self.ok(d, mi, x, y) {
                                *self.load.entry(key).or_insert(0) += 1;
                                self.used.get_mut(&mi).unwrap().push((x, y));
                                return Some((x.round(), y.round()));
                            }
                        }
                        rad += 40.0;
                    }
                    // neo không còn chỗ: đánh dấu đầy
                    self.load.insert(key, 99);
                }
            }
        }
        None
    }
}

/// Một dòng placements.tsv: kind, id, map (mã thô như trong reg), x, y, x2, y2.
struct Place {
    x: f32,
    y: f32,
    x2: f32,
    y2: f32,
}

/// `content/su_ky/placements.tsv`: (kind, id, map thô) → các toạ độ (node có thể nhiều dòng); dòng `prop` riêng.
fn read_placements(dir: &Path) -> (HashMap<(String, String, String), Vec<Place>>, Vec<(String, String, f32, f32)>) {
    let mut m: HashMap<(String, String, String), Vec<Place>> = HashMap::new();
    let mut props = vec![];
    for (line, c) in tsv(&dir.join("placements.tsv")) {
        let f = |i: usize| col(&c, i).parse::<f32>().ok();
        let (kind, id, map) = (col(&c, 0), col(&c, 1), col(&c, 2));
        if kind.is_empty() || kind.starts_with('#') {
            continue;
        }
        let (Some(x), Some(y)) = (f(3), f(4)) else {
            eprintln!("[su_ky] placements.tsv:{line}: thiếu x / y");
            continue;
        };
        if kind == "prop" {
            props.push((id.to_string(), map.to_string(), x, y));
            continue;
        }
        let p = Place { x, y, x2: f(5).unwrap_or(x), y2: f(6).unwrap_or(y) };
        let key_map = if kind == "npc" { map.to_string() } else { String::new() };
        m.entry((kind.to_string(), id.to_string(), key_map)).or_default().push(p);
    }
    (m, props)
}

/// Toạ độ đặt tay hợp lệ: không chặn (bán kính `r`), ngoài cổng, đi tới được từ điểm vào map. Không hợp lệ → điểm
/// hợp lệ gần nhất (vòng xoắn tới 500 px) + ghi `warn`.
fn snap(d: &Data, reach: &mut HashMap<usize, Vec<bool>>, mi: usize, x: f32, y: f32, r: f32, what: &str, warn: &mut Vec<String>) -> (f32, f32) {
    let m = &d.maps[mi];
    let rc = reach.entry(mi).or_insert_with(|| m.nav.flood(m.nav.cell_of(m.spawn.0, m.spawn.1)));
    let ok = |x: f32, y: f32| {
        x > 60.0 && y > 60.0 && x < m.w - 60.0 && y < m.h - 60.0 && !m.blocked(x, y, r) && m.portal_at(x, y).is_none() && m.nav.reach_near(rc, x, y, 40.0)
    };
    if ok(x, y) {
        return (x, y);
    }
    let mut rr = 20.0;
    while rr <= 500.0 {
        for a in 0..24 {
            let ang = a as f32 / 24.0 * std::f32::consts::TAU;
            let (px, py) = ((x + ang.cos() * rr).round(), (y + ang.sin() * rr).round());
            if ok(px, py) {
                warn.push(format!("{what} ({x}, {y}) trên {} bị chặn / không tới được → dời ({px}, {py})", m.id));
                return (px, py);
            }
        }
        rr += 20.0;
    }
    warn.push(format!("{what} ({x}, {y}) trên {}: không tìm được chỗ hợp lệ", m.id));
    (x, y)
}

struct Row {
    file: String,
    line: usize,
    c: Vec<String>,
}

impl Row {
    fn loc(&self) -> String {
        format!("{}:{}", self.file, self.line)
    }
    fn g(&self, name: &str) -> &str {
        let i = COLS.iter().position(|c| *c == name).unwrap();
        col(&self.c, i)
    }
}

/// Nạp toàn bộ Sử Ký vào `d` (gọi trong `Data::new` sau khi có quái / NPC / vật phẩm / node / map).
pub fn load(d: &mut Data) {
    let Some(dir) = content_dir() else {
        eprintln!("[su_ky] không thấy thư mục content/su_ky (đặt SU_KY_DIR) — bỏ qua Sử Ký");
        return;
    };
    let mut sk = SkData { dir: Some(dir.clone()), ..Default::default() };
    for m in &d.maps {
        for s in &m.spawns {
            sk.spawned.insert(s.mon.clone());
        }
    }
    let mut aliased: BTreeMap<String, String> = BTreeMap::new();
    let mut alias = |d: &Data, raw: &str| -> String {
        let to = map_alias(d, raw);
        if !raw.is_empty() && raw != to {
            aliased.entry(raw.to_string()).or_insert_with(|| to.clone());
        }
        to
    };

    // ---- 1. đọc nhiệm vụ
    let mut rows: Vec<Row> = vec![];
    for f in files(&dir.join("quests"), "tsv") {
        let fname = format!("quests/{}", f.file_name().unwrap().to_string_lossy());
        for (line, c) in tsv(&f) {
            if c.len() < 18 || c.len() > 19 {
                eprintln!("[su_ky] {fname}:{line}: {} cột (cần 19) — bỏ qua", c.len());
                sk.skipped.push(format!("{fname}:{line}"));
                continue;
            }
            rows.push(Row { file: fname.clone(), line, c });
        }
    }

    // ---- 2. quái mới (TẠM): mã kill / duel chưa có MonDef
    let mut new_mons: BTreeMap<String, (u32, &str)> = BTreeMap::new();
    for r in &rows {
        let k = r.g("kind");
        if k != "kill" && k != "duel" {
            continue;
        }
        let t = r.g("target");
        if t.is_empty() || d.monsters.contains_key(t) {
            continue;
        }
        let lv: u32 = r.g("lv").parse().unwrap_or(1);
        let rank = if k == "duel" || r.g("rk") == "boss" { "boss" } else if r.g("rk") == "elite" { "elite" } else { "normal" };
        let e = new_mons.entry(t.to_string()).or_insert((lv, rank));
        e.0 = e.0.min(lv);
        if rank == "boss" || (rank == "elite" && e.1 == "normal") {
            e.1 = rank;
        }
    }
    for (id, (lv, rank)) in &new_mons {
        d.monsters.insert(id.clone(), gd2::placeholder_mon(id, *lv, rank));
    }

    // ---- 3. reg
    let reg_dirs: Vec<PathBuf> = {
        let mut v: Vec<PathBuf> = std::fs::read_dir(dir.join("reg")).map(|rd| rd.filter_map(|e| e.ok()).map(|e| e.path()).filter(|p| p.is_dir()).collect()).unwrap_or_default();
        v.sort();
        v
    };
    let reg = |name: &str| -> Vec<(String, usize, Vec<String>)> {
        let mut out = vec![];
        for rd in &reg_dirs {
            let f = rd.join(name);
            if f.exists() {
                let fname = format!("reg/{}/{}", rd.file_name().unwrap().to_string_lossy(), name);
                for (l, c) in tsv(&f) {
                    if !col(&c, 0).is_empty() {
                        out.push((fname.clone(), l, c));
                    }
                }
            }
        }
        out
    };
    let mut placer = Placer::default();
    // ---- 3a. đặt tay (placements.tsv): đồ vật biến thể map@x trước (đổi va chạm / đường đi), rồi NPC / điểm / node
    let (places, props) = read_placements(&dir);
    let mut prop_maps: HashSet<usize> = HashSet::new();
    for (k, map_raw, x, y) in &props {
        let map = alias(d, map_raw);
        let Some(mi) = d.map_idx(&map) else { continue };
        d.maps[mi].deco.push((k.clone(), *x, *y));
        prop_maps.insert(mi);
    }
    for mi in prop_maps {
        let id = d.maps[mi].id.clone();
        d.maps[mi].build_nav(&crate::mapgen::npc_points(&id));
    }
    let mut reach: HashMap<usize, Vec<bool>> = HashMap::new();
    let mut warn: Vec<String> = vec![];
    let old_npcs: HashSet<String> = d.npcs.iter().map(|n| n.id.clone()).collect();
    let (mut n_npc, mut n_item, mut n_node) = (0, 0, 0);
    // khu phố: map có nhiều NPC đặt tự động (không có dòng đặt tay) được nới về phía Nam, mỗi NPC một chỗ (district.rs)
    let important = |c: &[String]| {
        let (title, role) = (col(c, 2), col(c, 4));
        !(title.is_empty() || role == "nguoi_dan" || title.starts_with("Lính") || title.starts_with("Dân"))
    };
    // NPC tự động: chỗ hợp vai trước (phủ / doanh / bến / chợ…), khu phố chỉ cho NPC không còn chỗ hợp vai
    let mut roles = RolePlacer::default();
    let mut role_pos: HashMap<(String, String), (f32, f32)> = HashMap::new();
    let mut hand_npcs: Vec<(&(String, String, String), &Vec<Place>)> = places.iter().filter(|((k, _, _), _)| k == "npc").collect();
    hand_npcs.sort_by(|a, b| a.0.cmp(b.0));
    for ((_, _, mr), v) in hand_npcs {
        if let (Some(mi), Some(p)) = (d.map_idx(&alias(d, mr)), v.first()) {
            roles.reserve(d, mi, p.x, p.y);
        }
    }
    for (_, _, c) in reg("npcs.tsv") {
        let (id, map_raw) = (col(&c, 0), col(&c, 3));
        if old_npcs.contains(id) || places.contains_key(&("npc".to_string(), id.to_string(), map_raw.to_string())) || role_pos.contains_key(&(id.to_string(), map_raw.to_string())) {
            continue;
        }
        let map = alias(d, map_raw);
        let Some(mi) = d.map_idx(&map) else { continue };
        if d.npcs.iter().any(|n| n.id == id && n.map == map) || role_pos.iter().any(|((i, mr), _)| i == id && alias(d, mr) == map) {
            continue;
        }
        if let Some(p) = roles.place(d, mi, id, npc_role(col(&c, 1), col(&c, 2), col(&c, 4))) {
            role_pos.insert((id.to_string(), map_raw.to_string()), p);
        }
    }
    let mut want: BTreeMap<usize, (usize, usize, HashSet<String>)> = BTreeMap::new();
    for (_, _, c) in reg("npcs.tsv") {
        let (id, map_raw) = (col(&c, 0), col(&c, 3));
        // khu phố giữ cỡ như cũ (toạ độ đặt tay ở dải này vẫn đúng); NPC có chỗ hợp vai không lấy chỗ ở đây
        if old_npcs.contains(id) || places.contains_key(&("npc".to_string(), id.to_string(), map_raw.to_string())) {
            continue;
        }
        let Some(mi) = d.map_idx(&alias(d, map_raw)) else { continue };
        let e = want.entry(mi).or_default();
        if e.2.insert(id.to_string()) {
            if important(&c) {
                e.0 += 1;
            } else {
                e.1 += 1;
            }
        }
    }
    let mut slots: HashMap<usize, crate::district::Slots> = HashMap::new();
    for (mi, (ni, nc, _)) in want {
        if ni + nc >= 3 {
            println!("[su_ky] khu phố {}: {} nhà + {} chỗ phố", d.maps[mi].id, ni, nc);
            slots.insert(mi, crate::district::build(d, mi, ni, nc));
        }
    }
    reach.clear();
    // NPC: gộp trùng (id, map đã ánh xạ); NPC đã có trong game giữ chỗ cũ
    for (_, _, c) in reg("npcs.tsv") {
        let (id, name, title, map_raw) = (col(&c, 0), col(&c, 1), col(&c, 2), col(&c, 3));
        sk.names.entry(id.to_string()).or_insert_with(|| name.to_string());
        let hand = places.get(&("npc".to_string(), id.to_string(), map_raw.to_string())).and_then(|v| v.first());
        // NPC đã có trong game: giữ chỗ cũ; chỉ thêm bản ở map khác khi có toạ độ đặt tay
        if old_npcs.contains(id) && hand.is_none() {
            continue;
        }
        let map = alias(d, map_raw);
        let Some(mi) = d.map_idx(&map) else { continue };
        if hand.is_none() && d.npcs.iter().any(|n| n.id == id && n.map == map) {
            continue;
        }
        let (x, y) = match hand {
            Some(p) => {
                sk.placed.insert(format!("npc:{id}@{map_raw}"));
                snap(d, &mut reach, mi, p.x, p.y, 24.0, &format!("NPC {id}@{map_raw}"), &mut warn)
            }
            None if role_pos.contains_key(&(id.to_string(), map_raw.to_string())) => role_pos[&(id.to_string(), map_raw.to_string())],
            None => match slots.get_mut(&mi).and_then(|sl| sl.take(important(&c))) {
                Some(p) => p,
                None => placer.place(d, mi, Spot::Npc),
            },
        };
        if let Some(n) = d.npcs.iter_mut().find(|n| n.id == id && n.map == map && n.x == x && n.y == y) {
            n.title = title.to_string();
            continue;
        }
        let orig = d.npcs.iter().find(|n| n.id == id);
        let sprite = orig.map(|n| if n.sprite.is_empty() { n.id.clone() } else { n.sprite.clone() }).unwrap_or_default();
        let color = orig.map(|n| n.color.clone()).unwrap_or_else(|| "#2E8B57".into());
        let nm = orig.map(|n| n.name.clone()).unwrap_or_else(|| name.to_string());
        d.npcs.push(NpcDef {
            id: id.into(),
            name: nm,
            title: if title.is_empty() { "Nhiệm vụ".into() } else { title.into() },
            x,
            y,
            color,
            services: vec!["quest".into()],
            line: String::new(),
            map,
            sprite: if old_npcs.contains(id) { sprite } else { String::new() },
        });
        n_npc += 1;
    }
    // NPC đặt tay không có dòng reg (NPC đã có, thêm chỗ đứng ở map khác cho năm 193+): sao từ bản đã có
    let reg_keys: HashSet<(String, String)> = reg("npcs.tsv").into_iter().map(|(_, _, c)| (col(&c, 0).to_string(), col(&c, 3).to_string())).collect();
    let mut extra: Vec<(&(String, String, String), &Place)> =
        places.iter().filter(|((k, id, mr), _)| k == "npc" && !reg_keys.contains(&(id.clone(), mr.clone()))).filter_map(|(k, v)| v.first().map(|p| (k, p))).collect();
    extra.sort_by(|a, b| a.0.cmp(b.0));
    for ((_, id, map_raw), p) in extra {
        let Some(orig) = d.npcs.iter().find(|n| &n.id == id) else {
            eprintln!("[su_ky] placements.tsv: NPC {id} không có trong game / reg — bỏ qua");
            continue;
        };
        let map = alias(d, map_raw);
        let Some(mi) = d.map_idx(&map) else { continue };
        let (name, title, color) = (orig.name.clone(), orig.title.clone(), orig.color.clone());
        let sprite = if orig.sprite.is_empty() && old_npcs.contains(id.as_str()) { orig.id.clone() } else { orig.sprite.clone() };
        sk.placed.insert(format!("npc:{id}@{map_raw}"));
        let (x, y) = snap(d, &mut reach, mi, p.x, p.y, 24.0, &format!("NPC {id}@{map_raw}"), &mut warn);
        d.npcs.push(NpcDef { id: id.clone(), name, title, x, y, color, services: vec!["quest".into()], line: String::new(), map, sprite });
        n_npc += 1;
    }
    // một NPC chỉ đứng một chỗ trên mỗi map (biến thể map@x dồn về cùng map gốc / đặt tay khác chỗ cũ → trùng): giữ bản đầu
    let mut seen_npc: HashSet<(String, String)> = HashSet::new();
    let before = d.npcs.len();
    d.npcs.retain(|n| seen_npc.insert((n.id.clone(), n.map.clone())));
    if d.npcs.len() < before {
        eprintln!("[su_ky] bỏ {} NPC trùng (cùng NPC, cùng map)", before - d.npcs.len());
    }
    // vật phẩm nhiệm vụ: loại quest, không bán (giá 0), icon_<mã>; nguồn "quái X rơi" → thêm vào bảng rơi của X
    let mut src_ok: HashSet<String> = HashSet::new();
    for (_, _, c) in reg("items.tsv") {
        let (id, name, desc, source) = (col(&c, 0), col(&c, 1), col(&c, 2), col(&c, 3));
        if !d.items.contains_key(id) {
            d.item(id, name, "quest", None, 1, 0, St::default(), C_COMMON, desc);
            let it = d.items.get_mut(id).unwrap();
            it.icon = format!("icon_{id}");
            n_item += 1;
        }
        let low = source.to_lowercase();
        let mut found = false;
        for tok in low.split(|ch: char| !(ch.is_ascii_alphanumeric() || ch == '_')).filter(|t| t.len() > 2) {
            if let Some(m) = d.monsters.get_mut(tok) {
                if !m.drops.iter().any(|x| x.item == id) {
                    m.drops.push(DropDef { item: id.into(), chance: 0.4, min: 1, max: 1 });
                }
                found = true;
            }
        }
        if found || low.contains("thưởng") || low.contains("craft") || low.contains("đúc") || low.contains("chế") {
            src_ok.insert(id.to_string());
        }
    }
    // node khai thác mới: 3 chỗ trên map (đặt tự động)
    for (_, _, c) in reg("nodes.tsv") {
        let (id, name, map_raw, item) = (col(&c, 0), col(&c, 1), col(&c, 2), col(&c, 3));
        if d.node_kinds.contains_key(id) || !d.items.contains_key(item) {
            if !d.items.contains_key(item) {
                eprintln!("[su_ky] node {id}: vật phẩm {item} không tồn tại — bỏ qua");
            }
            continue;
        }
        d.node_kinds.insert(
            id.into(),
            NodeKind { id: id.into(), name: name.into(), item: item.into(), color: "#7DB35A".into(), charges: 3, respawn: 30_000, rare: false, bonus: vec![] },
        );
        let map = alias(d, map_raw);
        if let Some(mi) = d.map_idx(&map) {
            if let Some(v) = places.get(&("node".to_string(), id.to_string(), String::new())) {
                sk.placed.insert(format!("node:{id}"));
                for p in v {
                    let (x, y) = snap(d, &mut reach, mi, p.x, p.y, 24.0, &format!("node {id}"), &mut warn);
                    let nid = d.maps[mi].nodes.len() as u32 + 1;
                    d.maps[mi].nodes.push(NodeDef { id: nid, kind: id.into(), x, y });
                }
                n_node += 1;
                continue;
            }
            for _ in 0..3 {
                let (x, y) = placer.place(d, mi, Spot::Node);
                let nid = d.maps[mi].nodes.len() as u32 + 1;
                d.maps[mi].nodes.push(NodeDef { id: nid, kind: id.into(), x, y });
            }
        }
        n_node += 1;
    }
    // công thức Sử Ký: món chế (craft) của nhiệm vụ chưa có công thức → nguyên liệu = vật phẩm khai thác (gather) cùng
    // sự kiện; không có thì vật phẩm có nguồn nêu trong cột source của reg/items.tsv; không có nữa thì sắt + gỗ.
    {
        let node_of: HashMap<String, String> = d.node_kinds.values().map(|k| (k.id.clone(), k.item.clone())).collect();
        let have: HashSet<String> = node_of.values().cloned().chain(d.monsters.values().flat_map(|m| m.drops.iter().map(|x| x.item.clone()))).collect();
        let srcs: HashMap<String, String> = reg("items.tsv").into_iter().map(|(_, _, c)| (col(&c, 0).to_string(), col(&c, 3).to_lowercase())).collect();
        for r in rows.iter().filter(|r| r.g("kind") == "craft") {
            let t = r.g("target");
            if !d.items.contains_key(t) || d.recipes.iter().any(|x| x.out == t) {
                continue;
            }
            let mut need: Vec<(String, u32)> = rows
                .iter()
                .filter(|o| o.g("event") == r.g("event") && o.g("kind") == "gather")
                .filter_map(|o| {
                    let it = node_of.get(o.g("target")).cloned().unwrap_or_else(|| o.g("target").to_string());
                    have.contains(&it).then(|| (it, o.g("count").parse().unwrap_or(5).max(1)))
                })
                .collect();
            if need.is_empty() {
                if let Some(src) = srcs.get(t) {
                    for tok in src.split(|ch: char| !(ch.is_ascii_alphanumeric() || ch == '_')).filter(|w| w.len() > 2 && *w != t) {
                        if have.contains(tok) && !need.iter().any(|(a, _)| a == tok) {
                            need.push((tok.to_string(), 5));
                        }
                    }
                }
            }
            if need.is_empty() {
                need = vec![("quang_sat".into(), 5), ("go".into(), 5)].into_iter().filter(|(a, _)| have.contains(a)).collect();
            }
            need.dedup();
            let lv: u32 = r.g("lv").parse().unwrap_or(1);
            d.recipes.push(crate::data::Recipe { id: format!("r_sk_{t}"), out: t.into(), qty: 1, gold: (lv as u64) * 10, need, lv: 1 });
        }
    }
    for (_, _, c) in reg("points.tsv") {
        let (id, map_raw, desc) = (col(&c, 0), col(&c, 1), col(&c, 2));
        if sk.points.contains_key(id) {
            continue;
        }
        let map = alias(d, map_raw);
        let Some(mi) = d.map_idx(&map) else { continue };
        let (x, y) = match places.get(&("point".to_string(), id.to_string(), String::new())).and_then(|v| v.first()) {
            Some(p) => {
                sk.placed.insert(format!("point:{id}"));
                snap(d, &mut reach, mi, p.x, p.y, 20.0, &format!("điểm {id}"), &mut warn)
            }
            None => placer.place(d, mi, Spot::Point),
        };
        sk.points.insert(id.into(), SkPoint { id: id.into(), map, map_raw: map_raw.into(), x, y, r: POINT_R, desc: desc.into() });
    }
    for (f, l, c) in reg("escorts.tsv") {
        let (id, who, map_raw, note) = (col(&c, 0), col(&c, 1), col(&c, 2), col(&c, 5));
        if sk.escorts.contains_key(id) {
            continue;
        }
        let map = alias(d, map_raw);
        let Some(mi) = d.map_idx(&map) else { continue };
        let (from, to) = match places.get(&("escort".to_string(), id.to_string(), String::new())).and_then(|v| v.first()) {
            Some(p) => {
                sk.placed.insert(format!("escort:{id}"));
                let a = snap(d, &mut reach, mi, p.x, p.y, 24.0, &format!("hộ tống {id} (đầu)"), &mut warn);
                let b = snap(d, &mut reach, mi, p.x2, p.y2, 24.0, &format!("hộ tống {id} (cuối)"), &mut warn);
                (a, b)
            }
            None => (placer.place(d, mi, Spot::Point), placer.place(d, mi, Spot::Far)),
        };
        let pr = d.maps[mi].nav.find_path(from, to, 200_000, &|_| false);
        if !pr.reached {
            eprintln!("[su_ky] {f}:{l}: hộ tống {id} không tìm được đường trọn ({map})");
        }
        let path = if pr.pts.is_empty() { vec![to] } else { pr.pts };
        let to = *path.last().unwrap();
        let from_s = format!("{} → {}", col(&c, 3), col(&c, 4));
        sk.escorts.insert(
            id.into(),
            SkEscort { id: id.into(), who: who.into(), map, map_raw: map_raw.into(), from, to, path, note: if note.is_empty() { from_s } else { format!("{from_s}; {note}") } },
        );
    }
    for (f, l, c) in reg("choices.tsv") {
        let id = col(&c, 0);
        let mut answer = None;
        let options: Vec<String> = col(&c, 2)
            .split("||")
            .enumerate()
            .map(|(i, o)| {
                let o = o.trim();
                if let Some(s) = o.strip_prefix('*') {
                    answer = Some(i);
                    s.trim().to_string()
                } else {
                    o.to_string()
                }
            })
            .collect();
        let Some(answer) = answer else {
            eprintln!("[su_ky] {f}:{l}: câu hỏi {id} không có đáp án đúng (*) — bỏ qua");
            continue;
        };
        sk.choices.insert(id.into(), SkChoice { id: id.into(), question: col(&c, 1).into(), options, answer, explain: col(&c, 3).into() });
    }

    // ---- 4. codex
    for f in files(&dir.join("codex"), "md") {
        let stem = f.file_stem().unwrap().to_string_lossy().to_string();
        let Ok(year) = stem.parse::<u16>() else { continue };
        let s = std::fs::read_to_string(&f).unwrap_or_default();
        let mut lines = s.lines();
        let head = lines.next().unwrap_or("").trim_start_matches('#').trim();
        let title = head.split_once('—').map(|(_, t)| t.trim()).unwrap_or(head).to_string();
        let text = lines.collect::<Vec<_>>().join("\n").trim().to_string();
        sk.codex.insert(format!("sk_{year}"), SkPage { year, title, text });
    }

    // ---- 5. nhiệm vụ
    let recipe_out: HashSet<String> = d.recipes.iter().map(|r| r.out.clone()).collect();
    let node_item: HashMap<String, String> = d.node_kinds.values().map(|k| (k.id.clone(), k.item.clone())).collect();
    let node_items: HashSet<String> = node_item.values().cloned().collect();
    let drop_items: HashSet<String> = d.monsters.values().flat_map(|m| m.drops.iter().map(|x| x.item.clone())).collect();
    let reward_items: HashSet<String> = rows
        .iter()
        .flat_map(|r| r.g("items").split(';').filter_map(|x| x.split(['×', 'x']).next().map(|s| s.trim().to_string())).collect::<Vec<_>>())
        .collect();
    let reg_items: HashSet<String> = reg("items.tsv").into_iter().map(|(_, _, c)| col(&c, 0).to_string()).collect();
    let (mut n_new, mut n_rep, mut n_auto) = (0, 0, 0);
    let mut seen: HashSet<String> = HashSet::new();
    for r in &rows {
        let loc = r.loc();
        let id = r.g("id").to_string();
        let mut skip = |why: String| {
            eprintln!("[su_ky] {loc}: {id}: {why} — bỏ qua nhiệm vụ");
            sk.skipped.push(format!("{loc} {id}"));
        };
        if id.is_empty() || !seen.insert(id.clone()) {
            skip("mã rỗng / trùng".into());
            continue;
        }
        let npc = r.g("npc");
        if !d.npcs.iter().any(|n| n.id == npc) {
            skip(format!("NPC giao {npc} không tồn tại"));
            continue;
        }
        let kind = r.g("kind");
        let mut target = r.g("target").to_string();
        let mut auto = false;
        let ok = match kind {
            "talk" => d.npcs.iter().any(|n| n.id == target),
            "kill" | "duel" => d.monsters.contains_key(&target),
            "collect" => {
                if !d.items.contains_key(&target) {
                    false
                } else {
                    let sourced = !reg_items.contains(&target)
                        || src_ok.contains(&target)
                        || drop_items.contains(&target)
                        || node_items.contains(&target)
                        || recipe_out.contains(&target)
                        || reward_items.contains(&target);
                    auto = !sourced;
                    true
                }
            }
            "craft" => {
                if !d.items.contains_key(&target) {
                    false
                } else {
                    auto = reg_items.contains(&target) && !recipe_out.contains(&target);
                    true
                }
            }
            "gather" => {
                if let Some(it) = node_item.get(&target) {
                    target = it.clone();
                    true
                } else {
                    node_items.contains(&target)
                }
            }
            "reach" | "defend" => sk.points.contains_key(&target),
            "escort" => sk.escorts.contains_key(&target),
            "choose" => sk.choices.contains_key(&target),
            _ => false,
        };
        if !ok {
            skip(format!("{kind} → {target} không tồn tại"));
            continue;
        }
        let lv: u32 = r.g("lv").parse().unwrap_or(1);
        let mut count: u32 = r.g("count").parse().unwrap_or(1).max(1);
        if kind == "duel" || matches!(kind, "talk" | "reach" | "escort" | "choose") {
            count = 1;
        }
        let rk = r.g("rk");
        let (exp, gold) = if let Some(f) = rk.strip_prefix("fixed:") {
            let mut it = f.split(':').map(|x| x.parse::<u64>().unwrap_or(0));
            (it.next().unwrap_or(0), it.next().unwrap_or(0))
        } else {
            gd2::reward(if rk == "kill" { "normal" } else { rk }, lv)
        };
        let mut items: Vec<(String, u32)> = vec![];
        let mut codex = None;
        for part in r.g("items").split(';').map(str::trim).filter(|s| !s.is_empty()) {
            if let Some(c) = part.strip_prefix("codex=") {
                codex = Some(c.trim().to_string());
                continue;
            }
            let (it, n) = match part.split_once('×').or_else(|| part.rsplit_once('x')) {
                Some((a, b)) => (a.trim(), b.trim().parse().unwrap_or(1)),
                None => (part, 1),
            };
            if d.items.contains_key(it) {
                items.push((it.to_string(), n));
            } else {
                eprintln!("[su_ky] {loc}: {id}: vật phẩm thưởng {it} không tồn tại — bỏ món này");
            }
        }
        let lines: Vec<(String, String)> = r
            .g("lines")
            .split("||")
            .filter_map(|x| x.split_once(':').map(|(a, b)| (a.trim().to_string(), b.trim().to_string())))
            .filter(|(a, b)| !a.is_empty() && !b.is_empty())
            .collect();
        let map_raw = r.g("map").to_string();
        let map = alias(d, &map_raw);
        let prereq = Some(r.g("prereq")).filter(|s| !s.is_empty()).map(String::from);
        if auto {
            n_auto += 1;
        }
        let q = QuestDef {
            id: id.clone(),
            name: r.g("name").into(),
            npc: npc.into(),
            desc: r.g("desc").into(),
            kind: kind.into(),
            target,
            count,
            lv,
            repeat: id.starts_with("qd") || rk == "repeat",
            prereq,
            exp,
            gold,
            items,
            done: r.g("done").into(),
            year: r.g("year").parse().unwrap_or(0),
            event: r.g("event").into(),
            qtype: r.g("type").into(),
            map,
            map_raw,
            scene: r.g("scene") == "1",
            faction: Some(r.g("faction")).filter(|s| !s.is_empty()).map(String::from),
            lines,
            codex,
            auto,
        };
        if d.quests.insert(id.clone(), q).is_some() {
            n_rep += 1;
        } else {
            d.quest_order.push(id);
            n_new += 1;
        }
    }
    for q in d.quests.values() {
        if let Some(p) = &q.prereq {
            if !d.quests.contains_key(p) {
                eprintln!("[su_ky] {}: prereq {p} không tồn tại (nhiệm vụ không nhận được)", q.id);
            }
        }
    }
    sk.loaded = n_new + n_rep;
    println!(
        "[su_ky] {} nhiệm vụ ({n_new} mới, {n_rep} thay bản code), bỏ qua {}; NPC mới {n_npc}, vật phẩm {n_item}, node {n_node}, quái tạm {}, điểm {}, hộ tống {}, câu hỏi {}, trang Sử Ký {}; tạm xong-khi-nhận {n_auto}",
        sk.loaded,
        sk.skipped.len(),
        new_mons.len(),
        sk.points.len(),
        sk.escorts.len(),
        sk.choices.len(),
        sk.codex.len()
    );
    if !aliased.is_empty() {
        println!(
            "[su_ky] map tạm (chưa có trong game → map có sẵn): {}",
            aliased.iter().map(|(a, b)| format!("{a}→{b}")).collect::<Vec<_>>().join(", ")
        );
    }
    // quái đánh vào điểm giữ / đoàn hộ tống: quái mục tiêu kill của nhiệm vụ cùng sự kiện, cùng map thô; collect: quái rơi vật phẩm
    for q in d.quests.values().filter(|q| q.year > 0) {
        let m = match q.kind.as_str() {
            "defend" | "escort" => d
                .quests
                .values()
                .filter(|o| o.event == q.event && o.map_raw == q.map_raw && o.kind == "kill" && d.monsters.get(&o.target).map(|m| !m.boss && !m.elite).unwrap_or(false))
                .min_by_key(|o| o.id.clone())
                .map(|o| o.target.clone())
                .or_else(|| {
                    // không có: quái thường có bãi trên map nhiệm vụ
                    let mi = d.map_idx(&q.map)?;
                    d.maps[mi].spawns.iter().filter_map(|s| d.monsters.get(&s.mon)).find(|m| !m.boss && !m.elite).map(|m| m.id.clone())
                }),
            "collect" => {
                let mi = d.map_idx(&q.map);
                let on_map = |id: &str| mi.map(|i| d.maps[i].spawns.iter().any(|s| s.mon == id)).unwrap_or(false);
                let mut v: Vec<&MonDef> = d.monsters.values().filter(|m| m.drops.iter().any(|x| x.item == q.target)).collect();
                v.sort_by_key(|m| (!on_map(&m.id), m.boss, m.id.clone()));
                v.first().map(|m| m.id.clone())
            }
            _ => None,
        };
        if let Some(m) = m {
            sk.mob.insert(q.id.clone(), m);
        }
    }
    for w in &warn {
        eprintln!("[su_ky] placements: {w}");
    }
    sk.place_warn = warn;
    add_quest_camps(d, &mut sk);
    d.sk = sk;
}

/// Quái nhiệm vụ (kill / duel / quái rơi đồ collect) không có bãi trên MAP NHIỆM VỤ → đặt bãi trên map đó (người chơi
/// được chỉ tới map nào thì quái ở map đó): quái chung, giữ cấp gốc. Tướng có tên (chỉ cần hạ 1 / đấu tướng / boss) đứng
/// một mình (r 0, 1 con); còn lại bãi 6 con r 280. Chỗ đặt = khoảng trống lớn nhất trên map (`mapgen::open_spot`).
/// Sau đó lấp các khoảng trống lớn còn lại của map farm (`mapgen::fill_gaps`) — quái rải đều khắp map.
fn add_quest_camps(d: &mut Data, sk: &mut SkData) {
    if std::env::var("SK_STATS").is_ok() {
        let mut by: BTreeMap<String, usize> = BTreeMap::new();
        for q in d.quests.values() {
            *by.entry(q.kind.clone()).or_default() += 1;
        }
        let fight = d.quests.values().filter(|q| matches!(q.kind.as_str(), "kill" | "duel" | "collect")).count();
        let had = d.quests.values().filter(|q| matches!(q.kind.as_str(), "kill" | "duel")).filter(|q| sk.spawned.contains(&q.target)).count();
        let mons: HashSet<&String> = d.quests.values().filter(|q| matches!(q.kind.as_str(), "kill" | "duel")).map(|q| &q.target).collect();
        eprintln!("[SK_STATS] tổng {} · theo loại {:?} · đánh/thu thập {} · kill/duel dùng bãi sẵn {} · số loại quái kill/duel {}", d.quests.len(), by, fight, had, mons.len());
    }
    use crate::mapgen::{CAMP_MIN, NEW_CAMP_R};
    // quái thường vốn có của từng map (trước khi thêm bãi nhiệm vụ) — loại quái lấp khoảng trống (`mapgen::fill_gaps`)
    let native: Vec<Vec<(String, f32, f32)>> = d
        .maps
        .iter()
        .map(|m| {
            m.spawns
                .iter()
                .filter(|s| crate::mapgen::is_pack(s) && d.monsters.get(&s.mon).is_some_and(|k| !k.boss && !k.elite))
                .map(|s| (s.mon.clone(), s.x, s.y))
                .collect()
        })
        .collect();
    // (map, quái) → (số con cần nhiều nhất trong một nhiệm vụ, có nhiệm vụ đấu tướng)
    let mut want: BTreeMap<(usize, String), (u32, bool)> = BTreeMap::new();
    for q in d.quests.values() {
        let (mon, need) = match q.kind.as_str() {
            "kill" | "duel" => (q.target.clone(), q.count),
            "collect" => match sk.mob.get(&q.id) {
                Some(m) => (m.clone(), u32::MAX),
                None => continue,
            },
            _ => continue,
        };
        if !d.monsters.contains_key(&mon) {
            continue;
        }
        let Some(mi) = d.map_idx(&q.map) else { continue };
        if d.maps[mi].spawns.iter().any(|s| s.mon == mon) {
            continue;
        }
        let e = want.entry((mi, mon.clone())).or_insert((0, false));
        e.0 = e.0.max(need);
        e.1 |= q.kind == "duel";
        sk.spawned.insert(mon);
    }
    // mỗi map: tướng có tên (mọi nhiệm vụ chỉ cần hạ 1 / đấu tướng / boss) → 1 con đứng một mình (r 0);
    // tinh anh theo bầy (Kỵ Binh Khăn Vàng…) → bãi riêng CAMP_MIN con; quái thường → bãi trộn cùng tâm 2 loại × 3 con
    // (gần cấp nhau), map chật / map thành thì 3 loại × 2 con — một map nhận nhiều nhiệm vụ không bị nhồi quá dày.
    let mut by_map: BTreeMap<usize, (Vec<Vec<String>>, Vec<String>)> = BTreeMap::new();
    let mut normal: BTreeMap<usize, Vec<String>> = BTreeMap::new();
    for ((mi, mon), (need, duel)) in want {
        let k = &d.monsters[&mon];
        let e = by_map.entry(mi).or_default();
        if duel || need <= 1 || k.boss {
            e.1.push(mon);
        } else if k.elite {
            e.0.push(vec![mon]);
        } else {
            normal.entry(mi).or_default().push(mon);
        }
    }
    for (mi, mut mons) in normal {
        mons.sort_by_key(|m| d.monsters[m].lv);
        let role = crate::mapgen::map_role(&d.maps[mi].id);
        let total: u32 = d.maps[mi].spawns.iter().map(|s| s.count).sum();
        let per = if role == crate::mapgen::Role::City
            || total + mons.len().div_ceil(2) as u32 * CAMP_MIN > crate::mapgen::role_total(role).1
        {
            3
        } else {
            2
        };
        by_map.entry(mi).or_default().0.extend(mons.chunks(per).map(|c| c.to_vec()));
    }
    let (mut added, mut filled, mut tight) = (0, 0, vec![]);
    for mi in 0..d.maps.len() {
        let avoid = camp_avoid(d, sk, mi);
        let m = &mut d.maps[mi];
        let reach = m.nav.flood(m.nav.cell_of(m.spawn.0, m.spawn.1));
        let (camps, lone) = by_map.remove(&mi).unwrap_or_default();
        // bãi đông trước (cần chỗ rộng), tướng đứng một mình sau
        let all = camps.into_iter().map(|c| (c, NEW_CAMP_R)).chain(lone.into_iter().map(|g| (vec![g], 0.0)));
        for (mons, r) in all {
            // chỗ thoáng nhất trên map (khoảng trống lớn nhất, không đè bãi nào) → bãi rải đều, không dồn mép / dồn góc
            let spot = crate::mapgen::open_spot(m, r.max(150.0), &avoid, &reach).filter(|b| b.2 >= 0.0);
            let count = if r == 0.0 { 1 } else { CAMP_MIN / mons.len() as u32 };
            let (x, y, r, count) = match spot {
                Some((x, y, _)) => (x, y, r, count),
                // map hết chỗ: nhập vào bãi sẵn có ít loại nhất (bãi trộn cùng tâm), mỗi loại 2–3 con
                None => match host_camp(m) {
                    Some((x, y, hr)) => {
                        tight.push(format!("{}:{}", m.id, mons.join("+")));
                        if r == 0.0 { (x, y, 0.0, 1) } else { (x, y, hr, count.min(3)) }
                    }
                    None => {
                        tight.push(format!("{}:{} (bỏ)", m.id, mons.join("+")));
                        continue;
                    }
                },
            };
            for mon in mons {
                m.spawns.push(crate::data::SpawnDef { mon, x, y, r, count });
            }
            added += 1;
        }
        filled += crate::mapgen::fill_gaps(m, &native[mi], &avoid);
    }
    if added + filled > 0 {
        eprintln!("[su_ky] thêm {added} bãi quái nhiệm vụ, {filled} bãi lấp khoảng trống");
    }
    if !tight.is_empty() {
        eprintln!("[su_ky] map hết chỗ trống → quái nhiệm vụ nhập vào bãi sẵn có: {}", tight.join(", "));
    }
}

/// Bãi nhận thêm quái khi map hết chỗ: tâm có ít loại quái nhất (r ≥ 220), bằng nhau thì bãi rộng nhất. (x, y, r).
fn host_camp(m: &crate::data::MapDef) -> Option<(f32, f32, f32)> {
    let same = |x: f32, y: f32| m.spawns.iter().filter(|o| (o.x - x).abs() < 1.0 && (o.y - y).abs() < 1.0).count();
    m.spawns
        .iter()
        .filter(|s| s.r >= 220.0)
        .min_by(|a, b| same(a.x, a.y).cmp(&same(b.x, b.y)).then(b.r.total_cmp(&a.r)))
        .map(|s| (s.x, s.y, s.r))
}

/// Chỗ không đặt bãi quái trên map `mi`: NPC, điểm Sử Ký (reach / defend), đầu / cuối đoàn hộ tống, điểm đến của cổng từ map khác.
fn camp_avoid(d: &Data, sk: &SkData, mi: usize) -> Vec<(f32, f32)> {
    let id = d.maps[mi].id.as_str();
    let mut v = crate::mapgen::npc_points(id);
    v.extend(d.npcs.iter().filter(|n| n.map == id).map(|n| (n.x, n.y)));
    v.extend(sk.points.values().filter(|p| p.map == id).map(|p| (p.x, p.y)));
    for e in sk.escorts.values().filter(|e| e.map == id) {
        v.push(e.from);
        v.push(e.to);
    }
    for o in &d.maps {
        v.extend(o.portals.iter().filter(|p| p.to == id).map(|p| p.to_pos));
    }
    v
}

// =====================================================================================================  lúc chạy

#[derive(Default)]
pub struct SkRun {
    pub escort: Option<EscortRun>,
    /// Quái riêng đang sống: (eid quái, nhiệm vụ).
    pub mons: Vec<(u32, String)>,
    pub next_spawn: u64,
    /// Giây lẻ đang giữ điểm (defend).
    pub hold: f32,
    /// Đang trong bản sao cảnh.
    pub scene: Option<SceneRun>,
}

pub struct SceneRun {
    pub qid: String,
    pub inst: usize,
    /// Chỗ vào cảnh (hồi sinh khi chết).
    pub sx: f32,
    pub sy: f32,
    /// Chỗ cũ: (map, kênh, x, y).
    pub back: (usize, usize, f32, f32),
}

/// Tắt bản sao cảnh: nhiệm vụ `scene=1` làm ngay trên map chung (quái nhiệm vụ riêng, theo cấp người chơi,
/// sinh quanh người nhận) — không dịch chuyển người chơi vào instance riêng. Bật lại: đặt `true`.
pub const SCENE_INSTANCE: bool = false;

/// Kiểu nhiệm vụ cảnh chạy trong bản sao.
pub fn scene_kind(def: &QuestDef) -> bool {
    def.scene && matches!(def.kind.as_str(), "kill" | "duel" | "collect")
}

pub struct EscortRun {
    pub qid: String,
    pub map: usize,
    pub x: f32,
    pub y: f32,
    pub hp: f32,
    pub wp: usize,
    pub next_ambush: u64,
    pub next_hit: u64,
}

/// Bản quái ở cấp `lv` (cảnh: quái theo cấp người chơi). Giữ mã (tính kill nhiệm vụ), tên, hình, đòn; chỉ số theo công thức chung.
pub fn scaled(def: &'static MonDef, lv: u32) -> &'static MonDef {
    if def.lv == lv {
        return def;
    }
    static CACHE: OnceLock<Mutex<HashMap<(String, u32), &'static MonDef>>> = OnceLock::new();
    let mut c = CACHE.get_or_init(Default::default).lock().unwrap();
    *c.entry((def.id.clone(), lv)).or_insert_with(|| {
        let rank = if def.boss { "boss" } else if def.elite { "elite" } else { "normal" };
        let mut m = gd2::placeholder_mon(&def.id, lv, rank);
        m.name = def.name.clone();
        m.color = def.color.clone();
        m.size = def.size;
        m.speed = def.speed;
        m.range = def.range;
        m.atk_cd = def.atk_cd;
        m.proj = def.proj.clone();
        m.skill_fx = def.skill_fx.clone();
        m.drops = def.drops.iter().map(|x| DropDef { item: x.item.clone(), chance: x.chance, min: x.min, max: x.max }).collect();
        Box::leak(Box::new(m))
    })
}

fn set_prog(p: &mut crate::player::Player, qid: &str, v: u32) {
    if let Some(q) = p.s.quests_active.iter_mut().find(|q| q.id == qid) {
        if q.prog != v {
            q.prog = v;
            p.dirty = true;
        }
    }
}

impl World {
    /// Vào bản sao cảnh của nhiệm vụ `qid` (phải đang ở map nhiệm vụ, nhiệm vụ chưa xong). `manual` = gói `scene_enter`.
    pub fn sk_scene_enter(&mut self, eid: u32, qid: &str, manual: bool) -> bool {
        let data = self.data;
        if !SCENE_INSTANCE {
            if let Some(p) = self.players.get(&eid) {
                if manual {
                    p.toast("Nhiệm vụ làm ngay trên bản đồ, không cần vào cảnh", "info");
                }
            }
            return false;
        }
        let Some(def) = data.quests.get(qid) else { return false };
        let Some(p) = self.players.get(&eid) else { return false };
        let say = |p: &crate::player::Player, m: &str| {
            if manual {
                p.toast(m, "bad");
            }
        };
        if !scene_kind(def) || p.dead || p.sk.scene.is_some() {
            say(p, "Không vào cảnh được");
            return false;
        }
        let Some(qp) = p.s.quests_active.iter().find(|q| q.id == qid) else {
            say(p, "Chưa nhận nhiệm vụ này");
            return false;
        };
        let done = if def.kind == "collect" { crate::items::count(&p.s.bag, &def.target) >= def.count } else { qp.prog >= def.count };
        let from = p.ch;
        let mi = self.chans[from].map;
        if done || data.maps[mi].id != def.map {
            let m = data.map_idx(&def.map).map(|i| data.maps[i].name.clone()).unwrap_or_default();
            say(p, &if done { "Nhiệm vụ đã xong".to_string() } else { format!("Hãy tới {m} để vào cảnh") });
            return false;
        }
        let (px, py, num, plv) = (p.s.x, p.s.y, self.chans[from].num, p.s.lv);
        let (sx, sy) = if data.maps[mi].in_safe(px, py) { self.sk_spot_near(mi, px, py, 400.0, 900.0) } else { (px, py) };
        let inst = match self.scene_free.iter().position(|&i| self.chans[i].map == mi) {
            Some(k) => self.scene_free.swap_remove(k),
            None => {
                let i = self.add_channel(mi, usize::MAX);
                self.inst.remove(&(mi, usize::MAX));
                i
            }
        };
        let c = &mut self.chans[inst];
        c.scene = true;
        c.num = num;
        c.monsters.clear();
        c.ground.clear();
        c.ground_ver += 1;
        self.sk_cleanup(eid, Some(qid));
        let p = self.players.get_mut(&eid).unwrap();
        p.sk.scene = Some(SceneRun { qid: qid.to_string(), inst, sx, sy, back: (mi, num, px, py) });
        p.sk.next_spawn = self.now;
        self.place(eid, inst, sx, sy);
        let p = &self.players[&eid];
        p.send(&json!({"t": "scene", "state": "enter", "quest": qid, "name": def.name, "map": def.map, "lv": plv}));
        p.toast(&format!("Vào cảnh: {}", def.name), "info");
        true
    }

    /// Rời bản sao cảnh về chỗ cũ. `result`: done · leave.
    pub fn sk_scene_leave(&mut self, eid: u32, result: &str) {
        let Some(p) = self.players.get_mut(&eid) else { return };
        let Some(sc) = p.sk.scene.take() else { return };
        if p.dead {
            p.dead = false;
            p.recalc(self.data);
            p.s.hp = p.st.hp;
        }
        self.sk_cleanup(eid, Some(&sc.qid));
        let (map, _, x, y) = sc.back;
        self.transfer(eid, map, x, y);
        let p = &self.players[&eid];
        p.send(&json!({"t": "scene", "state": "leave", "quest": sc.qid, "result": result}));
        p.toast(if result == "done" { "Hoàn thành cảnh — đã về chỗ cũ" } else { "Đã rời cảnh" }, if result == "done" { "good" } else { "info" });
    }

    /// Instance cảnh hết người → dọn, giữ lại dùng lần sau.
    pub fn sk_scene_release(&mut self, inst: usize) {
        if !self.chans[inst].scene || self.players.values().any(|p| p.ch == inst) || self.scene_free.contains(&inst) {
            return;
        }
        let c = &mut self.chans[inst];
        c.monsters.clear();
        c.ground.clear();
        c.fx.clear();
        self.scene_free.push(inst);
    }

    /// Chết trong cảnh: hồi sinh tại chỗ vào cảnh, tiến độ về 0. Trả về false nếu không ở trong cảnh.
    pub fn sk_scene_respawn(&mut self, eid: u32) -> bool {
        let Some(p) = self.players.get_mut(&eid) else { return false };
        let Some(sc) = &p.sk.scene else { return false };
        let (qid, sx, sy) = (sc.qid.clone(), sc.sx, sc.sy);
        p.s.x = sx;
        p.s.y = sy;
        set_prog(p, &qid, 0);
        p.sk.next_spawn = self.now + 1500;
        p.toast("Tử trận trong cảnh — làm lại từ đầu", "info");
        self.sk_cleanup(eid, Some(&qid));
        true
    }

    /// Thoát game khi đang trong cảnh: lưu ở chỗ cũ.
    pub fn sk_scene_logout(&mut self, eid: u32) {
        let data = self.data;
        let Some(p) = self.players.get_mut(&eid) else { return };
        let Some(sc) = p.sk.scene.take() else { return };
        let (map, num, x, y) = sc.back;
        p.s.map = data.maps[map].id.clone();
        p.s.x = x;
        p.s.y = y;
        p.ch = self.inst.get(&(map, num)).copied().unwrap_or(map);
        self.sk_cleanup(eid, Some(&sc.qid));
        self.sk_scene_release(sc.inst);
    }

    /// Nhận nhiệm vụ: phần tạm (xong ngay / đưa vật phẩm).
    pub fn sk_on_accept(&mut self, eid: u32, qid: &str) {
        let data = self.data;
        let Some(def) = data.quests.get(qid) else { return };
        if !def.auto {
            return;
        }
        let Some(p) = self.players.get_mut(&eid) else { return };
        if def.kind == "collect" {
            let left = crate::items::add(&mut p.s.bag, data, &def.target, def.count, 0);
            if left > 0 {
                p.toast("Túi đồ đầy — dọn túi rồi nhận lại", "bad");
            }
        } else {
            set_prog(p, qid, def.count);
        }
        p.dirty = true;
    }

    /// Xóa quái riêng / hộ tống của nhiệm vụ `qid` (None = tất cả) của người chơi.
    pub fn sk_cleanup(&mut self, eid: u32, qid: Option<&str>) {
        let Some(p) = self.players.get_mut(&eid) else { return };
        let mut kill: Vec<u32> = vec![];
        p.sk.mons.retain(|(m, q)| {
            if qid.map(|x| x == q).unwrap_or(true) {
                kill.push(*m);
                false
            } else {
                true
            }
        });
        if p.sk.escort.as_ref().map(|e| qid.map(|x| x == e.qid).unwrap_or(true)).unwrap_or(false) {
            let e = p.sk.escort.take().unwrap();
            p.send(&json!({"t": "quest_escort", "quest": e.qid, "state": "stop"}));
        }
        p.sk.hold = 0.0;
        for m in kill {
            self.sk_despawn(m, eid);
        }
    }

    fn sk_despawn(&mut self, meid: u32, owner: u32) {
        if let Some((c, i)) = self.mon_loc(meid) {
            let m = &mut self.chans[c].monsters[i];
            if m.owner == owner && m.temp {
                m.dead = true;
                m.hp = 0.0;
                m.died_at = 0;
                m.respawn_at = u64::MAX;
                m.target = None;
                m.owner = 0;
                m.dmg.clear();
            }
        }
    }

    /// Sinh 1 quái riêng cho người chơi `pid` gần (x,y).
    fn sk_spawn(&mut self, pid: u32, qid: &str, def: &'static MonDef, x: f32, y: f32, chase: bool) {
        let Some(ch) = self.players.get(&pid).map(|p| p.ch) else { return };
        let Some(meid) = self.spawn_temp_monster(ch, def, x, y) else { return };
        if let Some((c, i)) = self.mon_loc(meid) {
            let m = &mut self.chans[c].monsters[i];
            m.owner = pid;
            if chase {
                m.target = Some(pid);
            }
        }
        if let Some(p) = self.players.get_mut(&pid) {
            p.sk.mons.push((meid, qid.to_string()));
        }
    }

    /// Quái thường của map (đánh vào điểm giữ / đoàn hộ tống).
    fn sk_map_mon(&self, mi: usize) -> &'static MonDef {
        let data = self.data;
        data.maps[mi]
            .spawns
            .iter()
            .filter_map(|s| data.monsters.get(&s.mon))
            .find(|m| !m.boss && !m.elite)
            .or_else(|| data.monsters.get("son_tac"))
            .or_else(|| data.monsters.values().next())
            .unwrap()
    }

    /// Quái riêng của nhiệm vụ (SkData.mob), không có thì quái thường của map.
    fn sk_mob(&self, qid: &str, mi: usize) -> &'static MonDef {
        let data = self.data;
        data.sk.mob.get(qid).and_then(|m| data.monsters.get(m)).unwrap_or_else(|| self.sk_map_mon(mi))
    }

    fn sk_spot_near(&mut self, mi: usize, x: f32, y: f32, r0: f32, r1: f32) -> (f32, f32) {
        let map = &self.data.maps[mi];
        for _ in 0..20 {
            let a: f32 = self.rng.gen_range(0.0..std::f32::consts::TAU);
            let r: f32 = self.rng.gen_range(r0..r1);
            let (px, py) = (x + a.cos() * r, y + a.sin() * r);
            if !map.blocked(px, py, 20.0) && !map.in_safe(px, py) {
                return (px, py);
            }
        }
        (x, y)
    }

    /// Mỗi tick: hộ tống đi; 5Hz: reach / defend / bắt đầu hộ tống / quái riêng; 5s: dọn quái mồ côi.
    pub fn sk_tick(&mut self, dt: f32) {
        let eids: Vec<u32> = self.players.keys().copied().collect();
        for &e in &eids {
            self.sk_escort_step(e, dt);
        }
        if self.tick_n % 4 == 0 {
            for &e in &eids {
                self.sk_player(e, 0.2);
            }
        }
        if self.tick_n % 100 == 0 {
            self.sk_sweep();
        }
    }

    fn sk_sweep(&mut self) {
        let mut gone: Vec<(u32, u32)> = vec![];
        for (c, ch) in self.chans.iter().enumerate() {
            for m in &ch.monsters {
                if m.owner != 0 && !m.dead && self.players.get(&m.owner).map(|p| p.ch != c).unwrap_or(true) {
                    gone.push((m.eid, m.owner));
                }
            }
        }
        for (m, o) in gone {
            self.sk_despawn(m, o);
        }
        for p in self.players.values_mut() {
            let eid = p.eid;
            let chans = &self.chans;
            p.sk.mons.retain(|(m, _)| {
                let ch = ((m - crate::world::MON_BASE) / crate::world::MON_STRIDE) as usize;
                let i = ((m - crate::world::MON_BASE) % crate::world::MON_STRIDE) as usize;
                chans.get(ch).and_then(|c| c.monsters.get(i)).map(|x| x.owner == eid && !x.dead).unwrap_or(false)
            });
        }
    }

    fn sk_player(&mut self, eid: u32, step: f32) {
        let data = self.data;
        let now = self.now;
        let Some(p) = self.players.get(&eid) else { return };
        if p.dead {
            return;
        }
        let mi = self.chans[p.ch].map;
        let mid = data.maps[mi].id.as_str();
        let (px, py, plv) = (p.s.x, p.s.y, p.s.lv);
        let in_safe = data.maps[mi].in_safe(px, py);
        let active: Vec<(String, u32)> = p.s.quests_active.iter().map(|q| (q.id.clone(), q.prog)).collect();
        let alive = |qid: &str, p: &crate::player::Player| p.sk.mons.iter().filter(|(_, q)| q == qid).count();
        // bản sao cảnh: xong / hủy nhiệm vụ → về chỗ cũ
        if p.sk.scene.as_ref().is_some_and(|sc| sc.inst != p.ch) {
            // rời bản sao bằng đường khác (cổng map…)
            let p = self.players.get_mut(&eid).unwrap();
            let sc = p.sk.scene.take().unwrap();
            p.send(&json!({"t": "scene", "state": "leave", "quest": sc.qid, "result": "leave"}));
            self.sk_cleanup(eid, Some(&sc.qid));
            return;
        }
        if let Some(sc) = &p.sk.scene {
            let res = match (data.quests.get(&sc.qid), active.iter().find(|(q, _)| *q == sc.qid)) {
                (Some(def), Some((_, prog))) => {
                    let done = if def.kind == "collect" { crate::items::count(&p.s.bag, &def.target) >= def.count } else { *prog >= def.count };
                    if done { Some("done") } else { None }
                }
                _ => Some("leave"),
            };
            if let Some(res) = res {
                return self.sk_scene_leave(eid, res);
            }
        }
        let in_scene = p.sk.scene.is_some();
        for (qid, prog) in active {
            let Some(def) = data.quests.get(&qid) else { continue };
            if prog >= def.count {
                continue;
            }
            match def.kind.as_str() {
                "reach" => {
                    let Some(pt) = data.sk.points.get(&def.target) else { continue };
                    if pt.map == mid && dist(px, py, pt.x, pt.y) <= pt.r {
                        let p = self.players.get_mut(&eid).unwrap();
                        set_prog(p, &qid, def.count);
                        p.toast(&format!("Hoàn thành mục tiêu: {} — hãy về trả nhiệm vụ", def.name), "good");
                    }
                }
                "defend" => {
                    let Some(pt) = data.sk.points.get(&def.target) else { continue };
                    if pt.map != mid {
                        continue;
                    }
                    let d = dist(px, py, pt.x, pt.y);
                    if d <= pt.r {
                        let p = self.players.get_mut(&eid).unwrap();
                        p.sk.hold += step;
                        if p.sk.hold >= 1.0 {
                            p.sk.hold -= 1.0;
                            let np = (prog + 1).min(def.count);
                            set_prog(p, &qid, np);
                            if np == 1 {
                                p.toast(&format!("Giữ vị trí {} giây!", def.count), "info");
                            }
                            if np >= def.count {
                                p.toast(&format!("Hoàn thành mục tiêu: {} — hãy về trả nhiệm vụ", def.name), "good");
                                self.sk_cleanup(eid, Some(&qid));
                                continue;
                            }
                        }
                        // quái đánh vào điểm: tối đa 4 con, 2 con mỗi lượt
                        let p = self.players.get(&eid).unwrap();
                        if now >= p.sk.next_spawn && alive(&qid, p) < 4 {
                            self.players.get_mut(&eid).unwrap().sk.next_spawn = now + 12_000;
                            let md = scaled(self.sk_mob(&qid, mi), plv);
                            for _ in 0..2 {
                                let (x, y) = self.sk_spot_near(mi, pt.x, pt.y, 280.0, 380.0);
                                self.sk_spawn(eid, &qid, md, x, y, true);
                            }
                        }
                    } else if d > pt.r * DEFEND_LEAVE && prog > 0 {
                        let p = self.players.get_mut(&eid).unwrap();
                        set_prog(p, &qid, 0);
                        p.toast("Đã rời vị trí — phải giữ lại từ đầu", "bad");
                        self.sk_cleanup(eid, Some(&qid));
                    }
                }
                "escort" => {
                    let Some(es) = data.sk.escorts.get(&def.target) else { continue };
                    let p = self.players.get_mut(&eid).unwrap();
                    if p.sk.escort.is_none() && es.map == mid && dist(px, py, es.from.0, es.from.1) <= ESCORT_START {
                        p.sk.escort = Some(EscortRun { qid: qid.clone(), map: mi, x: es.from.0, y: es.from.1, hp: ESCORT_HP, wp: 0, next_ambush: now + 8000, next_hit: now });
                        p.toast(&format!("Bắt đầu hộ tống {} — đi trước dẫn đường", es.who), "info");
                    }
                }
                "collect" => {
                    // cảnh, hoặc quái rơi vật phẩm không có bãi trên map nhiệm vụ: sinh riêng quái rơi quanh người chơi
                    let Some(md) = data.sk.mob.get(&qid).and_then(|m| data.monsters.get(m)) else { continue };
                    if SCENE_INSTANCE && def.scene && !in_scene {
                        if def.map == mid && !in_safe && self.sk_scene_enter(eid, &qid, false) {
                            return;
                        }
                        continue;
                    }
                    if !SCENE_INSTANCE {
                        continue; // quái chung trên map (add_quest_camps), người chơi tự đi tìm
                    }
                    let camp = data.maps[mi].spawns.iter().any(|s| s.mon == md.id);
                    if def.map != mid || in_safe || (camp && !in_scene) {
                        continue;
                    }
                    let p = self.players.get(&eid).unwrap();
                    let have = crate::items::count(&p.s.bag, &def.target);
                    if have >= def.count || now < p.sk.next_spawn || alive(&qid, p) >= 3 {
                        continue;
                    }
                    self.players.get_mut(&eid).unwrap().sk.next_spawn = now + 2000;
                    let md = if SCENE_INSTANCE && def.scene { scaled(md, plv) } else { md };
                    let (x, y) = self.sk_spot_near(mi, px, py, 260.0, 420.0);
                    self.sk_spawn(eid, &qid, md, x, y, false);
                }
                "kill" | "duel" => {
                    // cảnh (tối giản) hoặc quái không có bãi trên map thường: quái riêng quanh người chơi
                    let Some(md) = data.monsters.get(&def.target) else { continue };
                    if SCENE_INSTANCE && def.scene && !in_scene {
                        if def.map == mid && !in_safe && self.sk_scene_enter(eid, &qid, false) {
                            return;
                        }
                        continue;
                    }
                    if !SCENE_INSTANCE {
                        continue; // quái chung trên map (add_quest_camps), người chơi tự đi tìm
                    }
                    if def.map != mid || in_safe || !((SCENE_INSTANCE && def.scene) || !data.sk.spawned.contains(&def.target)) {
                        continue;
                    }
                    let p = self.players.get(&eid).unwrap();
                    let want = if def.kind == "duel" { 1 } else { (def.count - prog).min(4) as usize };
                    if now < p.sk.next_spawn || alive(&qid, p) >= want {
                        continue;
                    }
                    self.players.get_mut(&eid).unwrap().sk.next_spawn = now + 2000;
                    let md = if SCENE_INSTANCE && def.scene { scaled(md, plv) } else { md };
                    let (x, y) = self.sk_spot_near(mi, px, py, 260.0, 420.0);
                    self.sk_spawn(eid, &qid, md, x, y, false);
                }
                _ => {}
            }
        }
    }

    fn sk_escort_step(&mut self, eid: u32, dt: f32) {
        let data = self.data;
        let now = self.now;
        let Some(p) = self.players.get(&eid) else { return };
        let Some(run) = &p.sk.escort else { return };
        let qid = run.qid.clone();
        let Some(def) = data.quests.get(&qid) else { return };
        let Some(es) = data.sk.escorts.get(&def.target) else { return };
        let mi = self.chans[p.ch].map;
        let (px, py, plv) = (p.s.x, p.s.y, p.s.lv);
        // bị đánh: quái riêng của nhiệm vụ đứng sát đoàn
        let mut hit = 0.0;
        if now >= run.next_hit {
            for (m, q) in &p.sk.mons {
                if *q != qid {
                    continue;
                }
                if let Some((c, i)) = self.mon_loc(*m) {
                    let mo = &self.chans[c].monsters[i];
                    if !mo.dead && dist(mo.x, mo.y, run.x, run.y) <= 90.0 {
                        hit += ESCORT_HP * 0.04;
                    }
                }
            }
        }
        let ambush = now >= run.next_ambush && run.wp > 0;
        let fail = mi != run.map || p.dead || run.hp - hit <= 0.0 || !p.s.quests_active.iter().any(|q| q.id == qid);
        let p = self.players.get_mut(&eid).unwrap();
        if fail {
            p.toast(&format!("Hộ tống thất bại ({}) — quay lại điểm xuất phát để làm lại", es.who), "bad");
            p.send(&json!({"t": "quest_escort", "quest": qid, "state": "fail"}));
            set_prog(p, &qid, 0);
            self.sk_cleanup(eid, Some(&qid));
            return;
        }
        let run = p.sk.escort.as_mut().unwrap();
        if now >= run.next_hit {
            run.next_hit = now + 1000;
            run.hp -= hit;
        }
        if dist(px, py, run.x, run.y) <= ESCORT_FOLLOW {
            let mut mv = ESCORT_SPEED * dt;
            while mv > 0.0 && run.wp < es.path.len() {
                let (tx, ty) = es.path[run.wp];
                let d = dist(run.x, run.y, tx, ty);
                if d <= mv {
                    run.x = tx;
                    run.y = ty;
                    run.wp += 1;
                    mv -= d;
                } else {
                    run.x += (tx - run.x) / d * mv;
                    run.y += (ty - run.y) / d * mv;
                    mv = 0.0;
                }
            }
            if run.wp == 0 && es.path.is_empty() {
                run.wp = 1;
            }
        }
        let (ex, ey, hp, done) = (run.x, run.y, run.hp, run.wp >= es.path.len());
        if self.tick_n % 4 == 0 || done {
            p.send(&json!({"t": "quest_escort", "quest": qid, "state": if done { "done" } else { "run" }, "who": es.who,
                           "x": ex.round(), "y": ey.round(), "hp": hp.max(0.0).round(), "max": ESCORT_HP, "to": [es.to.0.round(), es.to.1.round()]}));
        }
        if done {
            set_prog(p, &qid, def.count);
            p.toast(&format!("Hoàn thành mục tiêu: {} — hãy về trả nhiệm vụ", def.name), "good");
            self.sk_cleanup(eid, Some(&qid));
            return;
        }
        if ambush {
            p.sk.escort.as_mut().unwrap().next_ambush = now + 15_000;
            let md = scaled(self.sk_mob(&qid, mi), plv);
            for _ in 0..2 {
                let (x, y) = self.sk_spot_near(mi, ex, ey, 220.0, 320.0);
                self.sk_spawn(eid, &qid, md, x, y, true);
            }
        }
    }

    /// `quest_choose {quest, pick}` — so với đáp án đúng trong choices.tsv.
    pub fn quest_choose(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let qid = vs(v, "quest").to_string();
        let Some(pick) = vu(v, "pick") else { return };
        let Some(def) = data.quests.get(&qid).filter(|d| d.kind == "choose") else { return };
        let Some(c) = data.sk.choices.get(&def.target) else { return };
        let Some(p) = self.players.get_mut(&eid) else { return };
        if !p.s.quests_active.iter().any(|q| q.id == qid) {
            return;
        }
        let ok = pick as usize == c.answer;
        if ok {
            set_prog(p, &qid, def.count);
            p.send(&json!({"t": "quest_choose_res", "quest": qid, "ok": true}));
        } else {
            p.send(&json!({"t": "quest_choose_res", "quest": qid, "ok": false, "explain": c.explain}));
        }
    }

    /// `codex_list` → danh sách trang Sử Ký (mở / chưa mở).
    pub fn codex_list(&mut self, eid: u32) {
        let data = self.data;
        let Some(p) = self.players.get(&eid) else { return };
        let pages: Vec<Value> =
            data.sk.codex.iter().map(|(id, pg)| json!({"id": id, "year": pg.year, "title": pg.title, "open": p.s.codex.contains(id)})).collect();
        p.send(&json!({"t": "codex_list", "pages": pages}));
    }

    /// `codex_page {id}` → nội dung trang (chỉ trang đã mở).
    pub fn codex_page(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let id = vs(v, "id");
        let Some(p) = self.players.get(&eid) else { return };
        let Some(pg) = data.sk.codex.get(id) else { return };
        if !p.s.codex.iter().any(|c| c == id) {
            return p.toast("Chưa mở trang Sử Ký này", "info");
        }
        p.send(&json!({"t": "codex_page", "id": id, "year": pg.year, "title": pg.title, "text": pg.text}));
    }
}

#[cfg(test)]
mod tests {
    use crate::data::Data;
    use crate::world::dist;
    use std::collections::HashMap;

    /// Bản sao cảnh (T5): vào → chết (hồi sinh trong cảnh) → xong → về chỗ cũ; vào lại dùng lại instance; scene_leave.
    #[test]
    #[ignore = "bản sao cảnh đang tắt (SCENE_INSTANCE = false)"]
    fn su_ky_scene_instance_roundtrip() {
        let rt = tokio::runtime::Runtime::new().unwrap();
        let _g = rt.enter();
        let data: &'static Data = Box::leak(Box::new(Data::new()));
        let dir = std::env::temp_dir().join(format!("sk_scene_test_{}", std::process::id()));
        let (db, guilds, market) = crate::db::open(dir.to_str().unwrap()).unwrap();
        let (ev_tx, _ev_rx) = tokio::sync::mpsc::unbounded_channel();
        let mut w = crate::world::World::new(data, db, guilds, market, ev_tx);
        let (tx, mut rx) = tokio::sync::mpsc::unbounded_channel::<String>();
        // nhiệm vụ cảnh kiểu kill có map thật
        let def = data.quests.values().filter(|q| super::scene_kind(q) && q.kind == "kill" && data.map_idx(&q.map).is_some()).min_by_key(|q| &q.id).unwrap();
        let mi = data.map_idx(&def.map).unwrap();
        let map = &data.maps[mi];
        // một chỗ ngoài vùng an toàn, không bị chặn
        let (x, y) = (0..4000)
            .map(|i| ((i % 60) as f32 * map.w / 60.0 + 30.0, (i / 60) as f32 * map.h / 60.0 + 30.0))
            .find(|&(x, y)| !map.blocked(x, y, 20.0) && !map.in_safe(x, y))
            .unwrap();
        let mut s = crate::player::PlayerSave::default();
        s.name = "SceneTest".into();
        s.cls = "chien".into();
        s.lv = def.lv.max(1);
        s.normalize(data);
        s.map = map.id.clone();
        s.x = x;
        s.y = y;
        s.quests_active.push(crate::player::QuestProg { id: def.id.clone(), prog: 0 });
        let eid = 1;
        let mut p = crate::player::Player::new(eid, 1, tx, s);
        p.recalc(data);
        p.s.hp = p.st.hp;
        let home = w.instance(mi, 0);
        p.ch = home;
        w.players.insert(eid, p);
        // ra ngoài vùng an toàn trên map nhiệm vụ → tự vào cảnh
        w.sk_player(eid, 0.2);
        let sc = w.players[&eid].sk.scene.as_ref().expect("phải vào cảnh").inst;
        assert_ne!(sc, home);
        assert!(w.chans[sc].scene && w.players[&eid].ch == sc);
        assert!(!w.inst.values().any(|&i| i == sc), "cảnh không được nằm trong danh sách kênh");
        assert!(w.chans[sc].monsters.is_empty(), "bản sao không có quái thường");
        let mut got = String::new();
        while let Ok(m) = rx.try_recv() {
            got.push_str(&m);
        }
        assert!(got.contains("\"t\":\"scene\"") && got.contains("\"state\":\"enter\""), "thiếu gói scene enter");
        // quái nhiệm vụ sinh trong bản sao, theo cấp người chơi, chỉ của người này
        w.now += 5000;
        w.sk_player(eid, 0.2);
        let mons: Vec<_> = w.chans[sc].monsters.iter().filter(|m| !m.dead).collect();
        assert!(!mons.is_empty(), "không sinh quái cảnh");
        assert!(mons.iter().all(|m| m.owner == eid && m.def.id == def.target));
        // chết → hồi sinh ngay trong cảnh, tiến độ về 0
        {
            let p = w.players.get_mut(&eid).unwrap();
            p.s.quests_active[0].prog = 1;
            p.dead = true;
        }
        w.respawn(eid);
        let p = &w.players[&eid];
        assert!(!p.dead && p.ch == sc && p.s.quests_active[0].prog == 0, "chết trong cảnh phải làm lại tại chỗ");
        // xong → về chỗ cũ
        w.players.get_mut(&eid).unwrap().s.quests_active[0].prog = def.count;
        w.sk_player(eid, 0.2);
        let p = &w.players[&eid];
        assert!(p.sk.scene.is_none() && p.ch == home, "xong cảnh phải về kênh cũ");
        assert!((p.s.x - x).abs() < 1.0 && (p.s.y - y).abs() < 1.0 && p.s.map == map.id, "về đúng chỗ cũ");
        assert!(w.scene_free.contains(&sc), "instance trống được giữ lại");
        // vào lại (gói scene_enter) dùng lại instance; scene_leave → về
        w.players.get_mut(&eid).unwrap().s.quests_active[0].prog = 0;
        assert!(w.sk_scene_enter(eid, &def.id, true));
        assert_eq!(w.players[&eid].ch, sc);
        w.sk_scene_leave(eid, "leave");
        assert_eq!(w.players[&eid].ch, home);
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn su_ky_loads_2000_and_main_chain_reaches_280() {
        let d = Data::new();
        assert!(d.sk.skipped.is_empty(), "nhiệm vụ bị bỏ qua: {:?}", d.sk.skipped);
        let sk: Vec<_> = d.quests.values().filter(|q| q.year > 0).collect();
        assert_eq!(sk.len(), 2000, "số nhiệm vụ Sử Ký");
        assert_eq!(d.sk.loaded, 2000);
        // chuỗi Chính sử từ q1, không rẽ nhánh, tới năm 280
        let mut children: HashMap<&str, Vec<&str>> = HashMap::new();
        for q in &sk {
            if let Some(p) = &q.prereq {
                children.entry(p.as_str()).or_default().push(q.id.as_str());
            }
        }
        let (mut cur, mut last) = ("q1", 0);
        let mut chain: std::collections::HashSet<&str> = Default::default();
        loop {
            chain.insert(cur);
            let q = &d.quests[cur];
            assert!(q.year >= last, "năm lùi ở {cur}");
            last = q.year;
            let nxt: Vec<&str> = children
                .get(cur)
                .map(|v| v.iter().copied().filter(|c| d.quests[*c].qtype == "chinh_su" && !c.starts_with("qd")).collect())
                .unwrap_or_default();
            assert!(nxt.len() <= 1, "chuỗi rẽ nhánh ở {cur}: {nxt:?}");
            match nxt.first() {
                Some(c) => cur = c,
                None => break,
            }
        }
        assert_eq!(last, 280, "chuỗi Chính sử dừng ở {cur} (năm {last})");
        // ngoài chuỗi chỉ được là nhiệm vụ phụ cũ (sp…) không prereq (DINH_DANG_DU_LIEU.md §2)
        for q in sk.iter().filter(|q| q.qtype == "chinh_su" && !q.id.starts_with("qd") && !chain.contains(q.id.as_str())) {
            assert!(q.id.starts_with("sp") && q.prereq.is_none(), "chuỗi Chính sử đứt: {} không nằm trên chuỗi từ q1", q.id);
        }
        assert!(chain.len() > 900, "chuỗi Chính sử: {}", chain.len());
        // mọi mã tham chiếu tồn tại
        for q in &sk {
            assert!(d.npcs.iter().any(|n| n.id == q.npc), "{}: NPC {}", q.id, q.npc);
            assert!(d.map_idx(&q.map).is_some() || q.map.is_empty(), "{}: map {}", q.id, q.map);
            if let Some(c) = &q.codex {
                assert!(d.sk.codex.contains_key(c), "{}: codex {c}", q.id);
            }
        }
        assert!(d.sk.codex.len() >= 90, "trang Sử Ký: {}", d.sk.codex.len());
    }
    /// 200+ nhiệm vụ đầu (184–192) chơi được thật: NPC / quái / nguồn vật phẩm / điểm / hộ tống / node đều có trên đúng
    /// map, đi tới được (nav + cổng / Trạm dịch ở cấp nhiệm vụ), đặt tay (placements.tsv), không tự xong, không quái tạm.
    #[test]
    fn su_ky_184_192_playable() {
        playable(184, 192, 200);
    }
    #[test]
    fn su_ky_193_200_playable() {
        playable(193, 200, 1);
    }
    #[test]
    fn su_ky_201_210_playable() {
        playable(201, 210, 1);
    }
    #[test]
    fn su_ky_211_220_playable() {
        playable(211, 220, 1);
    }
    #[test]
    fn su_ky_221_235_playable() {
        playable(221, 235, 1);
    }
    #[test]
    fn su_ky_236_255_playable() {
        playable(236, 255, 1);
    }
    #[test]
    fn su_ky_256_280_playable() {
        playable(256, 280, 1);
    }
    /// Kiểm nhiệm vụ năm lo..=hi chơi được thật (ít nhất `min` nhiệm vụ).
    fn playable(lo: u32, hi: u32, min: usize) {
        use std::collections::{HashSet, VecDeque};
        let d = Data::new();
        assert!(d.sk.place_warn.is_empty(), "toạ độ đặt tay bị dời: {:#?}", d.sk.place_warn);
        let qs: Vec<_> = d.quest_order.iter().map(|id| &d.quests[id]).filter(|q| (lo..=hi).contains(&(q.year as u32))).collect();
        assert!(qs.len() >= min, "số nhiệm vụ {lo}–{hi}: {}", qs.len());
        let reach: Vec<Vec<bool>> = d.maps.iter().map(|m| m.nav.flood(m.nav.cell_of(m.spawn.0, m.spawn.1))).collect();
        let walk = |mi: usize, x: f32, y: f32| d.maps[mi].nav.reach_near(&reach[mi], x, y, 48.0);
        // map tới được ở cấp lv: Trạm dịch (đủ cấp, hoặc nhiệm vụ đang nhận ở vùng đó) rồi đi qua cổng (min_lv)
        let maps_at = |lv: u32, qmap: &str| -> HashSet<usize> {
            let qreg = d.map_idx(qmap).map(|i| d.maps[i].region);
            let mut seen: HashSet<usize> = HashSet::new();
            let mut dq: VecDeque<usize> = VecDeque::new();
            for (hub, _, min, _) in &d.travel {
                if let Some(i) = d.map_idx(hub) {
                    if *min <= lv || Some(d.maps[i].region) == qreg {
                        seen.insert(i);
                        dq.push_back(i);
                    }
                }
            }
            while let Some(i) = dq.pop_front() {
                for p in &d.maps[i].portals {
                    if p.min_lv <= lv && walk(i, p.rect[0] + p.rect[2] / 2.0, p.rect[1] + p.rect[3] / 2.0) {
                        if let Some(j) = d.map_idx(&p.to) {
                            if seen.insert(j) {
                                dq.push_back(j);
                            }
                        }
                    }
                }
            }
            seen
        };
        let npc_ok = |id: &str, mi: Option<usize>, ok_maps: &HashSet<usize>| {
            d.npcs.iter().any(|n| {
                n.id == id
                    && d.map_idx(&n.map).map(|j| mi.map(|m| m == j).unwrap_or(true) && ok_maps.contains(&j) && walk(j, n.x, n.y)).unwrap_or(false)
            })
        };
        let mut errs: Vec<String> = vec![];
        for q in &qs {
            let mut e = |s: String| errs.push(format!("{} ({} lv{}): {s}", q.id, q.kind, q.lv));
            let Some(mi) = d.map_idx(&q.map) else {
                e(format!("map {} không có", q.map));
                continue;
            };
            let ok_maps = maps_at(q.lv, &q.map);
            if !ok_maps.contains(&mi) {
                e(format!("map {} không tới được ở cấp {}", q.map, q.lv));
            }
            if !npc_ok(&q.npc, None, &ok_maps) {
                e(format!("NPC giao {} không đứng ở map tới được", q.npc));
            }
            if q.auto {
                e("tự xong khi nhận".into());
            }
            let pt_ok = |id: &str| d.sk.points.get(id).map(|p| p.map == q.map && walk(mi, p.x, p.y) && d.sk.placed.contains(&format!("point:{id}"))).unwrap_or(false);
            match q.kind.as_str() {
                "talk" => {
                    if !npc_ok(&q.target, Some(mi), &ok_maps) {
                        e(format!("NPC {} không đứng trên {}", q.target, q.map));
                    }
                }
                "kill" | "duel" => match d.monsters.get(&q.target) {
                    None => e(format!("quái {} không có", q.target)),
                    Some(m) => {
                        if m.color == "#7A7A7A" {
                            e(format!("quái {} là quái tạm", q.target));
                        }
                        let camp = d.maps[mi].spawns.iter().any(|s| s.mon == q.target);
                        // không cảnh: quái thật (bãi hoặc sinh riêng) phải gần cấp nhiệm vụ; cảnh: theo cấp người chơi
                        if !q.scene && (m.lv as i64 - q.lv as i64).abs() > 10 {
                            e(format!("quái {} cấp {} lệch cấp nhiệm vụ", q.target, m.lv));
                        }
                        if !camp && !q.scene && d.sk.spawned.contains(&q.target) {
                            e(format!("quái {} không có bãi trên {}", q.target, q.map));
                        }
                    }
                },
                "collect" => {
                    let node = d.maps.iter().enumerate().any(|(j, m)| {
                        ok_maps.contains(&j) && m.nodes.iter().any(|n| d.node_kinds.get(&n.kind).map(|k| k.item == q.target).unwrap_or(false) && walk(j, n.x, n.y))
                    });
                    let drop = d.monsters.values().filter(|m| m.drops.iter().any(|x| x.item == q.target)).any(|m| {
                        d.maps[mi].spawns.iter().any(|s| s.mon == m.id) || d.sk.mob.get(&q.id) == Some(&m.id)
                    });
                    let recipe = d.recipes.iter().any(|r| r.out == q.target);
                    if !(node || drop || recipe) {
                        e(format!("vật phẩm {} không có nguồn", q.target));
                    }
                }
                "craft" => {
                    if !d.recipes.iter().any(|r| r.out == q.target) {
                        e(format!("không có công thức {}", q.target));
                    }
                }
                "gather" => {
                    let ok = d.maps[mi].nodes.iter().any(|n| d.node_kinds.get(&n.kind).map(|k| k.item == q.target).unwrap_or(false) && walk(mi, n.x, n.y));
                    if !ok {
                        e(format!("không có node {} trên {}", q.target, q.map));
                    }
                }
                "reach" | "defend" => {
                    if !pt_ok(&q.target) {
                        e(format!("điểm {} sai map / không tới được / chưa đặt tay", q.target));
                    }
                    if q.kind == "defend" && !d.sk.mob.contains_key(&q.id) {
                        e("defend không có quái đánh vào".into());
                    }
                }
                "escort" => match d.sk.escorts.get(&q.target) {
                    None => e(format!("hộ tống {} không có", q.target)),
                    Some(es) => {
                        let end = es.path.last().copied().unwrap_or(es.from);
                        if es.map != q.map || !walk(mi, es.from.0, es.from.1) || dist(end.0, end.1, es.to.0, es.to.1) > 60.0 || es.path.is_empty() {
                            e(format!("hộ tống {} sai map / không có đường", q.target));
                        }
                        if !d.sk.placed.contains(&format!("escort:{}", q.target)) {
                            e(format!("hộ tống {} chưa đặt tay", q.target));
                        }
                    }
                },
                "choose" => {
                    if !d.sk.choices.contains_key(&q.target) {
                        e(format!("câu hỏi {} không có", q.target));
                    }
                }
                k => e(format!("loại {k} chưa kiểm")),
            }
        }
        assert!(errs.is_empty(), "{} lỗi:\n{}", errs.len(), errs.join("\n"));
    }
    /// Không NPC nào (cố định, Sử Ký đặt tay hay tự đặt) đứng trong va chạm nhà / cây / tường / vật (va chạm phủ thân).
    #[test]
    fn no_npc_inside_obstacles() {
        let d = Data::new();
        let mut bad = vec![];
        for n in &d.npcs {
            let Some(mi) = d.map_idx(&n.map) else { continue };
            let m = &d.maps[mi];
            if let Some(o) = m.col.obs.iter().find(|o| o.kind != "npc" && o.shape.hits(n.x, n.y, 12.0)) {
                bad.push(format!("{} @{} ({}, {}) trong {}", n.id, n.map, n.x, n.y, o.kind));
            }
            let reach = m.nav.flood(m.nav.cell_of(m.spawn.0, m.spawn.1));
            if !m.nav.reach_near(&reach, n.x, n.y, 60.0) {
                bad.push(format!("{} @{} ({}, {}) không đi tới được", n.id, n.map, n.x, n.y));
            }
        }
        assert!(bad.is_empty(), "{} NPC đứng trong vật:\n{}", bad.len(), bad.join("\n"));
    }
    /// Mỗi NPC một chỗ: hai NPC cùng map cách nhau ≥ 64 px (khu phố / đặt tay / chỗ cố định).
    #[test]
    fn npcs_not_crowded() {
        let d = Data::new();
        let mut bad = vec![];
        for (i, a) in d.npcs.iter().enumerate() {
            for b in d.npcs.iter().skip(i + 1) {
                if a.map == b.map && dist(a.x, a.y, b.x, b.y) < 64.0 {
                    bad.push(format!("{} / {} @{} ({}, {}) – ({}, {})", a.id, b.id, a.map, a.x, a.y, b.x, b.y));
                }
            }
        }
        assert!(bad.is_empty(), "{} cặp NPC chen nhau:\n{}", bad.len(), bad.join("\n"));
    }
    /// Mọi cổng trên mọi map: đi tới được từ điểm vào map, map đích tồn tại, chỗ đến ở map đích đi được.
    #[test]
    fn all_portals_reachable() {
        let d = Data::new();
        let mut bad = vec![];
        for m in &d.maps {
            let reach = m.nav.flood(m.nav.cell_of(m.spawn.0, m.spawn.1));
            for p in &m.portals {
                let (x, y) = (p.rect[0] + p.rect[2] / 2.0, p.rect[1] + p.rect[3] / 2.0);
                if !m.nav.reach_near(&reach, x, y, 120.0) {
                    bad.push(format!("{} → {}: cổng không tới được", m.id, p.to));
                }
                match d.map_idx(&p.to) {
                    None => bad.push(format!("{} → {}: map đích không có", m.id, p.to)),
                    Some(j) => {
                        let t = &d.maps[j];
                        let r2 = t.nav.flood(t.nav.cell_of(t.spawn.0, t.spawn.1));
                        if !t.nav.reach_near(&r2, p.to_pos.0, p.to_pos.1, 120.0) {
                            bad.push(format!("{} → {}: chỗ đến ({}, {}) không đi được", m.id, p.to, p.to_pos.0, p.to_pos.1));
                        }
                    }
                }
            }
        }
        assert!(bad.is_empty(), "{}", bad.join("\n"));
    }
    /// Bãi quái sau khi nạp Sử Ký (docs/SPAWN_ZONE.md): quái của mọi nhiệm vụ kill / duel / collect có trên map nhiệm vụ;
    /// tướng có tên đứng một mình (1 con); bãi không đè nhau; bãi không trong vùng an toàn / khu phố; map farm chưa chạm
    /// trần tổng quái thì không còn khoảng trống ≥ GAP_FILL.
    #[test]
    fn quest_camps_spread() {
        use crate::mapgen::{map_role, open_spot, role_total, Role, CAMP_MIN, GAP_FILL, NEW_CAMP_R};
        let d = Data::new();
        let mut bad = vec![];
        for q in d.quests.values() {
            let mon = match q.kind.as_str() {
                "kill" | "duel" => &q.target,
                "collect" => match d.sk.mob.get(&q.id) {
                    Some(m) => m,
                    None => continue,
                },
                _ => continue,
            };
            let Some(mi) = d.map_idx(&q.map) else { continue };
            if d.monsters.contains_key(mon) && !d.maps[mi].spawns.iter().any(|s| &s.mon == mon) {
                bad.push(format!("{} ({}): {mon} không có trên {}", q.id, q.kind, q.map));
            }
        }
        for m in &d.maps {
            for (i, a) in m.spawns.iter().enumerate() {
                if m.in_safe(a.x, a.y) || m.zones.iter().any(|z| z.name == "Khu phố" && crate::data::in_rect(&z.rect, a.x, a.y)) {
                    bad.push(format!("{}: bãi {} ({}, {}) trong vùng an toàn / khu phố", m.id, a.mon, a.x, a.y));
                }
                for b in &m.spawns[i + 1..] {
                    let dd = dist(a.x, a.y, b.x, b.y);
                    if dd > 1.0 && a.r > 0.0 && b.r > 0.0 && dd < a.r + b.r {
                        bad.push(format!("{}: bãi {} ({}, {}) đè bãi {} ({}, {})", m.id, a.mon, a.x, a.y, b.mon, b.x, b.y));
                    }
                }
            }
            if map_role(&m.id) == Role::Farm && m.spawns.iter().map(|s| s.count).sum::<u32>() + CAMP_MIN <= role_total(Role::Farm).1 {
                let reach = m.nav.flood(m.nav.cell_of(m.spawn.0, m.spawn.1));
                if let Some((x, y, gap)) = open_spot(m, NEW_CAMP_R, &super::camp_avoid(&d, &d.sk, d.map_idx(&m.id).unwrap()), &reach) {
                    if gap >= GAP_FILL {
                        bad.push(format!("{}: còn khoảng trống ({x}, {y}) cách bãi gần nhất {gap:.0}", m.id));
                    }
                }
            }
        }
        // tướng có tên (chỉ cần hạ 1) do Sử Ký thêm: 1 con, không nhân bản thành bãi
        for (id, m) in [("cao_can", "ho_lao_quan"), ("tran_tuu", "ben_song_hoai"), ("thanh_nghi", "dong_quan")] {
            let n: u32 = d.maps[d.map_idx(m).unwrap()].spawns.iter().filter(|s| s.mon == id).map(|s| s.count).sum();
            if n != 1 {
                bad.push(format!("{m}: {id} có {n} con (tướng có tên phải 1)"));
            }
        }
        // Kỵ Binh Khăn Vàng (Sử Ký 184 diệt 15 trong doanh trại; 184 / 191 / 193 diệt 10–12 ở Đồi Bắc / Đồng Lúa Hoang / Từ Châu)
        for (m, min) in [("trai_khan_vang", 9), ("doi_bac", 6), ("dong_lua_hoang", 6), ("thanh_tu_chau", 6)] {
            let n: u32 = d.maps[d.map_idx(m).unwrap()].spawns.iter().filter(|s| s.mon == "khan_vang_ky_binh").map(|s| s.count).sum();
            if n < min {
                bad.push(format!("{m}: Kỵ Binh Khăn Vàng {n} con < {min}"));
            }
        }
        assert!(bad.is_empty(), "{} lỗi bãi quái:\n{}", bad.len(), bad.join("\n"));
    }
}
#[cfg(test)]
mod gen {
    use super::*;
    /// Từ khoá mô tả → loại đồ vật / tên vùng gợi ý chỗ đặt.
    const KEYS: &[(&[&str], &[&str])] = &[
        (&["cổng", "cửa", "ải", "quan "], &["gate", "hulao_gate", "jiameng_gate", "watergate", "camp_gate", "PORTAL"]),
        (&["bến", "sông", "thuyền", "bờ", "đò", "thủy", "nước", "hồ", "giang"], &["jetty", "boat", "mooring", "reeds", "warship", "WATER"]),
        (&["trại", "doanh", "lều", "trướng", "đồn", "quân"], &["tent", "rampart", "palisade", "banner", "weapon_rack", "yurt"]),
        (&["kho", "lương", "thóc"], &["granary", "store", "crates", "supply", "cart"]),
        (&["rừng", "trúc", "cây", "lùm"], &["tree", "bamboo", "pine", "willow", "ancient", "poplar"]),
        (&["núi", "đỉnh", "dốc", "gò", "đá", "vách", "đèo", "hang", "hẻm"], &["rock", "boulders", "cliff", "peak", "cave", "mound"]),
        (&["ruộng", "đồng", "lúa", "đê"], &["dry_grass", "rice", "scarecrow", "sandbags"]),
        (&["phủ", "dinh", "nha", "thành", "cung", "điện", "nhà", "phố", "chợ", "miếu", "đền", "lầu", "tháp", "đài"], &["house", "yamen", "palace", "tower", "censer", "lantern", "SAFE"]),
        (&["lửa", "cháy", "khói"], &["blaze", "fire", "burnt", "smoke"]),
    ];
    struct Ctx<'a> {
        d: &'a Data,
        reach: HashMap<usize, Vec<bool>>,
        used: HashMap<usize, Vec<(f32, f32, bool)>>,
    }
    impl<'a> Ctx<'a> {
        fn ok(&mut self, mi: usize, x: f32, y: f32, npc: bool, sep: f32) -> bool {
            let m = &self.d.maps[mi];
            let rc = self.reach.entry(mi).or_insert_with(|| m.nav.flood(m.nav.cell_of(m.spawn.0, m.spawn.1)));
            if !(x > 100.0 && y > 100.0 && x < m.w - 100.0 && y < m.h - 100.0) || m.blocked(x, y, 30.0) || m.portal_at(x, y).is_some() || !m.nav.reach_near(rc, x, y, 40.0) {
                return false;
            }
            if m.col.obs.iter().any(|o| o.shape.hits(x, y, 26.0)) {
                return false;
            }
            let used = self.used.entry(mi).or_insert_with(|| {
                let mut v: Vec<(f32, f32, bool)> = self.d.npcs.iter().filter(|n| n.map == m.id).map(|n| (n.x, n.y, true)).collect();
                v.extend(m.nodes.iter().map(|n| (n.x, n.y, false)));
                v.extend(self.d.sk.points.values().filter(|p| p.map == m.id).map(|p| (p.x, p.y, false)));
                v
            });
            let need = |o_npc: bool| if npc && o_npc { 100.0 } else if npc || o_npc { 70.0 } else { sep };
            !used.iter().any(|(ux, uy, un)| dist(*ux, *uy, x, y) < need(*un))
        }
        fn take(&mut self, mi: usize, x: f32, y: f32, npc: bool) -> (f32, f32) {
            self.used.get_mut(&mi).unwrap().push((x, y, npc));
            (x.round(), y.round())
        }
        /// Ứng viên neo theo mô tả; trả danh sách (x, y) neo.
        fn anchors(&self, mi: usize, desc: &str) -> Vec<(f32, f32)> {
            let m = &self.d.maps[mi];
            let low = desc.to_lowercase();
            let mut out = vec![];
            // tên vùng trùng chữ trong mô tả
            for z in &m.zones {
                let zl = z.name.to_lowercase();
                if zl != "khu phố" && zl.split(' ').filter(|w| w.chars().count() > 2).any(|w| low.contains(w)) && low.contains(&zl) {
                    out.push((z.rect[0] + z.rect[2] / 2.0, z.rect[1] + z.rect[3] / 2.0));
                }
            }
            for (words, kinds) in KEYS {
                if !words.iter().any(|w| low.contains(w)) {
                    continue;
                }
                for k in *kinds {
                    match *k {
                        "PORTAL" => out.extend(m.portals.iter().map(|p| (p.rect[0] + p.rect[2] / 2.0, p.rect[1] + p.rect[3] / 2.0))),
                        "WATER" => out.extend(m.water.iter().flat_map(|w| w.pts.iter().copied())),
                        "SAFE" if m.safe[2] > 0.0 => out.push((m.safe[0] + m.safe[2] / 2.0, m.safe[1] + m.safe[3] / 2.0)),
                        _ => out.extend(m.deco.iter().filter(|(dk, _, _)| dk.contains(k)).map(|(_, x, y)| (*x, *y))),
                    }
                }
            }
            out
        }
        fn ring(&mut self, mi: usize, c: (f32, f32), r0: f32, r1: f32, npc: bool, sep: f32, salt: u32) -> Option<(f32, f32)> {
            let mut r = r0;
            while r <= r1 {
                for a in 0..24 {
                    let ang = (a as f32 + salt as f32 * 0.61) / 24.0 * std::f32::consts::TAU;
                    let (x, y) = (c.0 + ang.cos() * r, c.1 + ang.sin() * r);
                    if self.ok(mi, x, y, npc, sep) {
                        return Some(self.take(mi, x, y, npc));
                    }
                }
                r += 30.0;
            }
            None
        }
        fn npc_spot(&mut self, mi: usize, salt: u32) -> (f32, f32) {
            let m = &self.d.maps[mi];
            let center = if m.safe[2] > 0.0 { (m.safe[0] + m.safe[2] / 2.0, m.safe[1] + m.safe[3] / 2.0) } else { m.spawn };
            // trước cửa nhà / phủ / lều gần khu an toàn
            let mut bld: Vec<(f32, f32)> = m
                .deco
                .iter()
                .filter(|(k, _, _)| ["house", "yamen", "tent", "palace", "hut", "yurt", "store", "granary"].iter().any(|w| k.contains(w)))
                .map(|(_, x, y)| (*x, *y))
                .collect();
            bld.sort_by(|a, b| dist(a.0, a.1, center.0, center.1).partial_cmp(&dist(b.0, b.1, center.0, center.1)).unwrap());
            for (bx, by) in bld.into_iter().take(60) {
                for dy in [70.0, 100.0, 130.0] {
                    for dx in [0.0, -40.0, 40.0] {
                        if self.ok(mi, bx + dx, by + dy, true, 0.0) {
                            return self.take(mi, bx + dx, by + dy, true);
                        }
                    }
                }
            }
            self.ring(mi, center, 120.0, 2500.0, true, 0.0, salt).unwrap_or(m.spawn)
        }
        fn point_spot(&mut self, mi: usize, desc: &str, salt: u32) -> (f32, f32) {
            let m = &self.d.maps[mi];
            let mut an = self.anchors(mi, desc);
            let n = an.len().max(1);
            an.rotate_left(salt as usize % n);
            for a in an.iter().take(40) {
                if let Some(p) = self.ring(mi, *a, 60.0, 400.0, false, 220.0, salt) {
                    return p;
                }
            }
            self.ring(mi, m.spawn, 500.0, 4000.0, false, 220.0, salt).or_else(|| self.ring(mi, m.spawn, 150.0, 4000.0, false, 120.0, salt)).unwrap_or(m.spawn)
        }
    }

    /// Dời dòng `npc` đặt tay (từ mục 193–200 trở đi) đang đứng trong dải "Khu phố" sang chỗ hợp vai (`RolePlacer`).
    /// `SK_OUT=file cargo test --release regen_npc_rows -- --ignored` rồi chép file vào content/su_ky/placements.tsv.
    #[test]
    #[ignore]
    fn regen_npc_rows() {
        let d = Data::new();
        let src = std::fs::read_to_string(content_dir().unwrap().join("placements.tsv")).unwrap();
        let mut rp = RolePlacer::default();
        let (mut on, mut moved, mut kept) = (false, 0, 0);
        let mut out = vec![];
        for line in src.lines() {
            if line.starts_with("# ---------------- 193–200") {
                on = true;
            }
            let c: Vec<&str> = line.split('\t').collect();
            if !on || c.len() < 5 || c[0] != "npc" {
                out.push(line.to_string());
                continue;
            }
            let map = map_alias(&d, c[2]);
            let mi = d.map_idx(&map).unwrap();
            let (x, y) = (c[3].parse::<f32>().unwrap(), c[4].parse::<f32>().unwrap());
            let in_kp = d.maps[mi].zones.iter().any(|z| z.name == "Khu phố" && x >= z.rect[0] && y >= z.rect[1] && x <= z.rect[0] + z.rect[2] && y <= z.rect[1] + z.rect[3]);
            let n = d.npcs.iter().find(|n| n.id == c[1]);
            let role = n.map(|n| npc_role(&n.name, &n.title, "")).unwrap_or(Role::Lord);
            match (in_kp, rp.place(&d, mi, c[1], role)) {
                (true, Some((nx, ny))) => {
                    let mut c2: Vec<String> = c.iter().map(|s| s.to_string()).collect();
                    c2[3] = nx.to_string();
                    c2[4] = ny.to_string();
                    out.push(c2.join("\t"));
                    moved += 1;
                }
                _ => {
                    out.push(line.to_string());
                    kept += 1;
                }
            }
        }
        println!("dời {moved}, giữ {kept}");
        std::fs::write(std::env::var("SK_OUT").unwrap_or("/tmp/placements.tsv".into()), out.join("\n") + "\n").unwrap();
    }

    /// Sinh dòng placements.tsv cho các nhiệm vụ năm `SK_GEN` (vd 193-200) còn thiếu: NPC giao / NPC talk / điểm / hộ tống.
    #[test]
    #[ignore]
    fn gen_placements() {
        let rng = std::env::var("SK_GEN").unwrap_or("193-280".into());
        let (lo, hi) = rng.split_once('-').map(|(a, b)| (a.parse::<u16>().unwrap(), b.parse::<u16>().unwrap())).unwrap();
        let d = Data::new();
        let mut c = Ctx { d: &d, reach: HashMap::new(), used: HashMap::new() };
        let mut rp = RolePlacer::default();
        let mut done: HashSet<String> = HashSet::new();
        let mut out: Vec<String> = vec![];
        let mut salt = 0u32;
        let on = |id: &str, map: &str| d.npcs.iter().any(|n| n.id == id && n.map == map);
        let qs: Vec<_> = d.quest_order.iter().map(|id| &d.quests[id]).filter(|q| (lo..=hi).contains(&q.year)).collect();
        let mut year = 0;
        for q in qs {
            let Some(mi) = d.map_idx(&q.map) else { continue };
            salt += 1;
            if q.year != year {
                year = q.year;
                out.push(format!("# ---- {year}"));
            }
            let mut npc = |c: &mut Ctx, id: &str, out: &mut Vec<String>| {
                let k = format!("npc:{id}@{}", q.map_raw);
                if on(id, &q.map) || !done.insert(k) {
                    return;
                }
                // chỗ hợp vai trước (phủ / doanh / bến / chợ), hết chỗ mới về nhà gần khu an toàn
                let role = d.npcs.iter().find(|n| n.id == id).map(|n| npc_role(&n.name, &n.title, "")).unwrap_or(Role::Lord);
                let (x, y) = match rp.place(c.d, mi, id, role) {
                    Some(p) => {
                        c.ok(mi, p.0, p.1, true, 0.0); // mở danh sách chỗ đã dùng của map
                        c.take(mi, p.0, p.1, true)
                    }
                    None => c.npc_spot(mi, salt),
                };
                out.push(format!("npc\t{id}\t{}\t{x}\t{y}\t\t\t{}", q.map_raw, q.name));
            };
            if !d.npcs.iter().any(|n| n.id == q.npc && d.map_idx(&n.map).map(|j| d.maps[j].region == d.maps[mi].region).unwrap_or(false)) {
                npc(&mut c, &q.npc, &mut out);
            }
            if q.kind == "talk" {
                npc(&mut c, &q.target, &mut out);
            }
            if matches!(q.kind.as_str(), "reach" | "defend") {
                if let Some(p) = d.sk.points.get(&q.target) {
                    if !d.sk.placed.contains(&format!("point:{}", p.id)) && done.insert(format!("point:{}", p.id)) {
                        if let Some(pm) = d.map_idx(&p.map) {
                            let (x, y) = c.point_spot(pm, &p.desc, salt);
                            out.push(format!("point\t{}\t{}\t{x}\t{y}\t\t\t{}", p.id, p.map_raw, p.desc));
                        }
                    }
                }
            }
            if matches!(q.kind.as_str(), "gather" | "collect") {
                let kinds: Vec<&NodeKind> = d.node_kinds.values().filter(|k| k.item == q.target && !d.sk.placed.contains(&format!("node:{}", k.id))).collect();
                for k in kinds {
                    if !done.insert(format!("node:{}", k.id)) {
                        continue;
                    }
                    let Some(nm) = d.maps.iter().position(|m| m.nodes.iter().any(|n| n.kind == k.id)) else { continue };
                    // chỗ cũ (đặt tự động) bỏ khỏi danh sách tránh; chọn 3 chỗ theo tên node
                    let raw = d.quests.values().find(|o| o.target == k.item && o.map == d.maps[nm].id).map(|o| o.map_raw.clone()).unwrap_or(d.maps[nm].id.clone());
                    let a = c.point_spot(nm, &k.name, salt);
                    out.push(format!("node\t{}\t{raw}\t{}\t{}\t\t\t{}", k.id, a.0, a.1, k.name));
                    for t in 0..2 {
                        let b = c.ring(nm, a, 100.0, 400.0, false, 90.0, salt + t).unwrap_or(a);
                        out.push(format!("node\t{}\t{raw}\t{}\t{}", k.id, b.0, b.1));
                    }
                }
            }
            if q.kind == "escort" {
                if let Some(e) = d.sk.escorts.get(&q.target) {
                    if !d.sk.placed.contains(&format!("escort:{}", e.id)) && done.insert(format!("escort:{}", e.id)) {
                        let em = d.map_idx(&e.map).unwrap();
                        let (fd, td) = e.note.split_once(" → ").map(|(a, b)| (a.to_string(), b.split(';').next().unwrap_or("").to_string())).unwrap_or_default();
                        let a = c.point_spot(em, &fd, salt);
                        // cuối: theo mô tả, cách đầu 900–2600 px, có đường
                        let mut best = None;
                        for t in 0..12 {
                            let b = c.point_spot(em, &td, salt + t * 7);
                            let dd = dist(a.0, a.1, b.0, b.1);
                            let pr = d.maps[em].nav.find_path(a, b, 200_000, &|_| false);
                            if pr.reached && (900.0..2600.0).contains(&dd) {
                                best = Some(b);
                                break;
                            }
                        }
                        let b = best.unwrap_or_else(|| {
                            let mut r = None;
                            for t in 0..40 {
                                if let Some(b) = c.ring(em, a, 1000.0, 1600.0, false, 150.0, salt + t) {
                                    if d.maps[em].nav.find_path(a, b, 200_000, &|_| false).reached {
                                        r = Some(b);
                                        break;
                                    }
                                }
                            }
                            r.unwrap_or(a)
                        });
                        out.push(format!("escort\t{}\t{}\t{}\t{}\t{}\t{}\t{} ({})", e.id, e.map_raw, a.0, a.1, b.0, b.1, e.who, e.note));
                    }
                }
            }
        }
        let f = std::env::var("SK_OUT").unwrap_or("/tmp/sk_gen.tsv".into());
        std::fs::write(&f, out.join("\n") + "\n").unwrap();
        println!("GEN {} dòng → {f}", out.len());
    }
}

#[cfg(test)]
mod e2e;
