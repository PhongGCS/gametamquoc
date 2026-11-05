//! Admin web — LOCAL TESTING ONLY. Never enabled in production.
//!
//! Off unless env `ADMIN_TOKEN` is set (>= 12 chars). A tiny HTTP/1.1 server on its own listener (`ADMIN_PORT`, default
//! 7780) bound to 127.0.0.1 (0.0.0.0 is accepted only inside a docker container, where compose publishes it on
//! 127.0.0.1 of the host). `/` serves the single-page UI, `/api/*` needs header `X-Admin-Token`.
//! Mutations go through `Ev::Admin` into the world loop (no data races); offline players are loaded from / saved to the DB.

use crate::combat::apply_exp;
use crate::data::{Data, ENH_STONE, ENH_STONE_HIGH, MAX_LV};
use crate::db::Db;
use crate::items;
use crate::player::{PlayerSave, Stack};
use crate::world::{vf, vs, vu, World};
use crate::Ev;
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::path::PathBuf;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::{TcpListener, TcpStream};
use tokio::sync::{mpsc, oneshot};

const PAGE: &str = include_str!("admin.html");
pub const TOKEN_MIN: usize = 12;
/// Token tối thiểu để bật admin qua WebSocket (trang admin.html trên web thật).
pub const TOKEN_MIN_PUBLIC: usize = 32;
/// Sai token: mỗi IP tối đa FAIL_MAX lần / FAIL_WINDOW giây, quá thì khoá FAIL_LOCK giây.
const FAIL_MAX: u32 = 5;
const FAIL_WINDOW: u64 = 600;
const FAIL_LOCK: u64 = 900;

/// Runtime gameplay config. Defaults = normal game behaviour.
#[derive(Serialize, Deserialize, Clone, Debug)]
#[serde(default)]
pub struct AdminCfg {
    pub exp_mul: f32,
    pub gold_mul: f32,
    pub drop_mul: f32,
    pub gather_mul: f32,
    pub respawn_mul: f32,
    /// Forge (cường hóa) always succeeds.
    pub force_success: bool,
    pub pk_on_delay_ms: u64,
    pub pk_combat_lock_ms: u64,
}

impl Default for AdminCfg {
    fn default() -> Self {
        AdminCfg {
            exp_mul: 1.0,
            gold_mul: 1.0,
            drop_mul: 1.0,
            gather_mul: 1.0,
            respawn_mul: 1.0,
            force_success: false,
            pk_on_delay_ms: crate::pk::PK_ON_DELAY_MS,
            pk_combat_lock_ms: crate::pk::PK_COMBAT_LOCK_MS,
        }
    }
}

pub struct Settings {
    pub token: String,
    pub port: u16,
    pub bind: String,
    pub cfg_path: PathBuf,
}

impl Settings {
    /// `None` (admin off) unless ADMIN_TOKEN is set and long enough.
    pub fn from_env(data_dir: &str) -> Option<Settings> {
        Self::from_vars(std::env::var("ADMIN_TOKEN").ok(), std::env::var("ADMIN_PORT").ok(), std::env::var("ADMIN_BIND").ok(), data_dir)
    }

    fn from_vars(token: Option<String>, port: Option<String>, bind: Option<String>, data_dir: &str) -> Option<Settings> {
        let token = token.unwrap_or_default().trim().to_string();
        if token.is_empty() {
            return None;
        }
        if token.chars().count() < TOKEN_MIN {
            eprintln!("[admin] ADMIN_TOKEN quá ngắn (< {TOKEN_MIN} ký tự) — trang admin TẮT");
            return None;
        }
        let port = port.and_then(|p| p.parse().ok()).unwrap_or(7780);
        // 0.0.0.0 only inside docker (compose publishes it as 127.0.0.1:7780 on the host); everywhere else loopback
        let in_docker = std::path::Path::new("/.dockerenv").exists();
        let bind = match bind.as_deref() {
            Some("0.0.0.0") if in_docker => "0.0.0.0".to_string(),
            Some("0.0.0.0") => {
                eprintln!("[admin] ADMIN_BIND=0.0.0.0 chỉ cho phép trong docker — dùng 127.0.0.1");
                "127.0.0.1".into()
            }
            _ => "127.0.0.1".into(),
        };
        Some(Settings { token, port, bind, cfg_path: PathBuf::from(data_dir).join("admin_config.json") })
    }
}

pub fn load_cfg(path: &std::path::Path) -> AdminCfg {
    match std::fs::read_to_string(path) {
        Ok(s) => match serde_json::from_str(&s) {
            Ok(c) => {
                println!("[admin] nạp cấu hình {}", path.display());
                c
            }
            Err(e) => {
                eprintln!("[admin] {} hỏng ({e}) — dùng mặc định", path.display());
                AdminCfg::default()
            }
        },
        Err(_) => AdminCfg::default(),
    }
}

/// One API call forwarded into the world loop.
pub struct Req {
    pub action: String,
    pub body: Value,
    pub reply: oneshot::Sender<Result<Value, String>>,
}

// ====================================================================== HTTP

fn ct_eq(a: &[u8], b: &[u8]) -> bool {
    if a.len() != b.len() {
        return false;
    }
    a.iter().zip(b).fold(0u8, |acc, (x, y)| acc | (x ^ y)) == 0
}

pub async fn serve(listener: TcpListener, s: Settings, ev: mpsc::UnboundedSender<Ev>, data: &'static Data, db: Db) {
    let s = std::sync::Arc::new(s);
    let fails: Fails = std::sync::Arc::new(std::sync::Mutex::new(std::collections::HashMap::new()));
    loop {
        let Ok((stream, _)) = listener.accept().await else { continue };
        let (s, ev, db, fails) = (s.clone(), ev.clone(), db.clone(), fails.clone());
        tokio::spawn(async move {
            let _ = tokio::time::timeout(std::time::Duration::from_secs(15), conn(stream, &s, ev, data, db, fails)).await;
        });
    }
}

/// Chạy 1 lệnh admin (đã qua kiểm token) → JSON {ok, ...} hoặc {ok:false, err}. Dùng chung cho HTTP local và WebSocket.
pub async fn dispatch(action: &str, v: Value, ev: &mpsc::UnboundedSender<Ev>, data: &'static Data, db: &Db) -> Value {
    let res: Result<Value, String> = match action {
        "meta" => Ok(meta(data)),
        "search" => {
            let (tx, rx) = oneshot::channel();
            db.search_players(vs(&v, "q").trim().to_string(), Box::new(move |r| {
                let _ = tx.send(r);
            }));
            match tokio::time::timeout(std::time::Duration::from_secs(5), rx).await {
                Ok(Ok(r)) => r.map(|list| json!({"list": list})),
                _ => Err("DB không phản hồi".into()),
            }
        }
        _ => {
            let (tx, rx) = oneshot::channel();
            if ev.send(Ev::Admin(Box::new(Req { action: action.to_string(), body: v, reply: tx }))).is_err() {
                Err("world stopped".into())
            } else {
                match tokio::time::timeout(std::time::Duration::from_secs(8), rx).await {
                    Ok(Ok(r)) => r,
                    _ => Err("World không phản hồi".into()),
                }
            }
        }
    };
    match res {
        Ok(mut o) => {
            if !o.is_object() {
                o = json!({"data": o});
            }
            o["ok"] = json!(true);
            o
        }
        Err(e) => json!({"ok": false, "err": e}),
    }
}

// ====================================================================== WebSocket (production, không cần sửa nginx)
// Trang admin.html nằm cạnh game (…/anh-hung-tam-quoc/admin.html) gửi {"t":"admin","id","token","action","body"}
// qua đúng WebSocket của game; chỉ bật khi ADMIN_TOKEN ≥ TOKEN_MIN_PUBLIC ký tự. Sai token 5 lần/10 phút → khoá IP 15 phút.

pub struct WsAdmin {
    token: String,
    fails: Fails,
    ev: mpsc::UnboundedSender<Ev>,
    data: &'static Data,
    db: Db,
}

static WS_ADMIN: std::sync::OnceLock<WsAdmin> = std::sync::OnceLock::new();

pub fn enable_ws(token: &str, ev: mpsc::UnboundedSender<Ev>, data: &'static Data, db: Db) -> bool {
    if token.chars().count() < TOKEN_MIN_PUBLIC {
        eprintln!("[admin] ADMIN_TOKEN < {TOKEN_MIN_PUBLIC} ký tự → admin qua WebSocket (admin.html trên web) TẮT, chỉ còn trang local");
        return false;
    }
    let fails: Fails = std::sync::Arc::new(std::sync::Mutex::new(std::collections::HashMap::new()));
    WS_ADMIN.set(WsAdmin { token: token.to_string(), fails, ev, data, db }).is_ok()
}

/// Gọi từ net.rs cho mỗi tin {"t":"admin"}; trả JSON gửi lại client (luôn có t = "admin_res").
pub async fn ws_request(v: Value, ip: String) -> Value {
    let id = v.get("id").cloned().unwrap_or(Value::Null);
    let mut out = match WS_ADMIN.get() {
        None => json!({"ok": false, "err": "admin tắt trên server này"}),
        Some(a) => {
            let now = now_s();
            let locked = a.fails.lock().unwrap().get(&ip).map(|e| e.2 > now).unwrap_or(false);
            if vs(&v, "token").trim().is_empty() {
                // chưa nhập key: không tính là sai (trang mở lên tự gọi meta/players)
                json!({"ok": false, "err": "chưa nhập key — dán ADMIN_TOKEN rồi bấm \"Lưu token\""})
            } else if locked {
                json!({"ok": false, "err": "sai key quá nhiều lần, khoá 15 phút"})
            } else if !ct_eq(vs(&v, "token").as_bytes(), a.token.as_bytes()) {
                note_fail(&a.fails, &ip, now);
                eprintln!("[admin] sai token (ws) từ {ip}");
                json!({"ok": false, "err": "sai ADMIN_TOKEN"})
            } else {
                let action = vs(&v, "action").to_string();
                let body = v.get("body").cloned().filter(|b| b.is_object()).unwrap_or_else(|| json!({}));
                eprintln!("[admin] (ws {ip}) {action}");
                dispatch(&action, body, &a.ev, a.data, &a.db).await
            }
        }
    };
    out["t"] = json!("admin_res");
    out["id"] = id;
    out
}

fn note_fail(fails: &Fails, ip: &str, now: u64) {
    let mut f = fails.lock().unwrap();
    let e = f.entry(ip.to_string()).or_insert((0, now, 0));
    if now - e.1 > FAIL_WINDOW {
        *e = (0, now, 0);
    }
    e.0 += 1;
    if e.0 >= FAIL_MAX {
        e.2 = now + FAIL_LOCK;
        eprintln!("[admin] KHOÁ {ip} {FAIL_LOCK}s sau {FAIL_MAX} lần sai token");
    }
}

/// IP → (số lần sai trong cửa sổ, đầu cửa sổ, khoá tới) — giây unix.
type Fails = std::sync::Arc<std::sync::Mutex<std::collections::HashMap<String, (u32, u64, u64)>>>;

fn now_s() -> u64 {
    std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_secs()).unwrap_or(0)
}

async fn conn(mut st: TcpStream, s: &Settings, ev: mpsc::UnboundedSender<Ev>, data: &'static Data, db: Db, fails: Fails) -> std::io::Result<()> {
    let mut buf: Vec<u8> = Vec::with_capacity(4096);
    let mut tmp = [0u8; 4096];
    let head_end = loop {
        if let Some(i) = buf.windows(4).position(|w| w == b"\r\n\r\n") {
            break i + 4;
        }
        if buf.len() > 16 * 1024 {
            return respond(&mut st, 431, "application/json", b"{\"ok\":false,\"err\":\"header too large\"}").await;
        }
        let n = st.read(&mut tmp).await?;
        if n == 0 {
            return Ok(());
        }
        buf.extend_from_slice(&tmp[..n]);
    };
    let head = String::from_utf8_lossy(&buf[..head_end]).to_string();
    let mut lines = head.split("\r\n");
    let mut rl = lines.next().unwrap_or("").split(' ');
    let (method, path) = (rl.next().unwrap_or("").to_string(), rl.next().unwrap_or("").to_string());
    let path = path.split('?').next().unwrap_or("").to_string();
    let (mut clen, mut token, mut host, mut ip) = (0usize, String::new(), String::new(), String::new());
    for l in lines {
        let Some((k, v)) = l.split_once(':') else { continue };
        let v = v.trim();
        match k.trim().to_ascii_lowercase().as_str() {
            "content-length" => clen = v.parse().unwrap_or(0),
            "x-admin-token" => token = v.to_string(),
            "host" => host = v.to_ascii_lowercase(),
            // nginx đặt X-Real-IP (Cloudflare: CF-Connecting-IP); listener chỉ nghe 127.0.0.1 nên header đến từ nginx
            "x-real-ip" if ip.is_empty() => ip = v.to_string(),
            "cf-connecting-ip" => ip = v.to_string(),
            _ => {}
        }
    }
    // DNS-rebinding guard: only loopback host names
    let hn = host.rsplit_once(':').map(|(h, _)| h).unwrap_or(&host);
    if !matches!(hn, "127.0.0.1" | "localhost" | "[::1]") {
        return respond(&mut st, 403, "application/json", b"{\"ok\":false,\"err\":\"forbidden host\"}").await;
    }
    if clen > 256 * 1024 {
        return respond(&mut st, 413, "application/json", b"{\"ok\":false,\"err\":\"body too large\"}").await;
    }
    let mut body = buf[head_end..].to_vec();
    while body.len() < clen {
        let n = st.read(&mut tmp).await?;
        if n == 0 {
            break;
        }
        body.extend_from_slice(&tmp[..n]);
    }
    body.truncate(clen);

    if method == "GET" && (path == "/" || path == "/index.html") {
        return respond(&mut st, 200, "text/html; charset=utf-8", PAGE.as_bytes()).await;
    }
    if !path.starts_with("/api/") {
        return respond(&mut st, 404, "application/json", b"{\"ok\":false,\"err\":\"not found\"}").await;
    }
    let ip = if ip.is_empty() { "local".to_string() } else { ip };
    let now = now_s();
    let locked = fails.lock().unwrap().get(&ip).map(|e| e.2 > now).unwrap_or(false);
    {
        if locked {
            return respond(&mut st, 429, "application/json", b"{\"ok\":false,\"err\":\"too many wrong tokens, locked 15 min\"}").await;
        }
    }
    if !ct_eq(token.as_bytes(), s.token.as_bytes()) {
        note_fail(&fails, &ip, now);
        eprintln!("[admin] sai token từ {ip} ({method} {path})");
        return respond(&mut st, 401, "application/json", b"{\"ok\":false,\"err\":\"invalid or missing X-Admin-Token\"}").await;
    }
    if method != "POST" && path != "/api/meta" {
        return respond(&mut st, 405, "application/json", b"{\"ok\":false,\"err\":\"POST only\"}").await;
    }
    let action = path.trim_start_matches("/api/").to_string();
    let v: Value = if body.is_empty() { json!({}) } else { serde_json::from_slice(&body).unwrap_or(Value::Null) };
    if !v.is_object() {
        return respond(&mut st, 400, "application/json", b"{\"ok\":false,\"err\":\"JSON body required\"}").await;
    }
    let out = dispatch(&action, v, &ev, data, &db).await;
    respond(&mut st, 200, "application/json; charset=utf-8", out.to_string().as_bytes()).await
}

async fn respond(st: &mut TcpStream, code: u16, ctype: &str, body: &[u8]) -> std::io::Result<()> {
    let reason = match code {
        200 => "OK",
        400 => "Bad Request",
        401 => "Unauthorized",
        403 => "Forbidden",
        404 => "Not Found",
        405 => "Method Not Allowed",
        429 => "Too Many Requests",
        413 => "Payload Too Large",
        _ => "Error",
    };
    let head = format!(
        "HTTP/1.1 {code} {reason}\r\nContent-Type: {ctype}\r\nContent-Length: {}\r\nConnection: close\r\nCache-Control: no-store\r\n\
         X-Frame-Options: DENY\r\nX-Content-Type-Options: nosniff\r\nReferrer-Policy: no-referrer\r\n\r\n",
        body.len()
    );
    st.write_all(head.as_bytes()).await?;
    st.write_all(body).await?;
    st.shutdown().await
}

/// Static lists for the UI (items, maps + points, monsters, classes).
fn meta(d: &Data) -> Value {
    let mut items: Vec<&crate::data::ItemDef> = d.items.values().collect();
    items.sort_by(|a, b| a.kind.cmp(&b.kind).then(a.lv.cmp(&b.lv)).then(a.id.cmp(&b.id)));
    let items: Vec<Value> = items.iter().map(|i| json!({"id": i.id, "name": i.name, "kind": i.kind, "lv": i.lv, "cls": i.cls})).collect();
    let maps: Vec<Value> = d
        .maps
        .iter()
        .map(|m| {
            let mut pts = vec![json!({"label": "Điểm xuất hiện", "x": m.spawn.0, "y": m.spawn.1})];
            for n in d.npcs.iter().filter(|n| n.map == m.id) {
                pts.push(json!({"label": format!("NPC {} ({})", n.name, n.title), "x": n.x, "y": n.y + 50.0}));
            }
            for p in &m.portals {
                // just inside the map, away from the gate (portal cooldown would bounce otherwise)
                let (cx, cy) = (p.rect[0] + p.rect[2] / 2.0, p.rect[1] + p.rect[3] / 2.0);
                let (dx, dy) = (m.w / 2.0 - cx, m.h / 2.0 - cy);
                let l = (dx * dx + dy * dy).sqrt().max(1.0);
                pts.push(json!({"label": format!("Cổng → {} {}", p.to, p.label), "x": (cx + dx / l * 140.0).round(), "y": (cy + dy / l * 140.0).round()}));
            }
            for sp in &m.spawns {
                let name = d.monsters.get(&sp.mon).map(|x| x.name.as_str()).unwrap_or("?");
                pts.push(json!({"label": format!("Trại {} ×{}", name, sp.count), "x": sp.x, "y": sp.y}));
            }
            json!({"id": m.id, "name": m.name, "w": m.w, "h": m.h, "lv": [m.lv_range.0, m.lv_range.1], "points": pts})
        })
        .collect();
    let mut mons: Vec<&crate::data::MonDef> = d.monsters.values().collect();
    mons.sort_by_key(|m| (m.lv, m.boss));
    let mons: Vec<Value> = mons.iter().map(|m| json!({"id": m.id, "name": m.name, "lv": m.lv, "boss": m.boss})).collect();
    let classes: Vec<Value> = d.classes.iter().map(|(id, name, _)| json!({"id": id, "name": name})).collect();
    json!({"items": items, "maps": maps, "monsters": mons, "classes": classes, "max_lv": MAX_LV, "gear_levels": crate::gear::GEAR_LEVELS})
}

// ====================================================================== save-level edits (online + offline)

/// Actions that target one player (field `name`).
const PLAYER_ACTIONS: &[&str] =
    &["give", "give_mats", "give_potions", "give_gear", "gold", "level", "exp", "sp", "skills_max", "teleport", "heal", "flags", "spawn"];
/// Of those, actions that need the player online.
const ONLINE_ONLY: &[&str] = &["heal", "flags", "spawn"];

/// Add to bag, overflow into storage. Returns (in bag, in storage, lost).
fn give_item(d: &Data, s: &mut PlayerSave, item: &str, qty: u32) -> (u32, u32, u32) {
    let left = items::add(&mut s.bag, d, item, qty, 0);
    let left2 = if left > 0 { items::add(&mut s.storage, d, item, left, 0) } else { 0 };
    (qty - left, left - left2, left2)
}

fn give_msg(d: &Data, item: &str, r: (u32, u32, u32)) -> String {
    let name = d.items.get(item).map(|i| i.name.as_str()).unwrap_or(item);
    let mut m = format!("{name} ×{}", r.0 + r.1);
    if r.1 > 0 {
        m += &format!(" ({} vào kho)", r.1);
    }
    if r.2 > 0 {
        m += &format!(" — {} bị bỏ vì túi + kho đầy", r.2);
    }
    m
}

/// Every material used by the recipes + forge stones (×n).
fn material_set(d: &Data, n: u32) -> Vec<(String, u32)> {
    let mut m: std::collections::BTreeMap<String, u32> = Default::default();
    for r in &d.recipes {
        for (it, q) in &r.need {
            *m.entry(it.clone()).or_insert(0) += q;
        }
    }
    *m.entry(ENH_STONE.into()).or_insert(0) += 10;
    *m.entry(ENH_STONE_HIGH.into()).or_insert(0) += 10;
    m.into_iter().map(|(k, v)| (k, v.saturating_mul(n))).collect()
}

/// Edit a save (works for online and offline players). Returns a result message.
fn edit_save(d: &Data, s: &mut PlayerSave, action: &str, v: &Value) -> Result<String, String> {
    match action {
        "give" => {
            let item = vs(v, "item");
            if !d.items.contains_key(item) {
                return Err(format!("Không có vật phẩm '{item}'"));
            }
            let qty = vu(v, "qty").unwrap_or(1).clamp(1, 9999) as u32;
            let r = give_item(d, s, item, qty);
            Ok(format!("Đã tặng {}", give_msg(d, item, r)))
        }
        "give_mats" => {
            let n = vu(v, "n").unwrap_or(1).clamp(1, 20) as u32;
            let mut parts = vec![];
            for (it, q) in material_set(d, n) {
                if d.items.contains_key(&it) {
                    let r = give_item(d, s, &it, q);
                    parts.push(give_msg(d, &it, r));
                }
            }
            Ok(format!("Bộ nguyên liệu ×{n}: {}", parts.join(", ")))
        }
        "give_potions" => {
            let a = give_item(d, s, "binh_hp2", 50);
            let b = give_item(d, s, "binh_mp", 50);
            Ok(format!("Đã tặng {}, {}", give_msg(d, "binh_hp2", a), give_msg(d, "binh_mp", b)))
        }
        "give_gear" => {
            let lv = vu(v, "lv").unwrap_or(10).clamp(10, 100) as u32;
            let b = v["b"].as_bool().unwrap_or(false);
            let set = crate::gear::full_set(&s.cls, lv, b);
            let mut n = 0;
            for (slot, id) in &set {
                if d.items.contains_key(id) {
                    s.equip.insert((*slot).into(), Stack::new(id, 1));
                    n += 1;
                }
            }
            // the other weapon type goes into the bag
            let other = crate::gear::full_set(&s.cls, lv, !b).into_iter().find(|(sl, _)| *sl == "weapon").map(|x| x.1);
            let mut extra = String::new();
            if let Some(w) = other.filter(|w| d.items.contains_key(w)) {
                let r = give_item(d, s, &w, 1);
                extra = format!(", thêm {} vào túi", give_msg(d, &w, r));
            }
            let real = set.first().map(|(_, id)| id.rsplit('_').next().unwrap_or("").to_string()).unwrap_or_default();
            Ok(format!("Đã mặc bộ đồ cấp {real} ({n} món, vũ khí {}){extra}", if b { "B" } else { "A" }))
        }
        "gold" => {
            let add = v["amount"].as_i64().or_else(|| vs(v, "amount").parse().ok()).unwrap_or(100_000);
            s.gold = if add < 0 { s.gold.saturating_sub(add.unsigned_abs()) } else { s.gold.saturating_add(add as u64) };
            Ok(format!("Vàng {add:+} → {}", s.gold))
        }
        "level" => {
            let lv = vu(v, "lv").unwrap_or(1).clamp(1, MAX_LV as u64) as u32;
            if lv > s.lv {
                s.sp += lv - s.lv;
            }
            s.lv = lv;
            s.exp = 0;
            Ok(format!("Cấp → {lv} (tối đa của game: {MAX_LV}), điểm kỹ năng {}", s.sp))
        }
        "exp" => {
            let n = vu(v, "amount").unwrap_or(0);
            let before = s.lv;
            apply_exp(d, s, n);
            Ok(format!("+{n} EXP: cấp {before} → {} (exp {})", s.lv, s.exp))
        }
        "sp" => {
            s.sp = vu(v, "sp").unwrap_or(0).min(999) as u32;
            Ok(format!("Điểm kỹ năng = {}", s.sp))
        }
        "skills_max" => {
            let mut n = 0;
            for id in &d.skill_order {
                if d.skills[id].cls == s.cls {
                    s.skills.insert(id.clone(), 10);
                    n += 1;
                }
            }
            Ok(format!("Đã học/max {n} kỹ năng (cấp 10; kỹ năng khoá theo cấp vẫn cần đủ cấp để dùng)"))
        }
        "teleport" => {
            let (mi, x, y) = tp_target(d, v)?;
            s.map = d.maps[mi].id.clone();
            s.map_ver = crate::mapgen::MAP_VER;
            s.x = x;
            s.y = y;
            Ok(format!("Dịch chuyển → {} ({x:.0},{y:.0})", d.maps[mi].id))
        }
        _ => Err(format!("Hành động '{action}' không hợp lệ")),
    }
}

fn tp_target(d: &Data, v: &Value) -> Result<(usize, f32, f32), String> {
    let mi = d.map_idx(vs(v, "map")).ok_or("Map không tồn tại")?;
    let m = &d.maps[mi];
    let (x, y) = (vf(v, "x").ok_or("Thiếu x")?, vf(v, "y").ok_or("Thiếu y")?);
    // nearest free spot (NPC / camp points can sit on an obstacle)
    for r in [0.0f32, 30.0, 60.0, 90.0, 130.0, 180.0, 240.0] {
        for k in 0..16 {
            let a = k as f32 * std::f32::consts::PI / 8.0;
            let (px, py) = (x + a.cos() * r, y + a.sin() * r);
            if !m.blocked(px, py, crate::world::PLAYER_R) {
                return Ok((mi, px, py));
            }
            if r == 0.0 {
                break;
            }
        }
    }
    Err(format!("Điểm ({x:.0},{y:.0}) bị chặn (tường/nước/ngoài map)"))
}

// ====================================================================== world side

impl World {
    pub fn admin_request(&mut self, req: Box<Req>) {
        let action = req.action.clone();
        let name = vs(&req.body, "name").trim().to_string();
        if PLAYER_ACTIONS.contains(&action.as_str()) {
            if let Some(eid) = self.player_by_name(&name) {
                let r = self.admin_online(eid, &action, &req.body);
                return self.admin_reply(req, r);
            }
            if ONLINE_ONLY.contains(&action.as_str()) {
                return self.admin_reply(req, Err(format!("'{name}' không online")));
            }
            let key = name.to_lowercase();
            if key.is_empty() {
                return self.admin_reply(req, Err("Thiếu tên người chơi".into()));
            }
            if self.login_keys.contains(&key) {
                return self.admin_reply(req, Err("Người chơi đang đăng nhập, thử lại".into()));
            }
            let tx = self.ev_tx.clone();
            self.db.load_player(
                key,
                Box::new(move |res| {
                    let _ = tx.send(Ev::AdminOffline(req, res));
                }),
            );
            return;
        }
        let r = self.admin_global(&action, &req.body);
        self.admin_reply(req, r);
    }

    pub fn admin_offline(&mut self, req: Box<Req>, res: Result<Option<PlayerSave>, String>) {
        let name = vs(&req.body, "name").trim().to_string();
        if self.player_by_name(&name).is_some() || self.login_keys.contains(&name.to_lowercase()) {
            return self.admin_request(req); // came online meanwhile
        }
        let r = match res {
            Err(e) => Err(format!("Lỗi DB: {e}")),
            Ok(None) => Err(format!("Không tìm thấy nhân vật '{name}'")),
            Ok(Some(mut s)) => {
                s.normalize(self.data);
                match edit_save(self.data, &mut s, &req.action, &req.body) {
                    Ok(m) => {
                        self.db.save_player(&s);
                        Ok(json!({"msg": format!("[offline] {}: {m}", s.name)}))
                    }
                    Err(e) => Err(e),
                }
            }
        };
        self.admin_reply(req, r);
    }

    fn admin_reply(&self, req: Box<Req>, r: Result<Value, String>) {
        let who = vs(&req.body, "name");
        match &r {
            Ok(_) if req.action == "state" => {} // UI polls this every 3 s
            Ok(v) => println!("[admin] {} {} — {}", req.action, who, v["msg"].as_str().unwrap_or("ok")),
            Err(e) => println!("[admin] {} {} — LỖI: {e}", req.action, who),
        }
        let _ = req.reply.send(r);
    }

    fn admin_online(&mut self, eid: u32, action: &str, v: &Value) -> Result<Value, String> {
        let data = self.data;
        let msg = match action {
            "heal" => {
                let p = self.players.get_mut(&eid).unwrap();
                p.dead = false;
                p.s.hp = p.st.hp;
                p.s.mp = p.st.mp;
                p.cds.clear();
                p.dirty = true;
                "Hồi đầy máu + nội lực, xoá hồi chiêu".to_string()
            }
            "flags" => {
                let p = self.players.get_mut(&eid).unwrap();
                if let Some(g) = v["god"].as_bool() {
                    p.god = g;
                }
                if let Some(o) = v["onehit"].as_bool() {
                    p.dmg_mul = if o { 100.0 } else { 1.0 };
                }
                if let Some(sp) = vf(v, "speed") {
                    p.spd_mul = sp.clamp(0.2, 5.0);
                }
                format!("Bất tử={} ×sát thương={} ×tốc độ={}", p.god, p.dmg_mul, p.spd_mul)
            }
            "spawn" => {
                let mid = vs(v, "mon");
                let def = data.monsters.get(mid).ok_or(format!("Không có quái '{mid}'"))?;
                let n = vu(v, "n").unwrap_or(1).clamp(1, 20);
                let (ch, x, y) = {
                    let p = &self.players[&eid];
                    (p.ch, p.s.x, p.s.y)
                };
                let mut k = 0;
                for _ in 0..n {
                    if self.spawn_temp_monster(ch, def, x, y).is_some() {
                        k += 1;
                    }
                }
                format!("Gọi {k} × {} (cấp {}) cạnh người chơi — không hồi sinh", def.name, def.lv)
            }
            "teleport" => {
                let (mi, x, y) = tp_target(data, v)?;
                self.transfer(eid, mi, x, y);
                format!("Dịch chuyển → {} ({x:.0},{y:.0})", data.maps[mi].id)
            }
            _ => {
                let p = self.players.get_mut(&eid).unwrap();
                let lv0 = p.s.lv;
                let m = edit_save(data, &mut p.s, action, v)?;
                p.recalc(data);
                if p.s.lv != lv0 {
                    p.s.hp = p.st.hp;
                    p.s.mp = p.st.mp;
                }
                p.dirty = true;
                m
            }
        };
        let p = &self.players[&eid];
        p.toast(&format!("[Admin] {msg}"), "info");
        self.db.save_player(&p.s);
        Ok(json!({"msg": format!("{}: {msg}", p.s.name)}))
    }

    fn admin_inst(&self, v: &Value) -> Result<Vec<usize>, String> {
        let mi = self.data.map_idx(vs(v, "map")).ok_or("Map không tồn tại")?;
        let ch = vu(v, "ch").unwrap_or(0) as usize; // 1-based; 0 = all channels
        Ok((0..self.chans.len()).filter(|&i| self.chans[i].map == mi && (ch == 0 || self.chans[i].num + 1 == ch)).collect())
    }

    fn admin_global(&mut self, action: &str, v: &Value) -> Result<Value, String> {
        let now = self.now;
        let data = self.data;
        match action {
            "state" => {
                let mut ps: Vec<Value> = self
                    .players
                    .values()
                    .map(|p| {
                        json!({"name": p.s.name, "cls": p.s.cls, "gender": p.s.gender, "lv": p.s.lv, "map": p.s.map,
                               "ch": self.chans[p.ch].num + 1, "gold": p.s.gold, "x": p.s.x.round(), "y": p.s.y.round(),
                               "hp": p.s.hp.round(), "mhp": p.st.hp.round(), "power": p.power(), "dead": p.dead,
                               "god": p.god, "onehit": p.dmg_mul > 1.0, "speed": p.spd_mul, "sp": p.s.sp})
                    })
                    .collect();
                ps.sort_by(|a, b| a["name"].as_str().cmp(&b["name"].as_str()));
                let counts = self.chan_counts();
                let insts: Vec<Value> = self
                    .chans
                    .iter()
                    .enumerate()
                    .map(|(i, c)| {
                        let alive = c.monsters.iter().filter(|m| !m.dead).count();
                        let bosses: Vec<Value> = c
                            .monsters
                            .iter()
                            .filter(|m| m.def.boss)
                            .map(|m| json!({"name": m.def.name, "dead": m.dead, "respawn_s": if m.dead && m.respawn_at != u64::MAX { (m.respawn_at.saturating_sub(now) / 1000) as i64 } else { -1 }}))
                            .collect();
                        json!({"map": data.maps[c.map].id, "map_name": data.maps[c.map].name, "ch": c.num + 1, "players": counts[i],
                               "monsters": alive, "monsters_total": c.monsters.len(), "bosses": bosses})
                    })
                    .collect();
                Ok(json!({"players": ps, "instances": insts, "cfg": self.cfg, "cfg_path": self.admin_cfg_path.as_ref().map(|p| p.display().to_string())}))
            }
            "config" => {
                if let Some(c) = v.get("cfg").filter(|c| c.is_object()) {
                    let mut cur = serde_json::to_value(&self.cfg).unwrap_or(json!({}));
                    for (k, val) in c.as_object().unwrap() {
                        if cur.get(k).is_some() {
                            cur[k] = val.clone();
                        }
                    }
                    let mut nc: AdminCfg = serde_json::from_value(cur).map_err(|e| format!("Cấu hình sai: {e}"))?;
                    for m in [&mut nc.exp_mul, &mut nc.gold_mul, &mut nc.drop_mul, &mut nc.gather_mul, &mut nc.respawn_mul] {
                        *m = if m.is_finite() { m.clamp(0.0, 1000.0) } else { 1.0 };
                    }
                    nc.gather_mul = nc.gather_mul.max(0.05);
                    nc.pk_on_delay_ms = nc.pk_on_delay_ms.min(600_000);
                    nc.pk_combat_lock_ms = nc.pk_combat_lock_ms.min(600_000);
                    self.cfg = nc;
                }
                if v["reset"].as_bool() == Some(true) {
                    self.cfg = AdminCfg::default();
                }
                let mut saved = String::new();
                if v["save"].as_bool() == Some(true) {
                    let path = self.admin_cfg_path.clone().ok_or("Không có đường dẫn lưu")?;
                    let s = serde_json::to_string_pretty(&self.cfg).unwrap_or_default();
                    std::fs::write(&path, s).map_err(|e| format!("Không ghi được {}: {e}", path.display()))?;
                    saved = format!(" — đã lưu {}", path.display());
                }
                Ok(json!({"cfg": self.cfg, "msg": format!("Cấu hình: {}{saved}", serde_json::to_string(&self.cfg).unwrap_or_default())}))
            }
            "kill_all" => {
                let insts = self.admin_inst(v)?;
                let mut n = 0;
                for c in insts {
                    for i in 0..self.chans[c].monsters.len() {
                        if !self.chans[c].monsters[i].dead {
                            self.kill_monster(c, i);
                            n += 1;
                        }
                    }
                }
                Ok(json!({"msg": format!("Đã giết {n} quái ở {}", vs(v, "map"))}))
            }
            "boss_reset" => {
                let insts = self.admin_inst(v)?;
                let mut n = 0;
                for c in insts {
                    for m in self.chans[c].monsters.iter_mut() {
                        if m.def.boss && m.dead && !m.temp {
                            m.respawn_at = now;
                            n += 1;
                        }
                    }
                }
                Ok(json!({"msg": format!("Hồi sinh ngay {n} boss ở {}", vs(v, "map"))}))
            }
            "broadcast" => {
                let text: String = vs(v, "text").trim().chars().take(200).collect();
                if text.is_empty() {
                    return Err("Nội dung trống".into());
                }
                let msg = json!({"t": "chat", "ch": "world", "from": "Hệ thống", "text": text}).to_string();
                for p in self.players.values() {
                    p.send_str(msg.clone());
                    p.toast(&text, "info");
                }
                Ok(json!({"msg": format!("Đã gửi tới {} người: {text}", self.players.len())}))
            }
            _ => Err(format!("Hành động '{action}' không hợp lệ")),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn admin_off_without_token() {
        assert!(Settings::from_vars(None, None, None, "data").is_none());
        assert!(Settings::from_vars(Some("".into()), None, None, "data").is_none());
        assert!(Settings::from_vars(Some("short".into()), None, None, "data").is_none());
        let s = Settings::from_vars(Some("a-long-enough-token".into()), None, None, "data").unwrap();
        assert_eq!((s.port, s.bind.as_str()), (7780, "127.0.0.1"));
    }

    #[test]
    fn default_cfg_is_normal_game() {
        let c = AdminCfg::default();
        assert_eq!((c.exp_mul, c.gold_mul, c.drop_mul, c.gather_mul, c.respawn_mul, c.force_success), (1.0, 1.0, 1.0, 1.0, 1.0, false));
        assert_eq!((c.pk_on_delay_ms, c.pk_combat_lock_ms), (crate::pk::PK_ON_DELAY_MS, crate::pk::PK_COMBAT_LOCK_MS));
    }

    #[test]
    fn edits_on_save() {
        let d = Data::new();
        let mut s = PlayerSave { name: "t".into(), cls: "chien".into(), lv: 1, ..Default::default() };
        s.normalize(&d);
        edit_save(&d, &mut s, "give", &json!({"item": "binh_hp", "qty": 7})).unwrap();
        assert_eq!(items::count(&s.bag, "binh_hp"), 7);
        edit_save(&d, &mut s, "level", &json!({"lv": 25})).unwrap();
        assert_eq!((s.lv, s.sp), (25, 24));
        edit_save(&d, &mut s, "give_gear", &json!({"lv": 50})).unwrap();
        assert!(s.equip.get("weapon").unwrap().item.ends_with("_50"));
        edit_save(&d, &mut s, "give_mats", &json!({"n": 1})).unwrap();
        assert!(items::count(&s.bag, ENH_STONE) + items::count(&s.storage, ENH_STONE) >= 10);
        assert!(edit_save(&d, &mut s, "give", &json!({"item": "nope"})).is_err());
    }
}
