//! Guilds (bang phái), market (chợ giao dịch) and chat.

use crate::data::{GUILD_CREATE_GOLD, GUILD_CREATE_LV, GUILD_EXP, GUILD_MAX_LV, MARKET_TAX_PCT};
use crate::items;
use crate::player::{Stack, BAG_SIZE};
use crate::world::{vs, vu, World};
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::collections::HashMap;

const MAX_LISTINGS: usize = 10;
const MAX_APPLICANTS: usize = 20;

#[derive(Serialize, Deserialize, Clone, Debug, Default)]
#[serde(default)]
pub struct Member {
    pub name: String,
    pub rank: String,
    pub contrib: u64,
    pub lv: u32,
}

#[derive(Serialize, Deserialize, Clone, Debug, Default)]
#[serde(default)]
pub struct Guild {
    pub name: String,
    pub leader: String,
    pub lv: u32,
    pub exp: u64,
    pub notice: String,
    pub members: Vec<Member>,
    pub applicants: Vec<String>,
}

impl Guild {
    fn max_members(&self) -> usize {
        10 + 5 * self.lv as usize
    }
    fn member(&self, name: &str) -> Option<&Member> {
        let k = name.to_lowercase();
        self.members.iter().find(|m| m.name.to_lowercase() == k)
    }
}

#[derive(Serialize, Deserialize, Clone, Debug, Default)]
#[serde(default)]
pub struct GuildsFile {
    pub guilds: Vec<Guild>,
}

#[derive(Serialize, Deserialize, Clone, Debug)]
pub struct Listing {
    pub id: u64,
    pub seller: String,
    pub item: Stack,
    pub price: u64,
    #[serde(default)]
    pub created: u64,
}

#[derive(Serialize, Deserialize, Clone, Debug, Default)]
#[serde(default)]
pub struct MarketState {
    pub next_id: u64,
    pub listings: Vec<Listing>,
    /// Proceeds for offline sellers, keyed by lowercase name.
    pub earnings: HashMap<String, u64>,
}

fn unix_secs() -> u64 {
    std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_secs()).unwrap_or(0)
}

fn listing_json(l: &Listing) -> Value {
    json!({"id": l.id, "seller": l.seller, "item": l.item.to_json(), "price": l.price})
}

impl World {
    // ------------------------------------------------------------ guild helpers

    fn guild_idx_of_player(&self, name: &str) -> Option<usize> {
        self.guilds.iter().position(|g| g.member(name).is_some())
    }

    fn guild_idx_by_name(&self, gname: &str) -> Option<usize> {
        let k = gname.to_lowercase();
        self.guilds.iter().position(|g| g.name.to_lowercase() == k)
    }

    fn guild_info_json(&self, gi: usize) -> Value {
        let g = &self.guilds[gi];
        let members: Vec<Value> = g
            .members
            .iter()
            .map(|m| {
                let online = self.player_by_name(&m.name);
                let lv = online.map(|e| self.players[&e].s.lv).unwrap_or(m.lv);
                json!({"name": m.name, "rank": m.rank, "contrib": m.contrib, "online": online.is_some(), "lv": lv})
            })
            .collect();
        let exp_next = if g.lv >= GUILD_MAX_LV { 0 } else { GUILD_EXP[g.lv as usize] };
        json!({
            "name": g.name, "leader": g.leader, "lv": g.lv, "exp": g.exp, "exp_next": exp_next,
            "notice": g.notice, "members": members, "applicants": g.applicants,
        })
    }

    fn send_guild_info_to(&self, eid: u32) {
        let Some(p) = self.players.get(&eid) else { return };
        let info = match self.guild_idx_of_player(&p.s.name) {
            Some(gi) => self.guild_info_json(gi),
            None => Value::Null,
        };
        p.send(&json!({"t": "guild_info", "info": info}));
    }

    /// Refresh stats/guild tag of every online member and push them guild_info.
    pub fn broadcast_guild_info(&mut self, gname: &str) {
        let Some(gi) = self.guild_idx_by_name(gname) else { return };
        let names: Vec<String> = self.guilds[gi].members.iter().map(|m| m.name.clone()).collect();
        for n in names {
            if let Some(eid) = self.player_by_name(&n) {
                self.refresh_guild_of(eid);
                self.send_guild_info_to(eid);
            }
        }
    }

    fn sync_member_lv(&mut self, eid: u32) {
        let Some(p) = self.players.get(&eid) else { return };
        let (name, lv) = (p.s.name.to_lowercase(), p.s.lv);
        for g in self.guilds.iter_mut() {
            for m in g.members.iter_mut() {
                if m.name.to_lowercase() == name {
                    m.lv = lv;
                }
            }
        }
    }

    fn actor_rank(&self, eid: u32) -> Option<(usize, String, String)> {
        let p = self.players.get(&eid)?;
        let gi = self.guild_idx_of_player(&p.s.name)?;
        let rank = self.guilds[gi].member(&p.s.name)?.rank.clone();
        Some((gi, rank, p.s.name.clone()))
    }

    fn toast_to(&self, eid: u32, msg: &str, kind: &str) {
        if let Some(p) = self.players.get(&eid) {
            p.toast(msg, kind);
        }
    }

    // ------------------------------------------------------------ guild actions

    pub fn guild_create(&mut self, eid: u32, v: &Value) {
        let gname = vs(v, "name").trim().to_string();
        let Some(p) = self.players.get(&eid) else { return };
        if !self.near_service(p, "guild") {
            return p.toast("Hãy đến gặp Quan bang hội", "info");
        }
        if self.guild_idx_of_player(&p.s.name).is_some() {
            return p.toast("Bạn đã có bang", "bad");
        }
        if p.s.lv < GUILD_CREATE_LV {
            return p.toast(&format!("Cần đạt cấp {GUILD_CREATE_LV} để lập bang"), "bad");
        }
        if p.s.gold < GUILD_CREATE_GOLD {
            return p.toast(&format!("Cần {GUILD_CREATE_GOLD} vàng để lập bang"), "bad");
        }
        let n = gname.chars().count();
        if !(2..=16).contains(&n) || !gname.chars().all(|c| c.is_alphanumeric() || c == ' ' || c == '_') {
            return p.toast("Tên bang dài 2–16 ký tự, chỉ gồm chữ, số, khoảng trắng", "bad");
        }
        if self.guild_idx_by_name(&gname).is_some() {
            return p.toast("Tên bang đã tồn tại", "bad");
        }
        let (name, lv) = (p.s.name.clone(), p.s.lv);
        let p = self.players.get_mut(&eid).unwrap();
        p.s.gold -= GUILD_CREATE_GOLD;
        p.dirty = true;
        let key = name.to_lowercase();
        for g in self.guilds.iter_mut() {
            g.applicants.retain(|a| a.to_lowercase() != key);
        }
        self.guilds.push(Guild {
            name: gname.clone(),
            leader: name.clone(),
            lv: 1,
            exp: 0,
            notice: "Một cây làm chẳng nên non, ba cây chụm lại nên hòn núi cao.".into(),
            members: vec![Member { name, rank: "leader".into(), contrib: 0, lv }],
            applicants: vec![],
        });
        self.toast_to(eid, &format!("Lập bang {gname} thành công!"), "good");
        self.broadcast_guild_info(&gname);
    }

    pub fn guild_apply(&mut self, eid: u32, v: &Value) {
        let gname = vs(v, "name").trim().to_string();
        let Some(p) = self.players.get(&eid) else { return };
        if self.guild_idx_of_player(&p.s.name).is_some() {
            return p.toast("Bạn đã có bang", "bad");
        }
        let Some(gi) = self.guild_idx_by_name(&gname) else { return p.toast("Không tìm thấy bang", "bad") };
        let name = p.s.name.clone();
        let g = &mut self.guilds[gi];
        if g.applicants.iter().any(|a| a.to_lowercase() == name.to_lowercase()) {
            return self.toast_to(eid, "Đã gửi đơn xin vào bang này rồi", "info");
        }
        if g.applicants.len() >= MAX_APPLICANTS {
            return self.toast_to(eid, "Bang đang có quá nhiều đơn xin", "bad");
        }
        g.applicants.push(name.clone());
        let gname = g.name.clone();
        let officers: Vec<String> =
            g.members.iter().filter(|m| m.rank != "member").map(|m| m.name.clone()).collect();
        self.toast_to(eid, &format!("Đã gửi đơn xin vào bang {gname}"), "good");
        for o in officers {
            if let Some(e) = self.player_by_name(&o) {
                self.toast_to(e, &format!("{name} xin gia nhập bang"), "info");
                self.send_guild_info_to(e);
            }
        }
    }

    pub fn guild_accept(&mut self, eid: u32, v: &Value, accept: bool) {
        let who = vs(v, "name").trim().to_string();
        let Some((gi, rank, _)) = self.actor_rank(eid) else { return };
        if rank == "member" {
            return self.toast_to(eid, "Chỉ bang chủ hoặc phó bang được duyệt", "bad");
        }
        let key = who.to_lowercase();
        let g = &mut self.guilds[gi];
        let Some(pos) = g.applicants.iter().position(|a| a.to_lowercase() == key) else { return };
        let applicant = g.applicants.remove(pos);
        let gname = g.name.clone();
        if accept {
            if self.guild_idx_of_player(&applicant).is_some() {
                self.toast_to(eid, "Người này đã vào bang khác", "bad");
                return self.broadcast_guild_info(&gname);
            }
            if self.guilds[gi].members.len() >= self.guilds[gi].max_members() {
                self.guilds[gi].applicants.insert(pos, applicant);
                return self.toast_to(eid, "Bang đã đủ thành viên", "bad");
            }
            let app_eid = self.player_by_name(&applicant);
            let lv = app_eid.map(|e| self.players[&e].s.lv).unwrap_or(1);
            self.guilds[gi].members.push(Member { name: applicant.clone(), rank: "member".into(), contrib: 0, lv });
            for g in self.guilds.iter_mut() {
                g.applicants.retain(|a| a.to_lowercase() != key);
            }
            if let Some(e) = app_eid {
                self.toast_to(e, &format!("Bạn đã gia nhập bang {gname}!"), "good");
            }
        } else if let Some(e) = self.player_by_name(&applicant) {
            self.toast_to(e, &format!("Bang {gname} đã từ chối đơn của bạn"), "bad");
        }
        self.broadcast_guild_info(&gname);
    }

    pub fn guild_leave(&mut self, eid: u32) {
        let Some((gi, rank, name)) = self.actor_rank(eid) else { return };
        let gname = self.guilds[gi].name.clone();
        let key = name.to_lowercase();
        let g = &mut self.guilds[gi];
        g.members.retain(|m| m.name.to_lowercase() != key);
        if g.members.is_empty() {
            self.guilds.remove(gi);
            self.toast_to(eid, &format!("Bang {gname} đã giải tán"), "info");
        } else {
            if rank == "leader" {
                let best = g.members.iter_mut().max_by_key(|m| m.contrib).unwrap();
                best.rank = "leader".into();
                g.leader = best.name.clone();
            }
            self.toast_to(eid, &format!("Đã rời bang {gname}"), "info");
            self.broadcast_guild_info(&gname);
        }
        self.refresh_guild_of(eid);
        self.send_guild_info_to(eid);
    }

    pub fn guild_kick(&mut self, eid: u32, v: &Value) {
        let who = vs(v, "name").trim().to_lowercase();
        let Some((gi, rank, name)) = self.actor_rank(eid) else { return };
        if who == name.to_lowercase() {
            return;
        }
        let g = &mut self.guilds[gi];
        let Some(target) = g.members.iter().find(|m| m.name.to_lowercase() == who).cloned() else { return };
        let allowed = rank == "leader" || (rank == "officer" && target.rank == "member");
        if !allowed {
            return self.toast_to(eid, "Không đủ quyền", "bad");
        }
        g.members.retain(|m| m.name.to_lowercase() != who);
        let gname = g.name.clone();
        if let Some(e) = self.player_by_name(&target.name) {
            self.toast_to(e, &format!("Bạn đã bị mời ra khỏi bang {gname}"), "bad");
            self.refresh_guild_of(e);
            self.send_guild_info_to(e);
        }
        self.broadcast_guild_info(&gname);
    }

    pub fn guild_promote(&mut self, eid: u32, v: &Value) {
        let who = vs(v, "name").trim().to_lowercase();
        let Some((gi, rank, _)) = self.actor_rank(eid) else { return };
        if rank != "leader" {
            return self.toast_to(eid, "Chỉ bang chủ được phong chức", "bad");
        }
        let g = &mut self.guilds[gi];
        let Some(m) = g.members.iter_mut().find(|m| m.name.to_lowercase() == who) else { return };
        if m.rank == "leader" {
            return;
        }
        m.rank = if m.rank == "officer" { "member".into() } else { "officer".into() };
        let gname = g.name.clone();
        self.broadcast_guild_info(&gname);
    }

    pub fn guild_donate(&mut self, eid: u32, v: &Value) {
        let gold = vu(v, "gold").unwrap_or(0);
        let Some((gi, _, name)) = self.actor_rank(eid) else { return };
        if gold == 0 {
            return;
        }
        let p = self.players.get_mut(&eid).unwrap();
        if p.s.gold < gold {
            return p.toast("Không đủ vàng", "bad");
        }
        p.s.gold -= gold;
        p.dirty = true;
        let g = &mut self.guilds[gi];
        g.exp += gold;
        if let Some(m) = g.members.iter_mut().find(|m| m.name == name) {
            m.contrib += gold;
        }
        let mut up = false;
        while g.lv < GUILD_MAX_LV && g.exp >= GUILD_EXP[g.lv as usize] {
            g.lv += 1;
            up = true;
        }
        let (gname, glv) = (g.name.clone(), g.lv);
        self.toast_to(eid, &format!("Đã góp {gold} vàng cho bang"), "good");
        if up {
            let msg = format!("Bang {gname} lên cấp {glv}! Công và thủ +{}%", glv * 2);
            let members: Vec<String> = self.guilds[gi].members.iter().map(|m| m.name.clone()).collect();
            for m in members {
                if let Some(e) = self.player_by_name(&m) {
                    self.toast_to(e, &msg, "good");
                }
            }
        }
        self.broadcast_guild_info(&gname);
    }

    pub fn guild_query(&mut self, eid: u32) {
        self.sync_member_lv(eid);
        self.send_guild_info_to(eid);
        let list: Vec<Value> = self
            .guilds
            .iter()
            .map(|g| json!({"name": g.name, "lv": g.lv, "members": g.members.len(), "leader": g.leader}))
            .collect();
        if let Some(p) = self.players.get(&eid) {
            p.send(&json!({"t": "guild_list", "list": list}));
        }
    }

    // ------------------------------------------------------------ chat

    pub fn chat(&mut self, eid: u32, v: &Value) {
        let ch = vs(v, "ch");
        let text: String = vs(v, "text").trim().chars().take(120).collect();
        if text.is_empty() {
            return;
        }
        if text.starts_with('/') && std::env::var("TEST_CHEATS").map(|v| v == "1").unwrap_or(false) {
            return self.test_cheat(eid, &text);
        }
        // pm: resolve the recipient first (case-insensitive, any map/channel) so a typo doesn't burn the cooldown
        let pm_to = if ch == "pm" {
            let Some(p) = self.players.get(&eid) else { return };
            match self.player_by_name(vs(v, "to").trim()) {
                None => return p.toast("Người chơi không trực tuyến", "info"),
                Some(t) if t == eid => return p.toast("Không thể nhắn riêng cho chính mình", "info"),
                Some(t) => Some(t),
            }
        } else {
            None
        };
        let now = self.now;
        let Some(p) = self.players.get_mut(&eid) else { return };
        if now < p.last_chat + crate::world::CHAT_CD_MS {
            return p.toast("Nói chậm thôi!", "info");
        }
        p.last_chat = now;
        let p = &self.players[&eid];
        let from = p.s.name.clone();
        match ch {
            "world" => {
                let msg = json!({"t": "chat", "ch": "world", "from": from, "eid": eid, "text": text}).to_string();
                for p in self.players.values() {
                    p.send_str(msg.clone());
                }
            }
            "guild" => {
                let Some(gi) = self.guild_idx_of_player(&from) else {
                    return p.toast("Bạn chưa có bang", "info");
                };
                let msg = json!({"t": "chat", "ch": "guild", "from": from, "text": text});
                for m in &self.guilds[gi].members {
                    if let Some(e) = self.player_by_name(&m.name) {
                        self.players[&e].send(&msg);
                    }
                }
            }
            "near" => {
                // same instance (map + channel), within AOI of the speaker
                let (c, x, y) = (p.ch, p.s.x, p.s.y);
                let msg = json!({"t": "chat", "ch": "near", "from": from, "eid": eid, "text": text}).to_string();
                for q in self.players.values() {
                    let (dx, dy) = (q.s.x - x, q.s.y - y);
                    if q.ch == c && dx * dx + dy * dy <= crate::world::AOI * crate::world::AOI {
                        q.send_str(msg.clone());
                    }
                }
            }
            "pm" => {
                let Some(t) = pm_to else { return };
                let Some(q) = self.players.get(&t) else { return };
                let msg = json!({"t": "chat", "ch": "pm", "from": from, "to": q.s.name, "text": text});
                q.send(&msg);
                p.send(&msg);
            }
            _ => {}
        }
    }

    /// Test-only chat commands, enabled only when the server runs with `TEST_CHEATS=1` (default off; never in production).
    /// `/tp <map> <x> <y> [name]`, `/mount <item|off> [name]`, `/lv <n> [name]`, `/gear <lv> [b] [name]`, `/exp <n> [name]`, `/fx <skill> [name]` (fx at the player), `/scene <quest> [name]` (vào bản sao cảnh).
    fn test_cheat(&mut self, eid: u32, text: &str) {
        let data = self.data;
        let a: Vec<&str> = text.split_whitespace().collect();
        let target = |w: &World, i: usize| a.get(i).and_then(|n| w.player_by_name(n)).unwrap_or(eid);
        match a[0] {
            "/tp" if a.len() >= 4 => {
                let (Some(mi), Ok(x), Ok(y)) = (data.map_idx(a[1]), a[2].parse::<f32>(), a[3].parse::<f32>()) else { return };
                let t = target(self, 4);
                self.transfer(t, mi, x, y);
            }
            "/mount" if a.len() >= 2 => {
                let t = target(self, 2);
                let Some(p) = self.players.get_mut(&t) else { return };
                if a[1] == "off" {
                    p.riding = false;
                } else if data.items.contains_key(a[1]) {
                    p.s.equip.insert("mount".into(), Stack::new(a[1], 1));
                    p.riding = true;
                }
                p.recalc(data);
                p.dirty = true;
            }
            "/lv" if a.len() >= 2 => {
                let n: u32 = a[1].parse().unwrap_or(1);
                let t = target(self, 2);
                for _ in 0..200 {
                    let Some(p) = self.players.get(&t) else { return };
                    if p.s.lv as u32 >= n {
                        break;
                    }
                    // exactly one level at a time → lands on level n with 0 exp
                    let need = data.exp_table.get(p.s.lv as usize).copied().unwrap_or(0).saturating_sub(p.s.exp).max(1);
                    self.give_exp(t, need);
                }
            }
            "/gear" if a.len() >= 2 => {
                // `/gear <lv> [b] [name]`: equip a full generated set (weapon type B with `b`), ignoring level/class checks
                let lv: u32 = a[1].parse().unwrap_or(10);
                let b = a.get(2) == Some(&"b");
                let t = target(self, if b { 3 } else { 2 });
                let Some(p) = self.players.get_mut(&t) else { return };
                for (slot, id) in crate::gear::full_set(&p.s.cls, lv, b) {
                    if data.items.contains_key(&id) {
                        p.s.equip.insert(slot.into(), Stack::new(&id, 1));
                    }
                }
                p.recalc(data);
            }
            "/exp" if a.len() >= 2 => {
                let n: u64 = a[1].parse().unwrap_or(0);
                let t = target(self, 2);
                self.give_exp(t, n);
            }
            "/scene" if a.len() >= 2 => {
                // `/scene <nhiệm vụ> [name]`: nhận nhiệm vụ cảnh (bỏ qua điều kiện), tới map của nó rồi vào bản sao
                let Some(def) = data.quests.get(a[1]) else { return };
                let Some(mi) = data.map_idx(&def.map) else { return };
                let t = target(self, 2);
                let (x, y) = data.maps[mi].spawn;
                self.transfer(t, mi, x, y);
                let Some(p) = self.players.get_mut(&t) else { return };
                if !p.s.quests_active.iter().any(|q| q.id == def.id) {
                    p.s.quests_active.push(crate::player::QuestProg { id: def.id.clone(), prog: 0 });
                    p.dirty = true;
                }
                self.sk_scene_enter(t, a[1], true);
            }
            "/fx" if a.len() >= 2 => {
                let t = target(self, 2);
                let Some(p) = self.players.get(&t) else { return };
                let (c, x, y) = (p.ch, p.s.x, p.s.y);
                self.push_fx(c, x, y, json!({"t": "fx", "k": "skill", "src": t, "skill": a[1], "x": x.round(), "y": y.round(), "tid": null}));
            }
            _ => {}
        }
    }

    // ------------------------------------------------------------ market

    fn market_json(&self, eid: u32, kind: &str, q: &str) -> Value {
        let data = self.data;
        let me = self.players.get(&eid).map(|p| p.s.name.to_lowercase()).unwrap_or_default();
        let q = q.to_lowercase();
        let listings: Vec<Value> = self
            .market
            .listings
            .iter()
            .rev()
            .filter(|l| {
                let Some(d) = data.items.get(&l.item.item) else { return false };
                (kind.is_empty() || d.kind == kind) && (q.is_empty() || d.name.to_lowercase().contains(&q))
            })
            .take(100)
            .map(listing_json)
            .collect();
        let mine: Vec<Value> =
            self.market.listings.iter().filter(|l| l.seller.to_lowercase() == me).map(listing_json).collect();
        json!({"t": "market", "listings": listings, "mine": mine})
    }

    fn send_market(&self, eid: u32) {
        if let Some(p) = self.players.get(&eid) {
            p.send(&self.market_json(eid, "", ""));
        }
    }

    pub fn market_query(&mut self, eid: u32, v: &Value) {
        if let Some(p) = self.players.get(&eid) {
            p.send(&self.market_json(eid, vs(v, "kind"), vs(v, "q")));
        }
    }

    pub fn market_list(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let Some(slot) = vu(v, "slot").map(|s| s as usize) else { return };
        let qty = vu(v, "qty").unwrap_or(0) as u32;
        let price = vu(v, "price").unwrap_or(0);
        let Some(p) = self.players.get(&eid) else { return };
        if !self.near_service(p, "market") {
            return p.toast("Hãy đến gặp Thương nhân", "info");
        }
        if !(1..=99_999_999).contains(&price) {
            return p.toast("Giá không hợp lệ", "bad");
        }
        let key = p.s.name.to_lowercase();
        if self.market.listings.iter().filter(|l| l.seller.to_lowercase() == key).count() >= MAX_LISTINGS {
            return p.toast(&format!("Tối đa {MAX_LISTINGS} món đang bán"), "bad");
        }
        if slot >= BAG_SIZE {
            return p.toast("Ô túi không hợp lệ", "bad");
        }
        let Some(Some(st)) = p.s.bag.get(slot) else { return p.toast("Ô túi trống — chọn lại vật phẩm", "bad") };
        if data.items.get(&st.item).map(|d| d.kind == "quest").unwrap_or(true) {
            return p.toast("Không thể bán vật phẩm này", "bad");
        }
        let p = self.players.get_mut(&eid).unwrap();
        let Some(item) = items::take_slot(&mut p.s.bag, slot, qty) else { return p.toast("Số lượng không hợp lệ", "bad") };
        p.dirty = true;
        let seller = p.s.name.clone();
        self.market.next_id += 1;
        let id = self.market.next_id;
        self.market.listings.push(Listing { id, seller, item, price, created: unix_secs() });
        self.toast_to(eid, "Đã đăng bán lên chợ", "good");
        self.send_market(eid);
    }

    pub fn market_buy(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let Some(id) = vu(v, "id") else { return };
        let Some(p) = self.players.get(&eid) else { return };
        if !self.near_service(p, "market") {
            return p.toast("Hãy đến gặp Thương nhân", "info");
        }
        let Some(li) = self.market.listings.iter().position(|l| l.id == id) else {
            p.toast("Món hàng đã được bán", "bad");
            return self.send_market(eid);
        };
        let l = self.market.listings[li].clone();
        if l.seller.to_lowercase() == p.s.name.to_lowercase() {
            return p.toast("Không thể mua hàng của chính mình", "bad");
        }
        let p = self.players.get_mut(&eid).unwrap();
        if p.s.gold < l.price {
            return p.toast("Không đủ vàng", "bad");
        }
        if !(items::add_stack(&mut p.s.bag.clone(), data, &l.item) == 0 && items::add_stack(&mut p.s.bag, data, &l.item) == 0) {
            return p.toast("Túi đồ đã đầy", "bad");
        }
        p.s.gold -= l.price;
        p.dirty = true;
        self.market.listings.remove(li);
        let proceeds = l.price - l.price * MARKET_TAX_PCT / 100;
        let name = data.items.get(&l.item.item).map(|d| d.name.clone()).unwrap_or_default();
        self.toast_to(eid, &format!("Đã mua {} x{}", name, l.item.qty), "good");
        match self.player_by_name(&l.seller) {
            Some(s) => {
                let sp = self.players.get_mut(&s).unwrap();
                sp.s.gold += proceeds;
                sp.dirty = true;
                sp.toast(&format!("{} x{} đã bán được, nhận {} vàng (thuế {}%)", name, l.item.qty, proceeds, MARKET_TAX_PCT), "good");
            }
            None => {
                *self.market.earnings.entry(l.seller.to_lowercase()).or_insert(0) += proceeds;
            }
        }
        self.send_market(eid);
    }

    pub fn market_cancel(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let Some(id) = vu(v, "id") else { return };
        let Some(p) = self.players.get(&eid) else { return };
        let key = p.s.name.to_lowercase();
        let Some(li) = self.market.listings.iter().position(|l| l.id == id && l.seller.to_lowercase() == key) else {
            return;
        };
        let l = self.market.listings[li].clone();
        let p = self.players.get_mut(&eid).unwrap();
        if !(items::add_stack(&mut p.s.bag.clone(), data, &l.item) == 0 && items::add_stack(&mut p.s.bag, data, &l.item) == 0) {
            return p.toast("Túi đồ đã đầy", "bad");
        }
        p.dirty = true;
        self.market.listings.remove(li);
        self.toast_to(eid, "Đã huỷ đăng bán", "info");
        self.send_market(eid);
    }

    /// Credit offline market proceeds on login.
    pub fn credit_market(&mut self, eid: u32) {
        let Some(p) = self.players.get_mut(&eid) else { return };
        if let Some(g) = self.market.earnings.remove(&p.s.name.to_lowercase()) {
            p.s.gold += g;
            p.dirty = true;
            p.toast(&format!("Nhận {g} vàng từ hàng bán trên chợ khi bạn vắng mặt"), "good");
        }
    }
}
