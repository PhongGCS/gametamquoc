//! Sử Ký — nhiệm vụ theo năm 184–280 đọc từ `server/content/su_ky` (docs/su_ky/DINH_DANG_DU_LIEU.md).
//!
//! * `load` (lúc khởi động, trong `Data::new`): nạp `quests/*.tsv` (19 cột), `reg/*/*.tsv`, `codex/*.md`.
//!   Nhiệm vụ trùng mã nhiệm vụ cũ trong code (q1, q2_xx, sp…, qd…) → bản TSV thay bản code (giữ vị trí trong
//!   `quest_order`, tiến độ đã lưu theo mã vẫn đúng). Lỗi dữ liệu → log `file:dòng`, bỏ qua nhiệm vụ đó.
//! * Loại mới: reach · defend · escort · duel · choose (chạy ở `World::sk_tick`, gói tin trong docs/PROTOCOL.md).
//! * "Cảnh" (`scene=1`) — BẢN TỐI GIẢN: chưa có map bản sao; quái của nhiệm vụ sinh riêng cho người nhận
//!   (Monster.owner, chỉ người đó đánh / bị đánh), theo cấp người chơi, quanh người chơi trên map nhiệm vụ,
//!   xóa khi xong / hủy / rời map.
//!
//! TẠM (chờ map / art thật, xem art/su_ky/GODOT_TASKS.md T12–T15):
//! * Map chưa có trong game (`uyen_thanh`, `luong_chau`…) → map có sẵn gần nhất (`NEW_MAPS`); biến thể `map@x` → map gốc.
//! * Vị trí NPC mới / điểm `pt_…` / hộ tống / node mới: reg chỉ có mô tả chữ → đặt tự động (vòng quanh khu an toàn
//!   hoặc điểm vào map, không chặn, đi tới được, không đè nhau). NPC mới không có va chạm (không nằm trong nav).
//! * Quái mới chưa có MonDef (mã trong danh mục 4.2 / boss) → quái tạm theo công thức chung (`placeholder_mon`).
//! * Vật phẩm thu thập không có nguồn (NPC đưa, vật đặt trên map…) → đưa luôn khi nhận; chế vật phẩm mới
//!   chưa có công thức → xong ngay khi nhận (`QuestDef.auto`).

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
    ("uyen_thanh", "thanh_quang_tong"),
    ("dich_kinh", "doi_bac"),
    ("luong_chau", "ho_lao_quan"),
    ("truong_sa", "giang_lang"),
    ("truong_an", "lac_duong_chay"),
    ("boc_duong", "duong_ti_thuy"),
    ("giang_dong", "ben_song_hoai"),
    ("hua_xuong", "doanh_trai_quan_do"),
    ("ngu_quan", "o_sao"),
    ("bach_lang_son", "thanh_nghiep"),
    ("long_trung", "thanh_tan_da"),
    ("tuong_phan", "thanh_tan_da"),
    ("sai_tang", "xich_bich"),
    ("hop_phi", "ben_song_hoai"),
    ("kinh_khau", "xich_bich"),
    ("dong_quan", "ho_lao_quan"),
    ("nhu_tu", "ben_song_hoai"),
    ("thanh_do", "gia_manh_quan"),
    ("lac_duong_nguy", "lac_duong_chay"),
    ("bach_de_thanh", "rung_ba_thuc"),
    ("di_lang", "rung_ba_thuc"),
    ("kien_nghiep", "xich_bich"),
    ("ngu_phuc_pho", "rung_ba_thuc"),
    ("rung_nam_man", "rung_ba_thuc"),
    ("coc_ban_xa", "rung_ba_thuc"),
    ("dong_man_vuong", "rung_ba_thuc"),
    ("lu_thuy", "rung_ba_thuc"),
    ("ky_son", "dinh_quan_son"),
    ("nhai_dinh", "han_trung"),
    ("thach_dinh", "ben_song_hoai"),
    ("thien_thuy", "han_trung"),
    ("tran_thuong", "han_trung"),
    ("am_binh", "han_trung"),
    ("cao_cau_ly", "doi_bac"),
    ("tuong_binh", "doi_bac"),
    ("ngu_truong_nguyen", "dinh_quan_son"),
    ("thuong_phuong_coc", "dinh_quan_son"),
    ("dong_hung", "ben_song_hoai"),
    ("kiem_cac", "gia_manh_quan"),
    ("mien_truc", "gia_manh_quan"),
    ("tay_lang", "lac_duong_chay"),
    ("xich_sat_giang", "xich_bich"),
];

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
    let old_npcs: HashSet<String> = d.npcs.iter().map(|n| n.id.clone()).collect();
    let (mut n_npc, mut n_item, mut n_node) = (0, 0, 0);
    // NPC: gộp trùng (id, map đã ánh xạ); NPC đã có trong game giữ chỗ cũ
    for (_, _, c) in reg("npcs.tsv") {
        let (id, name, title, map_raw) = (col(&c, 0), col(&c, 1), col(&c, 2), col(&c, 3));
        sk.names.entry(id.to_string()).or_insert_with(|| name.to_string());
        if old_npcs.contains(id) {
            continue;
        }
        let map = alias(d, map_raw);
        let Some(mi) = d.map_idx(&map) else { continue };
        if d.npcs.iter().any(|n| n.id == id && n.map == map) {
            continue;
        }
        let (x, y) = placer.place(d, mi, Spot::Npc);
        d.npcs.push(NpcDef {
            id: id.into(),
            name: name.into(),
            title: if title.is_empty() { "Nhiệm vụ".into() } else { title.into() },
            x,
            y,
            color: "#2E8B57".into(),
            services: vec!["quest".into()],
            line: String::new(),
            map,
            sprite: String::new(),
        });
        n_npc += 1;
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
            for _ in 0..3 {
                let (x, y) = placer.place(d, mi, Spot::Node);
                let nid = d.maps[mi].nodes.len() as u32 + 1;
                d.maps[mi].nodes.push(NodeDef { id: nid, kind: id.into(), x, y });
            }
        }
        n_node += 1;
    }
    for (_, _, c) in reg("points.tsv") {
        let (id, map_raw, desc) = (col(&c, 0), col(&c, 1), col(&c, 2));
        if sk.points.contains_key(id) {
            continue;
        }
        let map = alias(d, map_raw);
        let Some(mi) = d.map_idx(&map) else { continue };
        let (x, y) = placer.place(d, mi, Spot::Point);
        sk.points.insert(id.into(), SkPoint { id: id.into(), map, map_raw: map_raw.into(), x, y, r: POINT_R, desc: desc.into() });
    }
    for (f, l, c) in reg("escorts.tsv") {
        let (id, who, map_raw, note) = (col(&c, 0), col(&c, 1), col(&c, 2), col(&c, 5));
        if sk.escorts.contains_key(id) {
            continue;
        }
        let map = alias(d, map_raw);
        let Some(mi) = d.map_idx(&map) else { continue };
        let from = placer.place(d, mi, Spot::Point);
        let to = placer.place(d, mi, Spot::Far);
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
    d.sk = sk;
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
                            let md = scaled(self.sk_map_mon(mi), plv);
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
                "kill" | "duel" => {
                    // cảnh (tối giản) hoặc quái không có bãi trên map thường: quái riêng quanh người chơi
                    let Some(md) = data.monsters.get(&def.target) else { continue };
                    if def.map != mid || in_safe || !(def.scene || !data.sk.spawned.contains(&def.target)) {
                        continue;
                    }
                    let p = self.players.get(&eid).unwrap();
                    let want = if def.kind == "duel" { 1 } else { (def.count - prog).min(4) as usize };
                    if now < p.sk.next_spawn || alive(&qid, p) >= want {
                        continue;
                    }
                    self.players.get_mut(&eid).unwrap().sk.next_spawn = now + 2000;
                    let md = if def.scene { scaled(md, plv) } else { md };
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
            let md = scaled(self.sk_map_mon(mi), plv);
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
    use std::collections::HashMap;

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
}
