//! World state, connection/login handling, main tick, snapshots and `me` updates.

use crate::combat::Monster;
use crate::grid::{fnv, Grid};
use crate::player::BYTES_OUT;
use crate::data::{Data, EQUIP_SLOTS};
use crate::items;
use crate::player::{Player, PlayerSave, Stack};
use crate::save;
use crate::social::{Guild, GuildsFile, MarketState};
use crate::{Ev, Tx};
use rand::{rngs::StdRng, SeedableRng};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::collections::HashMap;
use std::path::Path;
use std::sync::atomic::Ordering;
use std::time::Instant;

pub const TICK_MS: u64 = 50;
pub const AOI: f32 = 1100.0;
pub const FX_RANGE: f32 = 1300.0;
pub const NPC_RANGE: f32 = 160.0;
pub const PLAYER_R: f32 = 14.0;
pub const MON_BASE: u32 = 1_000_000;
/// Monster eid stride per channel.
pub const MON_STRIDE: u32 = 100_000;
/// Max entities per snapshot (nearest first; self always included).
pub const SNAP_MAX: usize = 80;
/// Monsters farther than this from every player in their channel sleep (no AI).
pub const WAKE_R: f32 = 1500.0;
/// Rate limit for `me` updates (ticks): 4 → 5Hz.
pub const ME_EVERY: u64 = 4;
pub const CHAT_CD_MS: u64 = 1500;

/// One instance of the map (kênh). Monsters / nodes / fx are per channel; accounts, guilds, market, chat are global.
pub struct Channel {
    pub monsters: Vec<Monster>,
    pub nodes: Vec<NodeState>,
    pub pgrid: Grid,
    pub mgrid: Grid,
    /// Cells within WAKE_R of some player (monster AI runs only there).
    pub active: Vec<bool>,
    /// Player eids in this channel (rebuilt each tick).
    pub players: Vec<u32>,
    /// Pending fx: (x, y, serialized json).
    pub fx: Vec<(f32, f32, String)>,
}

#[derive(Default)]
pub struct Perf {
    pub sum_us: u64,
    pub max_us: u64,
    pub n: u64,
    pub last_bytes: u64,
}

pub struct NodeState {
    pub charges: u32,
    pub respawn_at: u64,
}

pub struct World {
    pub data: &'static Data,
    pub data_dir: String,
    pub conns: HashMap<u64, Tx>,
    pub conn_player: HashMap<u64, u32>,
    pub players: HashMap<u32, Player>,
    pub names: HashMap<String, u32>,
    pub chans: Vec<Channel>,
    pub cap: usize,
    /// Static grid of node indices (nodes never move).
    pub ngrid: Grid,
    pub guilds: Vec<Guild>,
    pub market: MarketState,
    pub next_eid: u32,
    pub now: u64,
    start: Instant,
    tick_n: u64,
    pub rng: StdRng,
    pub perf: Perf,
    perf_t: Instant,
}

pub fn dist(ax: f32, ay: f32, bx: f32, by: f32) -> f32 {
    ((ax - bx).powi(2) + (ay - by).powi(2)).sqrt()
}

pub fn send_tx(tx: &Tx, v: &Value) {
    let _ = tx.send(v.to_string());
}

/// Read a field as u64, accepting numbers or numeric strings.
pub fn vu(v: &Value, k: &str) -> Option<u64> {
    match &v[k] {
        Value::Number(n) => n.as_u64().or_else(|| n.as_f64().filter(|f| *f >= 0.0).map(|f| f as u64)),
        Value::String(s) => s.parse().ok(),
        _ => None,
    }
}

pub fn vs<'a>(v: &'a Value, k: &str) -> &'a str {
    v[k].as_str().unwrap_or("")
}

pub fn vf(v: &Value, k: &str) -> Option<f32> {
    v[k].as_f64().map(|f| f as f32).filter(|f| f.is_finite())
}

impl World {
    pub fn new(data: &'static Data, data_dir: String) -> World {
        let _ = std::fs::create_dir_all(Path::new(&data_dir).join("players"));
        let gf: GuildsFile = save::load_json(&Path::new(&data_dir).join("guilds.json"));
        let market: MarketState = save::load_json(&Path::new(&data_dir).join("market.json"));
        let cap = std::env::var("CHANNEL_CAP").ok().and_then(|v| v.parse().ok()).unwrap_or(150usize).max(1);
        let mut ngrid = Grid::new(data.map.w, data.map.h);
        for (i, n) in data.map.nodes.iter().enumerate() {
            ngrid.insert(n.x, n.y, i as u32);
        }
        let mut w = World {
            data,
            data_dir,
            conns: HashMap::new(),
            conn_player: HashMap::new(),
            players: HashMap::new(),
            names: HashMap::new(),
            chans: vec![],
            cap,
            ngrid,
            guilds: gf.guilds,
            market,
            next_eid: 1,
            now: 0,
            start: Instant::now(),
            tick_n: 0,
            rng: StdRng::from_entropy(),
            perf: Perf::default(),
            perf_t: Instant::now(),
        };
        w.add_channel();
        println!(
            "[world] map {} {}×{} — {} quái/kênh, {} điểm khai thác, kênh tối đa {} người, {} bang, {} tin chợ",
            data.map.name,
            data.map.w,
            data.map.h,
            w.chans[0].monsters.len(),
            data.map.nodes.len(),
            w.cap,
            w.guilds.len(),
            w.market.listings.len()
        );
        w
    }

    pub fn add_channel(&mut self) -> usize {
        let data = self.data;
        let ch = self.chans.len();
        let monsters = self.new_monsters(ch);
        let g = Grid::new(data.map.w, data.map.h);
        let cells = g.cells.len();
        self.chans.push(Channel {
            monsters,
            nodes: data
                .map
                .nodes
                .iter()
                .map(|n| NodeState { charges: data.node_kinds[&n.kind].charges, respawn_at: 0 })
                .collect(),
            pgrid: Grid::new(data.map.w, data.map.h),
            mgrid: g,
            active: vec![false; cells],
            players: vec![],
            fx: vec![],
        });
        println!("[world] mở kênh {}", ch + 1);
        ch
    }

    pub fn chan_counts(&self) -> Vec<usize> {
        let mut c = vec![0usize; self.chans.len()];
        for p in self.players.values() {
            c[p.ch] += 1;
        }
        c
    }

    pub fn channels_json(&self, cur: usize) -> Value {
        let counts = self.chan_counts();
        let list: Vec<Value> =
            counts.iter().enumerate().map(|(i, n)| json!({"id": i + 1, "count": n, "cap": self.cap})).collect();
        json!({"t": "channels", "cur": cur + 1, "list": list})
    }

    /// Least-full channel with room; opens a new one when all are full.
    fn pick_channel(&mut self) -> usize {
        let counts = self.chan_counts();
        let best = counts.iter().enumerate().filter(|(_, n)| **n < self.cap).min_by_key(|(_, n)| **n).map(|(i, _)| i);
        match best {
            Some(i) => i,
            None => self.add_channel(),
        }
    }

    pub fn channel_switch(&mut self, eid: u32, v: &Value) {
        let now = self.now;
        let Some(target) = vu(v, "ch").map(|c| c as usize) else { return };
        let Some(p) = self.players.get(&eid) else { return };
        if target == 0 || target > self.chans.len() {
            return p.toast("Kênh không tồn tại", "bad");
        }
        let to = target - 1;
        if to == p.ch {
            return p.toast("Bạn đang ở kênh này", "info");
        }
        if p.dead {
            return p.toast("Không thể đổi kênh khi đã tử trận", "bad");
        }
        if p.in_combat(now) {
            return p.toast("Đang chiến đấu, không thể đổi kênh", "bad");
        }
        if self.chan_counts()[to] >= self.cap {
            return p.toast("Kênh đã đầy", "bad");
        }
        let from = p.ch;
        for m in self.chans[from].monsters.iter_mut() {
            if m.target == Some(eid) {
                m.target = None;
                m.returning = true;
            }
        }
        let p = self.players.get_mut(&eid).unwrap();
        // tell the client to drop everything it knew in the old channel (except itself)
        let gone: Vec<u32> = p.known.keys().copied().filter(|k| *k != eid).collect();
        p.send(&json!({"t": "snap", "ts": now, "e": [], "gone": gone}));
        p.known.retain(|k, _| *k == eid);
        p.ch = to;
        p.gathering = None;
        p.dirty = true;
        p.toast(&format!("Đã chuyển sang kênh {}", to + 1), "good");
        let cj = self.channels_json(to);
        self.players[&eid].send(&cj);
        println!("[channel] {} kênh {} → {}", self.players[&eid].s.name, from + 1, to + 1);
    }

    /// Called by the main loop with the duration of one iteration (events + tick).
    pub fn perf_record(&mut self, us: u64) {
        self.perf.sum_us += us;
        self.perf.max_us = self.perf.max_us.max(us);
        self.perf.n += 1;
        let el = self.perf_t.elapsed().as_secs_f64();
        if el >= 10.0 {
            let bytes = BYTES_OUT.load(Ordering::Relaxed);
            let out = (bytes - self.perf.last_bytes) as f64 / el;
            let counts = self.chan_counts();
            let mons: usize = self.chans.iter().map(|c| c.monsters.len()).sum();
            if !self.players.is_empty() {
                println!(
                    "[perf] {} người, kênh {:?}, {} quái — tick TB {:.2}ms, max {:.2}ms — gửi {:.2} MB/s ({:.1} KB/s/người)",
                    self.players.len(),
                    counts,
                    mons,
                    self.perf.sum_us as f64 / self.perf.n.max(1) as f64 / 1000.0,
                    self.perf.max_us as f64 / 1000.0,
                    out / 1e6,
                    out / 1e3 / self.players.len() as f64,
                );
            }
            self.perf = Perf { last_bytes: bytes, ..Perf::default() };
            self.perf_t = Instant::now();
        }
    }

    fn update_now(&mut self) {
        self.now = self.start.elapsed().as_millis() as u64;
    }

    pub fn handle_event(&mut self, ev: Ev) {
        self.update_now();
        match ev {
            Ev::Connect(id, tx) => {
                self.conns.insert(id, tx);
            }
            Ev::Disconnect(id) => {
                self.conns.remove(&id);
                if let Some(eid) = self.conn_player.remove(&id) {
                    self.logout(eid);
                }
            }
            Ev::Msg(id, text) => {
                let v: Value = match serde_json::from_str(&text) {
                    Ok(v) => v,
                    Err(_) => return,
                };
                let t = vs(&v, "t");
                if t == "ping" {
                    if let Some(tx) = self.conns.get(&id) {
                        send_tx(tx, &json!({"t": "pong", "c": v["c"].clone()}));
                    }
                    return;
                }
                match self.conn_player.get(&id).copied() {
                    Some(eid) => self.handle_msg(eid, &v),
                    None => {
                        if t == "login" {
                            self.login(id, &v);
                        }
                    }
                }
            }
        }
    }

    fn handle_msg(&mut self, eid: u32, v: &Value) {
        match vs(v, "t") {
            "input" => {
                if let Some(p) = self.players.get_mut(&eid) {
                    let mut dx = vf(v, "dx").unwrap_or(0.0);
                    let mut dy = vf(v, "dy").unwrap_or(0.0);
                    let l = (dx * dx + dy * dy).sqrt();
                    if l > 1.0 {
                        dx /= l;
                        dy /= l;
                    }
                    if l < 0.05 {
                        dx = 0.0;
                        dy = 0.0;
                    }
                    p.input = (dx, dy);
                }
            }
            "cast" => self.cast(eid, v),
            "use" => self.use_item(eid, v),
            "unequip" => self.unequip(eid, v),
            "drop" => self.drop_item(eid, v),
            "ride" => self.ride(eid),
            "respawn" => self.respawn(eid),
            "gather" => self.gather(eid, v),
            "npc" => self.npc_open(eid, v),
            "quest_accept" => self.quest_accept(eid, v),
            "quest_turnin" => self.quest_turnin(eid, v),
            "quest_abandon" => self.quest_abandon(eid, v),
            "shop_buy" => self.shop_buy(eid, v),
            "shop_sell" => self.shop_sell(eid, v),
            "craft" => self.craft(eid, v),
            "enhance" => self.enhance(eid, v),
            "skill_up" => self.skill_up(eid, v),
            "storage_put" => self.storage_move(eid, v, true),
            "storage_take" => self.storage_move(eid, v, false),
            "market_list" => self.market_list(eid, v),
            "market_buy" => self.market_buy(eid, v),
            "market_cancel" => self.market_cancel(eid, v),
            "market_query" => self.market_query(eid, v),
            "guild_create" => self.guild_create(eid, v),
            "guild_apply" => self.guild_apply(eid, v),
            "guild_accept" => self.guild_accept(eid, v, true),
            "guild_reject" => self.guild_accept(eid, v, false),
            "guild_leave" => self.guild_leave(eid),
            "guild_kick" => self.guild_kick(eid, v),
            "guild_promote" => self.guild_promote(eid, v),
            "guild_donate" => self.guild_donate(eid, v),
            "guild_query" => self.guild_query(eid),
            "chat" => self.chat(eid, v),
            "channel_switch" => self.channel_switch(eid, v),
            "channel_list" => {
                if let Some(p) = self.players.get(&eid) {
                    p.send(&self.channels_json(p.ch));
                }
            }
            _ => {}
        }
    }

    fn login_err(&self, conn: u64, msg: &str) {
        if let Some(tx) = self.conns.get(&conn) {
            send_tx(tx, &json!({"t": "err", "msg": msg}));
        }
    }

    fn login(&mut self, conn: u64, v: &Value) {
        let name = vs(v, "name").trim().to_string();
        let pass = vs(v, "pass").to_string();
        let cls = vs(v, "cls").to_string();
        let gender = match vs(v, "gender") {
            "" | "nam" => "nam",
            "nu" => "nu",
            _ => return self.login_err(conn, "Giới tính không hợp lệ"),
        };
        let n = name.chars().count();
        if !(2..=16).contains(&n) || !name.chars().all(|c| c.is_alphanumeric() || c == '_') {
            return self.login_err(conn, "Tên phải dài 2–16 ký tự, chỉ gồm chữ, số và dấu _");
        }
        if pass.chars().count() < 3 || pass.len() > 64 {
            return self.login_err(conn, "Mật khẩu phải có ít nhất 3 ký tự");
        }
        let key = name.to_lowercase();
        if self.names.contains_key(&key) {
            return self.login_err(conn, "Nhân vật này đang online");
        }
        let mut h = Sha256::new();
        h.update(format!("{key}:{pass}").as_bytes());
        let hash: String = h.finalize().iter().map(|b| format!("{b:02x}")).collect();
        let data = self.data;
        let mut created = false;
        let mut s = match save::load_player(&self.data_dir, &key) {
            Some(s) => {
                if s.pass != hash {
                    return self.login_err(conn, "Sai mật khẩu");
                }
                s
            }
            None => {
                if !data.classes.iter().any(|(id, _, _)| *id == cls) {
                    return self.login_err(conn, "Nhân vật chưa tồn tại — hãy chọn hệ để tạo mới");
                }
                created = true;
                let mut s = PlayerSave {
                    name: name.clone(),
                    pass: hash,
                    cls: cls.clone(),
                    gender: gender.into(),
                    lv: 1,
                    gold: 100,
                    sp: 1,
                    x: data.map.spawn.0,
                    y: data.map.spawn.1,
                    hp: 1e9,
                    mp: 1e9,
                    ..Default::default()
                };
                s.equip.insert("weapon".into(), Stack::new("kiem_go", 1));
                s.normalize(data);
                items::add(&mut s.bag, data, "binh_hp", 5, 0);
                s
            }
        };
        s.normalize(data);
        if s.map_ver != crate::mapgen::MAP_VER || data.map.blocked(s.x, s.y, PLAYER_R) {
            s.map_ver = crate::mapgen::MAP_VER;
            s.x = data.map.spawn.0;
            s.y = data.map.spawn.1;
        }
        let Some(tx) = self.conns.get(&conn).cloned() else { return };
        let eid = self.next_eid;
        self.next_eid += 1;
        let ch = self.pick_channel();
        let mut p = Player::new(eid, conn, tx, s);
        p.ch = ch;
        if p.s.hp <= 0.0 {
            p.s.hp = 1.0;
        }
        self.conn_player.insert(conn, eid);
        self.names.insert(key.clone(), eid);
        self.players.insert(eid, p);
        self.refresh_guild_of(eid);
        if created {
            let p = self.players.get_mut(&eid).unwrap();
            p.s.hp = p.st.hp;
            p.s.mp = p.st.mp;
        }
        let p = &self.players[&eid];
        p.send(&json!({"t": "welcome", "id": eid, "defs": data.defs_json, "map": data.map_json}));
        let me = self.me_json(p);
        p.send(&me);
        p.send(&self.channels_json(ch));
        p.toast(&format!("Chào mừng {} đến Trác Quận! (Kênh {})", p.s.name, ch + 1), "info");
        self.players.get_mut(&eid).unwrap().dirty = false;
        self.credit_market(eid);
        if self.players.len() <= 20 || self.players.len() % 50 == 0 {
            println!(
                "[login] {} ({}) kênh {}{} — online {}",
                name,
                cls,
                ch + 1,
                if created { " — nhân vật mới" } else { "" },
                self.players.len()
            );
        }
    }

    fn logout(&mut self, eid: u32) {
        if let Some(p) = self.players.remove(&eid) {
            save::save_player(&self.data_dir, &p.s);
            self.names.remove(&p.s.name.to_lowercase());
            if self.players.len() < 20 {
                println!("[logout] {}", p.s.name);
            }
            for m in self.chans[p.ch].monsters.iter_mut() {
                if m.target == Some(eid) {
                    m.target = None;
                }
            }
            let name = p.s.name.clone();
            if let Some(g) = p.guild {
                self.broadcast_guild_info(&g);
            }
            let _ = name;
        }
    }

    pub fn save_all(&mut self) {
        for p in self.players.values() {
            save::save_player(&self.data_dir, &p.s);
        }
        let dir = Path::new(&self.data_dir).to_path_buf();
        save::save_json(&dir.join("guilds.json"), &GuildsFile { guilds: self.guilds.clone() });
        save::save_json(&dir.join("market.json"), &self.market);
    }

    // ---------------------------------------------------------------- tick

    pub fn tick(&mut self) {
        self.update_now();
        self.tick_n += 1;
        let dt = TICK_MS as f32 / 1000.0;
        self.update_players(dt);
        self.rebuild_grids();
        self.update_nodes();
        self.update_monsters(dt);
        if self.tick_n % 20 == 0 {
            self.regen();
        }
        self.flush_fx();
        if self.tick_n % 2 == 0 {
            self.send_snapshots();
        }
        self.send_dirty();
        // autosave spread over 30s: each tick saves the players whose eid falls in this tick's slot
        let slot = self.tick_n % 600;
        for p in self.players.values() {
            if p.eid as u64 % 600 == slot {
                save::save_player(&self.data_dir, &p.s);
            }
        }
        if slot == 0 {
            let dir = Path::new(&self.data_dir).to_path_buf();
            save::save_json(&dir.join("guilds.json"), &GuildsFile { guilds: self.guilds.clone() });
            save::save_json(&dir.join("market.json"), &self.market);
        }
    }

    fn update_players(&mut self, dt: f32) {
        let now = self.now;
        let data = self.data;
        let mut finished: Vec<(u32, u32)> = vec![];
        for p in self.players.values_mut() {
            // buffs
            let before = p.buffs.len();
            p.buffs.retain(|b| b.until > now);
            if p.buffs.len() != before {
                p.recalc(data);
            }
            // combat dismount
            if p.riding && p.in_combat(now) {
                p.riding = false;
                p.recalc(data);
            }
            let (dx, dy) = p.input;
            if p.dead || (dx == 0.0 && dy == 0.0) {
                p.moving = false;
            } else {
                let spd = 200.0 * (1.0 + (p.st.spd + p.mount_spd) / 100.0);
                let nx = p.s.x + dx * spd * dt;
                if !data.map.blocked(nx, p.s.y, PLAYER_R) {
                    p.s.x = nx;
                }
                let ny = p.s.y + dy * spd * dt;
                if !data.map.blocked(p.s.x, ny, PLAYER_R) {
                    p.s.y = ny;
                }
                p.moving = true;
                if dx.abs() > 0.1 {
                    p.facing = if dx > 0.0 { 1 } else { -1 };
                }
                p.dir = if dy.abs() > dx.abs() {
                    if dy > 0.0 {
                        "down"
                    } else {
                        "up"
                    }
                } else {
                    "side"
                };
                if p.gathering.is_some() {
                    p.gathering = None;
                    p.dirty_lite = true;
                }
            }
            if let Some(g) = &p.gathering {
                if now >= g.end {
                    finished.push((p.eid, g.node));
                    p.gathering = None;
                    p.dirty_lite = true;
                }
            }
        }
        for (eid, node) in finished {
            self.finish_gather(eid, node);
        }
    }

    fn rebuild_grids(&mut self) {
        let now = self.now;
        for c in self.chans.iter_mut() {
            c.pgrid.clear();
            c.mgrid.clear();
            c.players.clear();
            c.active.iter_mut().for_each(|a| *a = false);
        }
        for p in self.players.values() {
            let c = &mut self.chans[p.ch];
            c.pgrid.insert(p.s.x, p.s.y, p.eid);
            c.players.push(p.eid);
            c.pgrid.mark(p.s.x, p.s.y, WAKE_R, &mut c.active);
        }
        for c in self.chans.iter_mut() {
            if c.players.is_empty() {
                continue;
            }
            for (i, m) in c.monsters.iter().enumerate() {
                if m.dead && now >= m.died_at + 1500 {
                    continue;
                }
                c.mgrid.insert(m.x, m.y, i as u32);
            }
        }
    }

    fn update_nodes(&mut self) {
        if self.tick_n % 10 != 0 {
            return;
        }
        let now = self.now;
        let data = self.data;
        for c in self.chans.iter_mut() {
            for (n, d) in c.nodes.iter_mut().zip(data.map.nodes.iter()) {
                if n.charges == 0 && now >= n.respawn_at {
                    n.charges = data.node_kinds[&d.kind].charges;
                }
            }
        }
    }


    fn regen(&mut self) {
        let now = self.now;
        for p in self.players.values_mut() {
            if p.dead || p.in_combat(now) {
                continue;
            }
            let (hp, mp) = (p.s.hp, p.s.mp);
            p.s.hp = (p.s.hp + p.st.hp * 0.02).min(p.st.hp);
            p.s.mp = (p.s.mp + p.st.mp * 0.03).min(p.st.mp);
            if hp != p.s.hp || mp != p.s.mp {
                p.dirty_lite = true;
            }
        }
    }

    fn flush_fx(&mut self) {
        let mut ids: Vec<u32> = Vec::new();
        for c in 0..self.chans.len() {
            if self.chans[c].fx.is_empty() {
                continue;
            }
            let fx = std::mem::take(&mut self.chans[c].fx);
            let ch = &self.chans[c];
            for (x, y, s) in fx {
                ids.clear();
                ch.pgrid.query(x, y, FX_RANGE, &mut ids);
                for pid in ids.iter() {
                    if let Some(p) = self.players.get(pid) {
                        if dist(x, y, p.s.x, p.s.y) <= FX_RANGE {
                            p.send_str(s.clone());
                        }
                    }
                }
            }
        }
    }

    pub fn push_fx(&mut self, ch: usize, x: f32, y: f32, v: Value) {
        self.chans[ch].fx.push((x, y, v.to_string()));
    }

    /// Per client: `ent` (static info of entities new to it / changed), then `snap` (dynamic fields of
    /// entities that changed since last sent + `gone` ids). Max SNAP_MAX nearest entities.
    fn send_snapshots(&mut self) {
        let now = self.now;
        let with_nodes = self.tick_n % 10 == 0;
        let mut cand: Vec<(f32, u32, u32)> = Vec::new(); // (d2, eid, monster idx or u32::MAX)
        let mut ids: Vec<u32> = Vec::new();
        for c in 0..self.chans.len() {
            if self.chans[c].players.is_empty() {
                continue;
            }
            // ---- pre-serialize this channel's entities once
            let ch = &self.chans[c];
            let mut mdyn: Vec<Option<(String, u64)>> = Vec::with_capacity(ch.monsters.len());
            for m in &ch.monsters {
                if (m.dead && now >= m.died_at + 1500) || !ch.active[ch.mgrid.idx(m.x, m.y)] {
                    mdyn.push(None);
                    continue;
                }
                let d = format!(
                    "[{},{},{},{},{},\"{}\",{},\"{}\"]",
                    m.eid,
                    m.x.round() as i32,
                    m.y.round() as i32,
                    m.hp.max(0.0).round() as i64,
                    m.def.hp as i64,
                    m.anim_now(now),
                    m.facing,
                    m.dir
                );
                let h = fnv(&d);
                mdyn.push(Some((d, h)));
            }
            // players: eid -> (dyn, dyn hash, static, static hash)
            let mut pinfo: HashMap<u32, (String, u64, String, u64)> = HashMap::with_capacity(ch.players.len());
            for pid in &ch.players {
                let p = &self.players[pid];
                let d = format!(
                    "[{},{},{},{},{},\"{}\",{},\"{}\"]",
                    p.eid,
                    p.s.x.round() as i32,
                    p.s.y.round() as i32,
                    p.s.hp.round() as i64,
                    p.st.hp.round() as i64,
                    p.anim_now(now),
                    p.facing,
                    p.dir
                );
                let mount = if p.riding { p.s.equip.get("mount").map(|m| m.item.clone()) } else { None };
                let st = json!({
                    "id": p.eid, "k": "p", "n": p.s.name, "lv": p.s.lv, "c": p.s.cls, "s": p.s.gender,
                    "m": mount, "g": p.guild,
                })
                .to_string();
                let (dh, sh) = (fnv(&d), fnv(&st));
                pinfo.insert(p.eid, (d, dh, st, sh));
            }
            let plist = ch.players.clone();
            for pid in plist {
                let (px, py) = {
                    let p = &self.players[&pid];
                    (p.s.x, p.s.y)
                };
                // ---- candidates within AOI
                cand.clear();
                ids.clear();
                ch.pgrid.query(px, py, AOI, &mut ids);
                for id in ids.iter() {
                    let o = &self.players[id];
                    let d2 = (o.s.x - px).powi(2) + (o.s.y - py).powi(2);
                    if d2 <= AOI * AOI {
                        cand.push((if *id == pid { -1.0 } else { d2 }, *id, u32::MAX));
                    }
                }
                ids.clear();
                ch.mgrid.query(px, py, AOI, &mut ids);
                for i in ids.iter() {
                    if mdyn[*i as usize].is_none() {
                        continue;
                    }
                    let m = &ch.monsters[*i as usize];
                    let d2 = (m.x - px).powi(2) + (m.y - py).powi(2);
                    if d2 <= AOI * AOI {
                        cand.push((d2, m.eid, *i));
                    }
                }
                if cand.len() > SNAP_MAX {
                    cand.select_nth_unstable_by(SNAP_MAX, |a, b| a.0.partial_cmp(&b.0).unwrap_or(std::cmp::Ordering::Equal));
                    cand.truncate(SNAP_MAX);
                }
                // ---- diff against what this client knows
                let p = self.players.get_mut(&pid).unwrap();
                let mut ent = String::new();
                let mut e = String::new();
                let mut known: HashMap<u32, (u64, u64)> = HashMap::with_capacity(cand.len());
                for (_, eid, mi) in cand.iter() {
                    let prev = p.known.get(eid).copied();
                    let (sh, dh) = if *mi == u32::MAX {
                        let (d, dh, st, sh) = &pinfo[eid];
                        if prev.map(|k| k.0) != Some(*sh) {
                            if !ent.is_empty() {
                                ent.push(',');
                            }
                            ent.push_str(st);
                        }
                        if prev.map(|k| k.1) != Some(*dh) {
                            if !e.is_empty() {
                                e.push(',');
                            }
                            e.push_str(d);
                        }
                        (*sh, *dh)
                    } else {
                        let (d, dh) = mdyn[*mi as usize].as_ref().unwrap();
                        let sh = *eid as u64 | (1 << 40);
                        if prev.map(|k| k.0) != Some(sh) {
                            let m = &ch.monsters[*mi as usize];
                            if !ent.is_empty() {
                                ent.push(',');
                            }
                            ent.push_str(&format!(
                                "{{\"id\":{},\"k\":\"m\",\"n\":\"{}\",\"lv\":{},\"mt\":\"{}\"}}",
                                m.eid, m.def.name, m.def.lv, m.def.id
                            ));
                        }
                        if prev.map(|k| k.1) != Some(*dh) {
                            if !e.is_empty() {
                                e.push(',');
                            }
                            e.push_str(d);
                        }
                        (sh, *dh)
                    };
                    known.insert(*eid, (sh, dh));
                }
                let mut gone = String::new();
                for k in p.known.keys() {
                    if !known.contains_key(k) {
                        if !gone.is_empty() {
                            gone.push(',');
                        }
                        gone.push_str(&k.to_string());
                    }
                }
                p.known = known;
                let mut nodes = String::new();
                if with_nodes {
                    ids.clear();
                    self.ngrid.query(px, py, AOI, &mut ids);
                    for i in ids.iter() {
                        let nd = &self.data.map.nodes[*i as usize];
                        if dist(nd.x, nd.y, px, py) <= AOI {
                            if !nodes.is_empty() {
                                nodes.push(',');
                            }
                            nodes.push_str(&format!("[{},{}]", nd.id, if ch.nodes[*i as usize].charges > 0 { 1 } else { 0 }));
                        }
                    }
                }
                if !ent.is_empty() {
                    p.send_str(format!("{{\"t\":\"ent\",\"e\":[{ent}]}}"));
                }
                p.snap_n += 1;
                if !e.is_empty() || !gone.is_empty() || !nodes.is_empty() || p.snap_n % 10 == 0 {
                    let nodes_part = if with_nodes { format!(",\"nodes\":[{nodes}]") } else { String::new() };
                    p.send_str(format!("{{\"t\":\"snap\",\"ts\":{now},\"e\":[{e}],\"gone\":[{gone}]{nodes_part}}}"));
                }
            }
        }
    }

    /// Full `me` when inventory/quests/etc. changed, partial `me` for hp/mp/exp/cds; 5Hz per player (staggered).
    fn send_dirty(&mut self) {
        let tick = self.tick_n;
        let due: Vec<u32> = self
            .players
            .values()
            .filter(|p| (p.dirty || p.dirty_lite) && (p.eid as u64 + tick) % ME_EVERY == 0)
            .map(|p| p.eid)
            .collect();
        for eid in due {
            let p = &self.players[&eid];
            let me = if p.dirty { self.me_json(p) } else { self.me_lite_json(p) };
            let p = self.players.get_mut(&eid).unwrap();
            p.send(&me);
            p.dirty = false;
            p.dirty_lite = false;
        }
    }

    pub fn me_lite_json(&self, p: &Player) -> Value {
        let now = self.now;
        let mut cds = serde_json::Map::new();
        for (k, until) in &p.cds {
            if *until > now {
                cds.insert(k.clone(), json!(until - now));
            }
        }
        let buffs: Vec<Value> = p
            .buffs
            .iter()
            .map(|b| json!({"skill": b.skill, "ms": b.until.saturating_sub(now)}))
            .collect();
        let gathering = p
            .gathering
            .as_ref()
            .map(|g| json!({"node": g.node, "ms": g.end.saturating_sub(now), "total": g.total}));
        let exp_next = self.data.exp_table.get(p.s.lv as usize).copied().unwrap_or(0);
        json!({
            "t": "me", "partial": true, "lv": p.s.lv, "exp": p.s.exp, "exp_next": exp_next, "gold": p.s.gold,
            "hp": p.s.hp.round() as i64, "mhp": p.st.hp.round() as i64,
            "mp": p.s.mp.round() as i64, "mmp": p.st.mp.round() as i64,
            "stats": p.st.to_json(), "power": p.power(), "sp": p.s.sp, "cds": cds, "riding": p.riding,
            "buffs": buffs, "dead": p.dead, "gathering": gathering,
            "x": p.s.x.round(), "y": p.s.y.round(), "ch": p.ch + 1,
        })
    }

    pub fn me_json(&self, p: &Player) -> Value {
        let now = self.now;
        let data = self.data;
        let bag: Vec<Value> = p.s.bag.iter().map(|s| s.as_ref().map(|s| s.to_json()).unwrap_or(Value::Null)).collect();
        let storage: Vec<Value> =
            p.s.storage.iter().map(|s| s.as_ref().map(|s| s.to_json()).unwrap_or(Value::Null)).collect();
        let mut equip = serde_json::Map::new();
        for slot in EQUIP_SLOTS {
            equip.insert(slot.into(), p.s.equip.get(slot).map(|s| s.to_json()).unwrap_or(Value::Null));
        }
        let mut cds = serde_json::Map::new();
        for (k, until) in &p.cds {
            if *until > now {
                cds.insert(k.clone(), json!(until - now));
            }
        }
        let active: Vec<Value> = p
            .s
            .quests_active
            .iter()
            .filter_map(|q| {
                let def = data.quests.get(&q.id)?;
                let prog = self.quest_prog(p, &q.id);
                Some(json!({"id": q.id, "prog": prog, "done": prog >= def.count}))
            })
            .collect();
        let buffs: Vec<Value> = p
            .buffs
            .iter()
            .map(|b| json!({"skill": b.skill, "ms": b.until.saturating_sub(now)}))
            .collect();
        let gathering = p
            .gathering
            .as_ref()
            .map(|g| json!({"node": g.node, "ms": g.end.saturating_sub(now), "total": g.total}));
        let exp_next = data.exp_table.get(p.s.lv as usize).copied().unwrap_or(0);
        json!({
            "t": "me", "name": p.s.name, "cls": p.s.cls, "gender": p.s.gender, "lv": p.s.lv, "exp": p.s.exp, "exp_next": exp_next,
            "gold": p.s.gold, "hp": p.s.hp.round() as i64, "mhp": p.st.hp.round() as i64,
            "mp": p.s.mp.round() as i64, "mmp": p.st.mp.round() as i64,
            "stats": p.st.to_json(), "power": p.power(), "sp": p.s.sp,
            "skills": p.s.skills, "cds": cds, "bag": bag, "equip": equip, "riding": p.riding,
            "storage": storage,
            "quests": {"active": active, "done": p.s.quests_done},
            "guild": p.guild, "buffs": buffs, "dead": p.dead, "gathering": gathering,
            "x": p.s.x.round(), "y": p.s.y.round(), "ch": p.ch + 1,
        })
    }

    /// Recompute guild name/level for a player and recalc stats.
    pub fn refresh_guild_of(&mut self, eid: u32) {
        let data = self.data;
        let Some(p) = self.players.get_mut(&eid) else { return };
        let key = p.s.name.to_lowercase();
        let g = self.guilds.iter().find(|g| g.members.iter().any(|m| m.name.to_lowercase() == key));
        p.guild = g.map(|g| g.name.clone());
        p.guild_lv = g.map(|g| g.lv).unwrap_or(0);
        p.recalc(data);
    }

    pub fn player_by_name(&self, name: &str) -> Option<u32> {
        let key = name.to_lowercase();
        self.names.get(&key).copied()
    }

    /// Is the player within NPC_RANGE of an NPC offering `service`?
    pub fn near_service(&self, p: &Player, service: &str) -> bool {
        self.data
            .npcs
            .iter()
            .any(|n| n.services.iter().any(|s| s == service) && dist(n.x, n.y, p.s.x, p.s.y) <= NPC_RANGE)
    }

    pub fn near_npc(&self, p: &Player, npc: &str) -> bool {
        self.data.npc(npc).map(|n| dist(n.x, n.y, p.s.x, p.s.y) <= NPC_RANGE).unwrap_or(false)
    }
}
