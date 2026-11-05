//! World state, connection/login handling, main tick, snapshots and `me` updates.

use crate::combat::Monster;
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
use std::time::Instant;

pub const TICK_MS: u64 = 50;
pub const AOI: f32 = 1100.0;
pub const FX_RANGE: f32 = 1300.0;
pub const NPC_RANGE: f32 = 160.0;
pub const PLAYER_R: f32 = 14.0;
pub const MON_BASE: u32 = 1_000_000;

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
    pub monsters: Vec<Monster>,
    pub nodes: Vec<NodeState>,
    pub guilds: Vec<Guild>,
    pub market: MarketState,
    pub next_eid: u32,
    pub now: u64,
    start: Instant,
    tick_n: u64,
    pub rng: StdRng,
    pub fx: Vec<(f32, f32, Value)>,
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
        let mut w = World {
            data,
            data_dir,
            conns: HashMap::new(),
            conn_player: HashMap::new(),
            players: HashMap::new(),
            monsters: vec![],
            nodes: data
                .map
                .nodes
                .iter()
                .map(|n| NodeState { charges: data.node_kinds[&n.kind].charges, respawn_at: 0 })
                .collect(),
            guilds: gf.guilds,
            market,
            next_eid: 1,
            now: 0,
            start: Instant::now(),
            tick_n: 0,
            rng: StdRng::from_entropy(),
            fx: vec![],
        };
        w.spawn_monsters();
        println!(
            "[world] map {} — {} quái, {} điểm khai thác, {} bang, {} tin chợ",
            data.map.name,
            w.monsters.len(),
            w.nodes.len(),
            w.guilds.len(),
            w.market.listings.len()
        );
        w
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
        if self.players.values().any(|p| p.s.name.to_lowercase() == key) {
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
        if data.map.blocked(s.x, s.y, PLAYER_R) {
            s.x = data.map.spawn.0;
            s.y = data.map.spawn.1;
        }
        let Some(tx) = self.conns.get(&conn).cloned() else { return };
        let eid = self.next_eid;
        self.next_eid += 1;
        let mut p = Player::new(eid, conn, tx, s);
        if p.s.hp <= 0.0 {
            p.s.hp = 1.0;
        }
        self.conn_player.insert(conn, eid);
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
        p.toast(&format!("Chào mừng {} đến Trác Quận!", p.s.name), "info");
        self.players.get_mut(&eid).unwrap().dirty = false;
        self.credit_market(eid);
        println!("[login] {} ({}){}", name, cls, if created { " — nhân vật mới" } else { "" });
    }

    fn logout(&mut self, eid: u32) {
        if let Some(p) = self.players.remove(&eid) {
            save::save_player(&self.data_dir, &p.s);
            println!("[logout] {}", p.s.name);
            for m in self.monsters.iter_mut() {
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
        if self.tick_n % 600 == 0 {
            self.save_all();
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
                    p.dirty = true;
                }
            }
            if let Some(g) = &p.gathering {
                if now >= g.end {
                    finished.push((p.eid, g.node));
                    p.gathering = None;
                    p.dirty = true;
                }
            }
        }
        for (eid, node) in finished {
            self.finish_gather(eid, node);
        }
    }

    fn update_nodes(&mut self) {
        let now = self.now;
        let data = self.data;
        for (n, d) in self.nodes.iter_mut().zip(data.map.nodes.iter()) {
            if n.charges == 0 && now >= n.respawn_at {
                n.charges = data.node_kinds[&d.kind].charges;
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
                p.dirty = true;
            }
        }
    }

    fn flush_fx(&mut self) {
        if self.fx.is_empty() {
            return;
        }
        let fx = std::mem::take(&mut self.fx);
        for p in self.players.values() {
            for (x, y, v) in &fx {
                if dist(*x, *y, p.s.x, p.s.y) <= FX_RANGE {
                    p.send(v);
                }
            }
        }
    }

    pub fn push_fx(&mut self, x: f32, y: f32, v: Value) {
        self.fx.push((x, y, v));
    }

    fn send_snapshots(&self) {
        let now = self.now;
        let mut ents: Vec<(f32, f32, Value)> = Vec::with_capacity(self.players.len() + self.monsters.len());
        for p in self.players.values() {
            let mount = if p.riding { p.s.equip.get("mount").map(|m| m.item.clone()) } else { None };
            ents.push((
                p.s.x,
                p.s.y,
                json!({
                    "id": p.eid, "k": "p", "x": r1(p.s.x), "y": r1(p.s.y),
                    "hp": p.s.hp.round() as i64, "mhp": p.st.hp.round() as i64,
                    "a": p.anim_now(now), "f": p.facing, "d": p.dir,
                    "n": p.s.name, "lv": p.s.lv, "c": p.s.cls, "s": p.s.gender, "m": mount, "g": p.guild,
                }),
            ));
        }
        for m in &self.monsters {
            if m.dead && now >= m.died_at + 1500 {
                continue;
            }
            ents.push((
                m.x,
                m.y,
                json!({
                    "id": m.eid, "k": "m", "x": r1(m.x), "y": r1(m.y),
                    "hp": m.hp.max(0.0).round() as i64, "mhp": m.def.hp as i64,
                    "a": m.anim_now(now), "f": m.facing, "d": m.dir,
                    "n": m.def.name, "lv": m.def.lv, "mt": m.def.id,
                }),
            ));
        }
        for p in self.players.values() {
            let e: Vec<&Value> =
                ents.iter().filter(|(x, y, _)| dist(*x, *y, p.s.x, p.s.y) <= AOI).map(|(_, _, v)| v).collect();
            let nodes: Vec<Value> = self
                .data
                .map
                .nodes
                .iter()
                .zip(self.nodes.iter())
                .filter(|(d, _)| dist(d.x, d.y, p.s.x, p.s.y) <= AOI)
                .map(|(d, s)| json!([d.id, if s.charges > 0 { 1 } else { 0 }]))
                .collect();
            p.send(&json!({"t": "snap", "ts": now, "e": e, "nodes": nodes}));
        }
    }

    fn send_dirty(&mut self) {
        let dirty: Vec<u32> = self.players.values().filter(|p| p.dirty).map(|p| p.eid).collect();
        for eid in dirty {
            let me = self.me_json(&self.players[&eid]);
            let p = self.players.get_mut(&eid).unwrap();
            p.send(&me);
            p.dirty = false;
        }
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
            "x": r1(p.s.x), "y": r1(p.s.y),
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
        self.players.values().find(|p| p.s.name.to_lowercase() == key).map(|p| p.eid)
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

pub fn r1(v: f32) -> f32 {
    (v * 10.0).round() / 10.0
}
