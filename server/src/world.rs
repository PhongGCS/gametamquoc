//! World state, connection/login handling, main tick, snapshots and `me` updates.

use crate::combat::Monster;
use crate::grid::{fnv, Grid};
use crate::player::BYTES_OUT;
use crate::data::{Data, MapDef, EQUIP_SLOTS};
use crate::items;
use crate::player::{Player, PlayerSave, Stack};
use crate::auth::{self, Limiter, LoginDone, Outcome};
use crate::db::Db;
use crate::social::{Guild, MarketState};
use crate::{Ev, Tx};
use rand::{rngs::StdRng, SeedableRng};
use serde_json::{json, Value};
use std::collections::{HashMap, HashSet};
use std::sync::Arc;
use std::sync::atomic::Ordering;
use std::time::Instant;

pub const TICK_MS: u64 = 50;
pub const AOI: f32 = 1100.0;
pub const FX_RANGE: f32 = 1300.0;
pub const NPC_RANGE: f32 = 160.0;
pub const PLAYER_R: f32 = 10.0;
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
/// After a map change portals are ignored this long (no bouncing back).
pub const PORTAL_CD_MS: u64 = 1500;
/// Login rate limit window.
pub const LOGIN_FAIL_WINDOW_MS: u64 = 5 * 60 * 1000;

/// One instance = (map, channel number). Monsters / nodes / fx are per instance; accounts, guilds, market, chat are global.
/// A player's channel number carries over when walking through a portal.
pub struct Channel {
    /// Index into `Data.maps`.
    pub map: usize,
    /// Channel number (0-based; shown to players as num+1).
    pub num: usize,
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
    /// Đồ nằm trên đất (ground.rs) + số phiên bản (đổi → gửi lại cho client).
    pub ground: Vec<crate::ground::GroundItem>,
    pub ground_ver: u64,
    /// Bản sao cảnh Sử Ký (su_ky.rs `sk_scene_*`): không nằm trong `World.inst`, không có quái thường, không chọn kênh vào.
    pub scene: bool,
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
    pub db: Db,
    pub conns: HashMap<u64, Tx>,
    /// Client IP per connection (rate limiting).
    pub(crate) conn_ip: HashMap<u64, String>,
    /// Connections with a login in flight (DB load / argon2 off-thread).
    pub(crate) login_conns: HashSet<u64>,
    /// Account keys with a login in flight.
    pub(crate) login_keys: HashSet<String>,
    /// Failed logins per IP / per account.
    pub(crate) fail_ip: Limiter,
    pub(crate) fail_acc: Limiter,
    /// Caps concurrent argon2 hashing (memory-hard: ~19MB each).
    pub(crate) auth_sem: Arc<tokio::sync::Semaphore>,
    /// khoá ký mã phiên ghi nhớ đăng nhập (auth::load_secret, DATA_DIR/session.key); rỗng = tắt
    pub(crate) token_secret: Vec<u8>,
    pub(crate) ev_tx: tokio::sync::mpsc::UnboundedSender<Ev>,
    pub(crate) rt: tokio::runtime::Handle,
    pub conn_player: HashMap<u64, u32>,
    /// Kết nối đã đăng nhập tài khoản, đang ở màn chọn nhân vật (account.rs).
    pub(crate) conn_acc: HashMap<u64, crate::account::AccSess>,
    pub players: HashMap<u32, Player>,
    pub names: HashMap<String, u32>,
    /// All instances; `Player.ch` and monster eids index into this.
    pub chans: Vec<Channel>,
    /// (map, channel number) -> instance index.
    pub inst: HashMap<(usize, usize), usize>,
    /// Per-instance player cap.
    pub cap: usize,
    /// Static grid of node indices per map (nodes never move).
    pub ngrids: Vec<Grid>,
    pub guilds: Vec<Guild>,
    pub market: MarketState,
    pub next_eid: u32,
    pub now: u64,
    /// Id cấp cho đồ nằm đất.
    pub ground_seq: u32,
    start: Instant,
    pub tick_n: u64,
    pub rng: StdRng,
    /// Phép vùng của quái đang chờ nổ: (instance, x, y, bán kính, sát thương thô, lúc nổ, fx).
    pub aoes: Vec<(usize, f32, f32, f32, f32, u64, String)>,
    /// Độc trên người chơi: (player, sát thương mỗi nhịp, nhịp kế, số nhịp còn).
    pub dots: Vec<(u32, f32, u64, u32)>,
    pub perf: Perf,
    perf_t: Instant,
    /// Runtime gameplay multipliers (admin web). Defaults = normal behaviour; only changed when admin is enabled.
    pub cfg: crate::admin::AdminCfg,
    /// Where "Lưu" writes the admin config (Some only when admin is enabled).
    pub admin_cfg_path: Option<std::path::PathBuf>,
    /// Bản sao cảnh đã trống, dùng lại cho lần vào cảnh sau (cùng map).
    pub scene_free: Vec<usize>,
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
    pub fn new(
        data: &'static Data,
        db: Db,
        guilds: Vec<Guild>,
        market: MarketState,
        ev_tx: tokio::sync::mpsc::UnboundedSender<Ev>,
    ) -> World {
        let env_n = |k: &str, d: usize| std::env::var(k).ok().and_then(|v| v.parse().ok()).unwrap_or(d);
        let hash_par = std::thread::available_parallelism().map(|n| n.get()).unwrap_or(2).clamp(1, 8);
        let cap = std::env::var("CHANNEL_CAP").ok().and_then(|v| v.parse().ok()).unwrap_or(150usize).max(1);
        let ngrids: Vec<Grid> = data
            .maps
            .iter()
            .map(|m| {
                let mut g = Grid::new(m.w, m.h);
                for (i, n) in m.nodes.iter().enumerate() {
                    g.insert(n.x, n.y, i as u32);
                }
                g
            })
            .collect();
        let mut w = World {
            data,
            db,
            conns: HashMap::new(),
            conn_ip: HashMap::new(),
            login_conns: HashSet::new(),
            login_keys: HashSet::new(),
            fail_ip: Limiter::new(env_n("LOGIN_MAX_FAIL_IP", 20), LOGIN_FAIL_WINDOW_MS),
            fail_acc: Limiter::new(env_n("LOGIN_MAX_FAIL_ACCOUNT", 5), LOGIN_FAIL_WINDOW_MS),
            auth_sem: Arc::new(tokio::sync::Semaphore::new(hash_par)),
            token_secret: Vec::new(),
            ev_tx,
            rt: tokio::runtime::Handle::current(),
            conn_player: HashMap::new(),
            conn_acc: HashMap::new(),
            players: HashMap::new(),
            names: HashMap::new(),
            chans: vec![],
            inst: HashMap::new(),
            cap,
            ngrids,
            guilds,
            market,
            next_eid: 1,
            now: 0,
            ground_seq: 0,
            start: Instant::now(),
            tick_n: 0,
            rng: StdRng::from_entropy(),
            aoes: vec![],
            dots: vec![],
            perf: Perf::default(),
            perf_t: Instant::now(),
            cfg: Default::default(),
            admin_cfg_path: None,
            scene_free: vec![],
        };
        for mi in 0..data.maps.len() {
            w.add_channel(mi, 0);
        }
        for m in &data.maps {
            let mons: u32 = m.spawns.iter().map(|s| s.count).sum();
            let rare = m.nodes.iter().filter(|n| data.node_kinds.get(&n.kind).map(|k| k.rare).unwrap_or(false)).count();
            let to: Vec<&str> = m.portals.iter().map(|p| p.to.as_str()).collect();
            println!(
                "[world] map {:<15} {:<22} {}×{} — cấp {}–{}, {} quái/kênh, {} điểm khai thác ({} quý), cổng → {}",
                m.id,
                m.name,
                m.w,
                m.h,
                m.lv_range.0,
                m.lv_range.1,
                mons,
                m.nodes.len(),
                rare,
                to.join(", ")
            );
        }
        println!(
            "[world] {} map, mỗi kênh tối đa {} người/map, {} bang, {} tin chợ",
            data.maps.len(),
            w.cap,
            w.guilds.len(),
            w.market.listings.len()
        );
        w
    }

    /// Map of an instance.
    pub fn map_of(&self, inst: usize) -> &'static MapDef {
        let data: &'static Data = self.data;
        &data.maps[self.chans[inst].map]
    }

    /// Opens the instance (map, channel number `num`).
    pub fn add_channel(&mut self, map: usize, num: usize) -> usize {
        let data = self.data;
        let m = &data.maps[map];
        let inst = self.chans.len();
        let monsters = self.new_monsters(inst, map);
        let g = Grid::new(m.w, m.h);
        let cells = g.cells.len();
        self.chans.push(Channel {
            map,
            num,
            monsters,
            nodes: m.nodes.iter().map(|n| NodeState { charges: data.node_kinds[&n.kind].charges, respawn_at: 0 }).collect(),
            pgrid: Grid::new(m.w, m.h),
            mgrid: g,
            active: vec![false; cells],
            players: vec![],
            fx: vec![],
            ground: vec![],
            ground_ver: 1,
            scene: false,
        });
        self.inst.insert((map, num), inst);
        if inst >= data.maps.len() && num != usize::MAX {
            println!("[world] mở {} kênh {}", m.name, num + 1);
        }
        inst
    }

    /// Instance of (map, channel number), created on first use.
    pub fn instance(&mut self, map: usize, num: usize) -> usize {
        match self.inst.get(&(map, num)) {
            Some(&i) => i,
            None => self.add_channel(map, num),
        }
    }

    /// Number of channel numbers in use (over all maps).
    fn chan_nums(&self) -> usize {
        self.chans.iter().filter(|c| !c.scene).map(|c| c.num + 1).max().unwrap_or(1)
    }

    pub fn chan_counts(&self) -> Vec<usize> {
        let mut c = vec![0usize; self.chans.len()];
        for p in self.players.values() {
            c[p.ch] += 1;
        }
        c
    }

    /// Channel list of the instance's map (every channel number in use anywhere; count 0 = not opened yet).
    pub fn channels_json(&self, inst: usize) -> Value {
        let counts = self.chan_counts();
        let map = self.chans[inst].map;
        let list: Vec<Value> = (0..self.chan_nums())
            .map(|n| {
                let c = self.inst.get(&(map, n)).map(|&i| counts[i]).unwrap_or(0);
                json!({"id": n + 1, "count": c, "cap": self.cap})
            })
            .collect();
        json!({"t": "channels", "cur": self.chans[inst].num + 1, "map": self.data.maps[map].id, "list": list})
    }

    /// Least-full open channel of `map` with room; otherwise the first channel number that is free / not opened.
    fn pick_channel(&mut self, map: usize) -> usize {
        let counts = self.chan_counts();
        let best = self
            .chans
            .iter()
            .enumerate()
            .filter(|(i, c)| c.map == map && !c.scene && counts[*i] < self.cap)
            .min_by_key(|(i, c)| (counts[*i], c.num))
            .map(|(i, _)| i);
        if let Some(i) = best {
            return i;
        }
        let mut n = 0;
        while self.inst.contains_key(&(map, n)) {
            n += 1;
        }
        self.add_channel(map, n)
    }

    /// Moves a player to `map` at (x,y) — portals and respawn. Keeps the channel number when that instance has room,
    /// otherwise picks another channel of the destination map and tells the player.
    pub fn transfer(&mut self, eid: u32, map: usize, x: f32, y: f32) {
        let now = self.now;
        let data = self.data;
        let Some(from) = self.players.get(&eid).map(|p| p.ch) else { return };
        let num = self.chans[from].num;
        let counts = self.chan_counts();
        let full = self.inst.get(&(map, num)).map(|&i| counts[i] >= self.cap).unwrap_or(false);
        let to = if full { self.pick_channel(map) } else { self.instance(map, num) };
        let new_num = self.chans[to].num;
        let md = &data.maps[map];
        self.place(eid, to, x, y);
        let p = self.players.get_mut(&eid).unwrap();
        p.portal_cd = now + PORTAL_CD_MS;
        if full {
            p.toast(&format!("Kênh {} của {} đã đầy — chuyển sang kênh {}", num + 1, md.name, new_num + 1), "info");
        }
        let cj = self.channels_json(to);
        let p = &self.players[&eid];
        p.send(&cj);
        if self.players.len() <= 20 {
            println!("[map] {} → {} (kênh {})", p.s.name, md.id, new_num + 1);
        }
    }

    /// Đặt người chơi vào instance `to` tại (x,y) và gửi `map_change` (không gửi danh sách kênh).
    pub fn place(&mut self, eid: u32, to: usize, x: f32, y: f32) {
        let data = self.data;
        let Some(from) = self.players.get(&eid).map(|p| p.ch) else { return };
        for m in self.chans[from].monsters.iter_mut() {
            if m.target == Some(eid) {
                m.target = None;
                m.returning = true;
            }
        }
        let map = self.chans[to].map;
        let num = self.chans[to].num;
        let p = self.players.get_mut(&eid).unwrap();
        p.ch = to;
        p.s.map = data.maps[map].id.clone();
        p.s.x = x;
        p.s.y = y;
        p.known.clear();
        p.gathering = None;
        p.dirty = true;
        p.send(&json!({"t": "map_change", "map": data.map_json[map], "x": x.round(), "y": y.round(), "ch": num + 1}));
        if from != to && self.chans[from].scene {
            self.sk_scene_release(from);
        }
    }

    pub fn channel_switch(&mut self, eid: u32, v: &Value) {
        let now = self.now;
        let Some(target) = vu(v, "ch").map(|c| c as usize) else { return };
        let Some(p) = self.players.get(&eid) else { return };
        if target == 0 || target > self.chan_nums() {
            return p.toast("Kênh không tồn tại", "bad");
        }
        let (map, cur_num) = (self.chans[p.ch].map, self.chans[p.ch].num);
        let num = target - 1;
        if num == cur_num {
            return p.toast("Bạn đang ở kênh này", "info");
        }
        if self.chans[p.ch].scene {
            return p.toast("Đang trong cảnh — rời cảnh trước", "bad");
        }
        if p.dead {
            return p.toast("Không thể đổi kênh khi đã tử trận", "bad");
        }
        if p.in_combat(now) {
            return p.toast("Đang chiến đấu, không thể đổi kênh", "bad");
        }
        if self.inst.get(&(map, num)).map(|&i| self.chan_counts()[i] >= self.cap).unwrap_or(false) {
            return p.toast("Kênh đã đầy", "bad");
        }
        let from = p.ch;
        let to = self.instance(map, num);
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
        p.toast(&format!("Đã chuyển sang kênh {}", num + 1), "good");
        let cj = self.channels_json(to);
        self.players[&eid].send(&cj);
        println!("[channel] {} ({}) kênh {} → {}", self.players[&eid].s.name, self.data.maps[map].id, cur_num + 1, num + 1);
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
            Ev::Connect(id, tx, ip) => {
                self.conns.insert(id, tx);
                self.conn_ip.insert(id, ip);
            }
            Ev::Login(done) => self.login_done(*done),
            Ev::Acc(ev) => self.acc_event(*ev),
            Ev::Admin(req) => self.admin_request(req),
            Ev::AdminOffline(req, res) => self.admin_offline(req, res),
            Ev::Disconnect(id) => {
                self.conns.remove(&id);
                self.conn_ip.remove(&id);
                self.conn_acc.remove(&id);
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
                        match t {
                            "login" => self.login(id, &v),
                            "acc_login" => self.acc_login(id, &v),
                            "acc_token" => self.acc_token(id, &v),
                            "char_create" => self.char_create(id, &v),
                            "char_enter" => self.char_enter(id, &v),
                            _ => {}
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
            "pk_toggle" => self.pk_toggle(eid, v),
            "skill_bar_set" => self.skill_bar_set(eid, v),
            "use" => self.use_item(eid, v),
            "unequip" => self.unequip(eid, v),
            "drop" => self.drop_item(eid, v),
            "drop_ground" => self.drop_ground(eid, v),
            "pickup" => self.pickup(eid, v),
            "auto_loot" => self.set_auto_loot(eid, v),
            "ride" => self.ride(eid),
            "respawn" => self.respawn(eid),
            "travel" => self.travel(eid, v),
            "gather" => self.gather(eid, v),
            "npc" => self.npc_open(eid, v),
            "quest_accept" => self.quest_accept(eid, v),
            "quest_turnin" => self.quest_turnin(eid, v),
            "quest_abandon" => self.quest_abandon(eid, v),
            "quest_choose" => self.quest_choose(eid, v),
            "codex_list" => self.codex_list(eid),
            "codex_page" => self.codex_page(eid, v),
            "shop_buy" => self.shop_buy(eid, v),
            "shop_sell" => self.shop_sell(eid, v),
            "craft" => self.craft(eid, v),
            "merge" => self.merge(eid, v),
            "refine" => self.refine(eid, v),
            "socket" => self.socket(eid, v),
            "gem" => self.gem(eid, v),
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
            "scene_enter" => {
                let q = vs(v, "quest").to_string();
                self.sk_scene_enter(eid, &q, true);
            }
            "scene_leave" => self.sk_scene_leave(eid, "leave"),
            "channel_list" => {
                if let Some(p) = self.players.get(&eid) {
                    p.send(&self.channels_json(p.ch));
                }
            }
            _ => {}
        }
    }

    pub(crate) fn login_err(&self, conn: u64, msg: &str) {
        if let Some(tx) = self.conns.get(&conn) {
            send_tx(tx, &json!({"t": "err", "msg": msg}));
        }
    }

    fn login(&mut self, conn: u64, v: &Value) {
        if self.login_conns.contains(&conn) {
            return; // previous attempt still being checked
        }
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
        // old accounts may have shorter passwords: only new characters need PASS_MIN
        let pl = pass.chars().count();
        if pl == 0 || pl > auth::PASS_MAX {
            return self.login_err(conn, "Mật khẩu phải dài 6–64 ký tự");
        }
        let key = name.to_lowercase();
        if self.names.contains_key(&key) {
            return self.login_err(conn, "Nhân vật này đang online");
        }
        if self.login_keys.contains(&key) {
            return self.login_err(conn, "Nhân vật này đang đăng nhập, thử lại sau");
        }
        let ip = format!("ip:{}", self.conn_ip.get(&conn).map(|s| s.as_str()).unwrap_or("?"));
        let now = self.now;
        if let Some(ms) = self.fail_ip.blocked(&ip, now).or_else(|| self.fail_acc.blocked(&key, now)) {
            return self.login_err(conn, &auth::blocked_msg(ms));
        }
        let can_create: Result<(), &'static str> = if !self.data.classes.iter().any(|(id, _, _)| *id == cls) {
            Err("Nhân vật chưa tồn tại — hãy chọn hệ để tạo mới")
        } else if pl < auth::PASS_MIN {
            Err("Mật khẩu phải dài 6–64 ký tự")
        } else {
            Ok(())
        };
        self.login_conns.insert(conn);
        self.login_keys.insert(key.clone());
        // DB load on the writer thread, then argon2 on a blocking thread; result comes back as Ev::Login
        let (ev_tx, sem, rt) = (self.ev_tx.clone(), self.auth_sem.clone(), self.rt.clone());
        let k2 = key.clone();
        self.db.load_player(
            key.clone(),
            Box::new(move |loaded| {
                rt.spawn(async move {
                    let _permit = sem.acquire_owned().await;
                    let outcome = tokio::task::spawn_blocking(move || auth::process(&k2, &pass, loaded, can_create))
                        .await
                        .unwrap_or_else(|e| Outcome::Error(e.to_string()));
                    let _ = ev_tx.send(Ev::Login(Box::new(LoginDone { conn, key, name, cls, gender, outcome })));
                });
            }),
        );
    }

    fn login_done(&mut self, d: LoginDone) {
        self.login_conns.remove(&d.conn);
        self.login_keys.remove(&d.key);
        let ip = format!("ip:{}", self.conn_ip.get(&d.conn).map(|s| s.as_str()).unwrap_or("?"));
        let now = self.now;
        let data = self.data;
        let online = self.conns.contains_key(&d.conn) && !self.conn_player.contains_key(&d.conn);
        let (s, created) = match d.outcome {
            Outcome::Error(e) => {
                eprintln!("[login] lỗi {}: {e}", d.key);
                return self.login_err(d.conn, "Lỗi máy chủ, vui lòng thử lại sau");
            }
            Outcome::NoChar(msg) => return self.login_err(d.conn, msg),
            Outcome::WrongPass => {
                self.fail_ip.fail(&ip, now);
                self.fail_acc.fail(&d.key, now);
                if self.fail_ip.blocked(&ip, now).is_some() || self.fail_acc.blocked(&d.key, now).is_some() {
                    println!("[login] {} ({ip}) bị khoá tạm vì sai mật khẩu nhiều lần", d.key);
                }
                return self.login_err(d.conn, "Sai mật khẩu");
            }
            Outcome::LoggedIn { save, .. } if !save.acc.is_empty() => {
                return self.login_err(d.conn, "Nhân vật này thuộc một tài khoản — hãy đăng nhập bằng tài khoản");
            }
            Outcome::LoggedIn { save, rehashed } => {
                if rehashed {
                    self.db.save_player(&save); // persist the argon2 hash even if the client left
                }
                self.fail_acc.clear(&d.key);
                (*save, false)
            }
            Outcome::Create { hash } => {
                if !online {
                    return;
                }
                let mut s = PlayerSave {
                    name: d.name.clone(),
                    pass: hash,
                    cls: d.cls.clone(),
                    gender: d.gender.into(),
                    lv: 1,
                    gold: 100,
                    sp: 1,
                    map: data.maps[0].id.clone(),
                    map_ver: crate::mapgen::MAP_VER,
                    x: data.maps[0].spawn.0,
                    y: data.maps[0].spawn.1,
                    hp: 1e9,
                    mp: 1e9,
                    ..Default::default()
                };
                s.equip.insert("weapon".into(), Stack::new("kiem_go", 1));
                s.normalize(data);
                items::add(&mut s.bag, data, "binh_hp", 5, 0);
                self.db.save_player(&s); // register the name right away
                (s, true)
            }
        };
        if !online {
            return;
        }
        if self.names.contains_key(&d.key) {
            return self.login_err(d.conn, "Nhân vật này đang online");
        }
        self.enter_world(d.conn, s, created);
    }

    /// Put a loaded / new character into the world and send welcome.
    pub(crate) fn enter_world(&mut self, conn: u64, mut s: PlayerSave, created: bool) {
        let data = self.data;
        let key = s.name.to_lowercase();
        let name = s.name.clone();
        let cls = s.cls.clone();
        s.normalize(data);
        // ô vũ khí không bao giờ trống (save cũ / lỗi) → trao vũ khí khởi đầu
        if !s.equip.get("weapon").is_some_and(|w| data.items.contains_key(&w.item)) {
            s.equip.insert("weapon".into(), Stack::new("kiem_go", 1));
        }
        // old layout / unknown map / stuck in a wall → town plaza
        let mi = match data.map_idx(&s.map) {
            Some(i) if s.map_ver == crate::mapgen::MAP_VER && !data.maps[i].blocked(s.x, s.y, PLAYER_R) => i,
            _ => {
                s.map_ver = crate::mapgen::MAP_VER;
                s.map = data.maps[0].id.clone();
                s.x = data.maps[0].spawn.0;
                s.y = data.maps[0].spawn.1;
                0
            }
        };
        let Some(tx) = self.conns.get(&conn).cloned() else { return };
        let eid = self.next_eid;
        self.next_eid += 1;
        let ch = self.pick_channel(mi);
        let mut p = Player::new(eid, conn, tx, s);
        p.ch = ch;
        p.portal_cd = self.now + PORTAL_CD_MS;
        if p.s.pk_flag {
            p.pk_ready_at = self.now + self.cfg.pk_on_delay_ms;
        }
        World::restore_cds(&mut p, self.now);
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
        p.send(&json!({"t": "welcome", "ver": crate::VERSION, "id": eid, "defs": data.defs_json, "map": data.map_json[mi], "maps": data.maps_index}));
        let me = self.me_json(p);
        p.send(&me);
        p.send(&self.channels_json(ch));
        let num = self.chans[ch].num + 1;
        p.toast(&format!("Chào mừng {} đến {}! (Kênh {num})", p.s.name, data.maps[mi].name), "info");
        self.players.get_mut(&eid).unwrap().dirty = false;
        let had_proceeds = self.market.earnings.contains_key(&key);
        self.credit_market(eid);
        if had_proceeds {
            // persist gold + cleared proceeds together so a crash can't credit twice
            self.db.save_player(&self.players[&eid].s);
            self.db.save_market(&self.market);
        }
        if self.players.len() <= 20 || self.players.len() % 50 == 0 {
            println!(
                "[login] {} ({}) {} kênh {}{} — online {}",
                name,
                cls,
                data.maps[mi].id,
                num,
                if created { " — nhân vật mới" } else { "" },
                self.players.len()
            );
        }
    }

    pub(crate) fn logout(&mut self, eid: u32) {
        self.sk_scene_logout(eid);
        if let Some(mut p) = self.players.remove(&eid) {
            World::stash_cds(&mut p, self.now);
            self.db.save_player(&p.s);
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
            self.db.save_player(&p.s);
        }
        self.db.save_guilds(&self.guilds);
        self.db.save_market(&self.market);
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
        self.sk_tick(dt);
        if self.tick_n % 20 == 0 {
            self.regen();
            self.pk_tick();
        }
        self.flush_fx();
        if self.tick_n % 2 == 0 {
            self.send_snapshots();
        }
        self.tick_ground();
        self.send_dirty();
        // autosave spread over 30s: each tick saves the players whose eid falls in this tick's slot
        let slot = self.tick_n % 600;
        for p in self.players.values() {
            if p.eid as u64 % 600 == slot {
                self.db.save_player(&p.s);
            }
        }
        if slot == 0 {
            self.db.save_guilds(&self.guilds);
            self.db.save_market(&self.market);
            self.fail_ip.gc(self.now);
            self.fail_acc.gc(self.now);
        }
    }

    fn update_players(&mut self, dt: f32) {
        let now = self.now;
        let data = self.data;
        let mut finished: Vec<(u32, u32)> = vec![];
        let mut gates: Vec<(u32, usize, usize)> = vec![]; // (player, map, portal idx)
        let chans = &self.chans;
        for p in self.players.values_mut() {
            let mi = chans[p.ch].map;
            let map = &data.maps[mi];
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
                let spd = 200.0 * (1.0 + (p.st.spd + p.mount_spd) / 100.0) * p.spd_mul;
                // authoritative collision against walls / deco footprints / NPCs / water, sliding along obstacles
                let l = (dx * dx + dy * dy).sqrt().max(1e-6);
                let (nx, ny, _) = crate::nav::slide(p.s.x, p.s.y, dx / l, dy / l, spd * dt * l.min(1.0), &|x, y| map.blocked(x, y, PLAYER_R), &|x, y| map.col.round_at(x, y, PLAYER_R));
                p.s.x = nx;
                p.s.y = ny;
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
            if !p.dead && now >= p.portal_cd {
                if let Some(pi) = map.portal_at(p.s.x, p.s.y) {
                    gates.push((p.eid, mi, pi));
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
        for (eid, mi, pi) in gates {
            let pt = &data.maps[mi].portals[pi];
            if let Some(p) = self.players.get_mut(&eid) {
                let need_q = pt.need_quest.as_ref().filter(|q| !p.s.quests_done.contains(*q));
                if p.s.lv < pt.min_lv || need_q.is_some() {
                    p.portal_cd = now + 3000;
                    p.toast(&format!("{} chưa mở (cần cấp {})", pt.label, pt.min_lv), "bad");
                    continue;
                }
            }
            if let Some(to) = data.map_idx(&pt.to) {
                self.transfer(eid, to, pt.to_pos.0, pt.to_pos.1);
            }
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
            for (n, d) in c.nodes.iter_mut().zip(data.maps[c.map].nodes.iter()) {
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
                let mut stv = json!({
                    "id": p.eid, "k": "p", "n": p.s.name, "lv": p.s.lv, "c": p.s.cls, "s": p.s.gender,
                    "m": mount, "g": p.guild, "pk": p.pk_active(now), "red": p.pk_red(),
                });
                // visible gear (gear.rs) — only when wearing new gear; a change re-sends `ent`
                let gear = crate::gear::look(self.data, &p.s);
                if !gear.is_null() {
                    stv["gear"] = gear;
                }
                // danh hiệu "Anh Hùng Tam Quốc" (xong nhiệm vụ cuối GĐ2)
                if p.s.quests_done.iter().any(|q| q == "q7_12") {
                    stv["ttl"] = json!(true);
                }
                let st = stv.to_string();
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
                    self.ngrids[ch.map].query(px, py, AOI, &mut ids);
                    for i in ids.iter() {
                        let nd = &self.data.maps[ch.map].nodes[*i as usize];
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
            "buffs": buffs, "dead": p.dead, "gathering": gathering, "pk": p.pk_json(now),
            "x": p.s.x.round(), "y": p.s.y.round(), "ch": self.chans[p.ch].num + 1, "map": p.s.map,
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
            "skills": p.s.skills, "cds": cds, "skill_bar": self.skill_bar_json(p), "bag": bag, "equip": equip, "riding": p.riding,
            "storage": storage, "auto_loot": !p.s.no_auto_loot,
            "quests": {"active": active, "done": p.s.quests_done},
            "codex": p.s.codex,
            "guild": p.guild, "buffs": buffs, "dead": p.dead, "gathering": gathering, "pk": p.pk_json(now),
            "x": p.s.x.round(), "y": p.s.y.round(), "ch": self.chans[p.ch].num + 1, "map": p.s.map,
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
        self.data.npcs.iter().any(|n| {
            n.services.iter().any(|s| s == service) && n.map == p.s.map && dist(n.x, n.y, p.s.x, p.s.y) <= NPC_RANGE
        })
    }

    pub fn near_npc(&self, p: &Player, npc: &str) -> bool {
        // một NPC (Sử Ký) có thể đứng ở nhiều map: xét mọi bản có cùng mã
        self.data.npcs.iter().any(|n| n.id == npc && n.map == p.s.map && dist(n.x, n.y, p.s.x, p.s.y) <= NPC_RANGE)
    }
}
