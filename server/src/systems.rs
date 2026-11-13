//! Player-facing systems: items/equipment, mount, respawn, gathering, NPC, quests,
//! shop, forge (craft + enhance), skill points, storage.

use crate::data::{ENH_GOLD, ENH_HIGH_FROM, ENH_MAX, ENH_RATES, ENH_STONE, ENH_STONE_HIGH};
use crate::items;
use crate::player::{Gathering, Player, QuestProg, BAG_SIZE, STORAGE_SIZE};
use crate::world::{dist, vs, vu, World};
use rand::Rng;
use serde_json::{json, Value};

const GATHER_RANGE: f32 = 80.0;
const GATHER_MS: u64 = 2000;
/// Mỗi lúc chỉ làm một nhiệm vụ: xong (trả) hoặc hủy mới nhận cái khác.
const MAX_ACTIVE_QUESTS: usize = 1;
/// Hồi bình máu (ms): thường / khi đang PK (pvp_until). Bình nội lực.
pub const POT_HP_CD: u64 = 2_000;
pub const POT_HP_CD_PVP: u64 = 6_000;
pub const POT_MP_CD: u64 = 2_000;

impl World {
    // ------------------------------------------------------------ items

    pub fn use_item(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let Some(slot) = vu(v, "slot").map(|s| s as usize) else { return };
        let Some(p) = self.players.get_mut(&eid) else { return };
        if slot >= BAG_SIZE {
            return;
        }
        let Some(stack) = p.s.bag[slot].clone() else { return };
        let Some(def) = data.items.get(&stack.item) else { return };
        match def.kind.as_str() {
            "consumable" => {
                if p.dead {
                    return;
                }
                let heal_hp = def.heal_hp + p.st.hp * def.heal_pct / 100.0;
                let heal_mp = def.heal_mp + p.st.mp * def.heal_pct / 100.0;
                if heal_hp > 0.0 && heal_mp <= 0.0 && p.s.hp >= p.st.hp {
                    return p.toast("Máu đã đầy", "info");
                }
                if heal_mp > 0.0 && heal_hp <= 0.0 && p.s.mp >= p.st.mp {
                    return p.toast("Nội lực đã đầy", "info");
                }
                // hồi bình: không có thì ai bấm bình nhanh hơn là thắng PK bất kể đồ
                let now = self.now;
                let pvp = now < p.pvp_until;
                if heal_hp > 0.0 && now < p.hp_pot_at {
                    return p.toast(&format!("Bình máu đang hồi ({:.1} giây)", (p.hp_pot_at - now) as f32 / 1000.0), "info");
                }
                if heal_mp > 0.0 && now < p.mp_pot_at {
                    return p.toast(&format!("Bình nội lực đang hồi ({:.1} giây)", (p.mp_pot_at - now) as f32 / 1000.0), "info");
                }
                if heal_hp > 0.0 {
                    let cd = if pvp { POT_HP_CD_PVP } else { POT_HP_CD };
                    p.hp_pot_at = now + cd;
                    p.send(&json!({"t": "pot_cd", "k": "hp", "ms": cd}));
                }
                if heal_mp > 0.0 {
                    p.mp_pot_at = now + POT_MP_CD;
                    p.send(&json!({"t": "pot_cd", "k": "mp", "ms": POT_MP_CD}));
                }
                let gained = (p.s.hp + heal_hp).min(p.st.hp) - p.s.hp;
                p.s.hp = (p.s.hp + heal_hp).min(p.st.hp);
                p.s.mp = (p.s.mp + heal_mp).min(p.st.mp);
                items::take_slot(&mut p.s.bag, slot, 1);
                let (x, y, ch) = (p.s.x, p.s.y, p.ch);
                p.dirty = true;
                if gained > 0.0 {
                    self.push_fx(ch, x, y, json!({"t": "fx", "k": "dmg", "id": eid, "v": gained.round() as i64, "crit": false, "heal": true}));
                }
            }
            k if def.is_equip() => {
                if p.s.lv < def.lv {
                    return p.toast(&format!("Cần đạt cấp {}", def.lv), "bad");
                }
                if let Some(c) = &def.cls {
                    if *c != p.s.cls {
                        return p.toast("Hệ của bạn không dùng được trang bị này", "bad");
                    }
                }
                let slot_name = k.to_string();
                let new = p.s.bag[slot].take().unwrap();
                if let Some(old) = p.s.equip.remove(&slot_name) {
                    p.s.bag[slot] = Some(old);
                }
                p.s.equip.insert(slot_name, new);
                p.recalc(data);
                p.toast(&format!("Đã trang bị {}", def.name), "good");
            }
            "box" => {
                // Rương phẩm N: nguyên liệu cấp N (+ cao cấp, đá Ngũ Hợp) — đồ chỉ có từ chế tạo
                let pham: u32 = def.id.trim_start_matches("ruong_p").parse().unwrap_or(1);
                let loot = crate::craft::box_loot(&mut self.rng, pham);
                let p = self.players.get_mut(&eid).unwrap();
                let mut bag = p.s.bag.clone();
                items::take_slot(&mut bag, slot, 1);
                let add: Vec<(String, u32, u32)> = loot.iter().map(|(i, q)| (i.clone(), *q, 0)).collect();
                if !items::add_all(&mut bag, data, &add) {
                    return p.toast("Túi đồ đầy", "bad");
                }
                p.s.bag = bag;
                p.dirty = true;
                p.toast(&format!("Mở {} được {} loại nguyên liệu", def.name, loot.len()), "good");
                let got: Vec<Value> = loot.iter().map(|(i, q)| json!([i, q])).collect();
                p.send(&json!({"t": "loot", "items": got, "gold": 0}));
            }
            "quest" => p.toast("Vật phẩm nhiệm vụ", "info"),
            _ => p.toast("Vật phẩm này không dùng trực tiếp được", "info"),
        }
    }

    pub fn unequip(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let slot = vs(v, "slot").to_string();
        let Some(p) = self.players.get_mut(&eid) else { return };
        if slot == "weapon" {
            // vũ khí không bao giờ để trống: chỉ đổi bằng cách trang bị vũ khí khác
            return p.toast("Không thể tháo vũ khí — hãy trang bị vũ khí khác để đổi", "bad");
        }
        let Some(st) = p.s.equip.get(&slot).cloned() else { return };
        if items::add_stack(&mut p.s.bag, data, &st) > 0 {
            return p.toast("Túi đồ đã đầy", "bad");
        }
        p.s.equip.remove(&slot);
        if slot == "mount" {
            p.riding = false;
        }
        p.recalc(data);
    }

    pub fn drop_item(&mut self, eid: u32, v: &Value) {
        let Some(slot) = vu(v, "slot").map(|s| s as usize) else { return };
        let qty = vu(v, "qty").unwrap_or(0) as u32;
        let Some(p) = self.players.get_mut(&eid) else { return };
        if slot < BAG_SIZE && items::take_slot(&mut p.s.bag, slot, qty).is_some() {
            p.dirty = true;
            p.toast("Đã huỷ vật phẩm", "info");
        }
    }

    pub fn ride(&mut self, eid: u32) {
        let data = self.data;
        let now = self.now;
        let Some(p) = self.players.get_mut(&eid) else { return };
        if p.dead {
            return;
        }
        if p.riding {
            p.riding = false;
        } else {
            if !p.s.equip.contains_key("mount") {
                return p.toast("Chưa trang bị thú cưỡi", "bad");
            }
            if p.in_combat(now) {
                return p.toast("Đang chiến đấu, không thể lên ngựa", "bad");
            }
            p.riding = true;
            p.gathering = None;
        }
        p.recalc(data);
    }

    pub fn respawn(&mut self, eid: u32) {
        let data = self.data;
        let Some(p) = self.players.get_mut(&eid) else { return };
        if !p.dead {
            return;
        }
        p.dead = false;
        p.recalc(data);
        p.s.hp = p.st.hp;
        p.s.mp = p.st.mp;
        p.combat_until = 0;
        p.killed_by = None;
        p.dirty = true;
        if self.sk_scene_respawn(eid) {
            return;
        }
        let Some(p) = self.players.get_mut(&eid) else { return };
        // hồi sinh ở map trung tâm (an toàn) của vùng đang đứng
        let region = data.map_idx(&p.s.map).map(|i| data.maps[i].region).unwrap_or(1);
        let hub = data.maps.iter().position(|m| m.region == region && m.safe[2] > 0.0).unwrap_or(0);
        let town = &data.maps[hub];
        p.toast(&format!("Đã hồi sinh tại {}", town.name), "info");
        if p.s.map == town.id {
            p.s.x = town.spawn.0;
            p.s.y = town.spawn.1;
        } else {
            self.transfer(eid, hub, town.spawn.0, town.spawn.1);
        }
    }

    // ------------------------------------------------------------ gathering

    pub fn gather(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let now = self.now;
        let Some(id) = vu(v, "node").map(|n| n as u32) else { return };
        let Some(ch) = self.players.get(&eid).map(|p| p.ch) else { return };
        let Some(nd) = self.map_of(ch).nodes.iter().find(|n| n.id == id) else { return };
        let idx = (id - 1) as usize;
        let charges = self.chans[ch].nodes.get(idx).map(|n| n.charges).unwrap_or(0);
        let Some(p) = self.players.get_mut(&eid) else { return };
        if p.dead {
            return;
        }
        if dist(p.s.x, p.s.y, nd.x, nd.y) > GATHER_RANGE {
            return p.toast("Đứng gần hơn để khai thác", "info");
        }
        if charges == 0 {
            return p.toast("Điểm khai thác đã cạn, chờ hồi lại", "info");
        }
        if p.riding {
            p.riding = false;
            p.recalc(data);
        }
        p.input = (0.0, 0.0);
        let ms = ((GATHER_MS as f32 / self.cfg.gather_mul.max(0.01)) as u64).max(50);
        let Some(p) = self.players.get_mut(&eid) else { return };
        p.gathering = Some(Gathering { node: id, end: now + ms, total: ms });
        p.dirty = true;
    }

    pub fn finish_gather(&mut self, eid: u32, node: u32) {
        let data = self.data;
        let now = self.now;
        let idx = (node - 1) as usize;
        let Some(ch) = self.players.get(&eid).map(|p| p.ch) else { return };
        let Some(nd) = self.map_of(ch).nodes.get(idx) else { return };
        let Some(kind) = data.node_kinds.get(&nd.kind) else { return };
        if self.chans[ch].nodes[idx].charges == 0 {
            if let Some(p) = self.players.get(&eid) {
                p.toast("Điểm khai thác đã cạn", "info");
            }
            return;
        }
        // nguyên liệu sơ cấp ra đúng cấp của vùng (không thấp hơn cấp gốc của điểm hiếm)
        let ztier = crate::craft::tier_for_lv(self.map_of(ch).lv_range.0);
        let up = |id: &String| match crate::craft::mat_of(id) {
            Some((f, t)) => crate::craft::mat_id(f, t.max(ztier)),
            None => id.clone(),
        };
        let main = up(&kind.item);
        let bonus: Vec<String> =
            kind.bonus.iter().filter_map(|(it, c)| (self.rng.gen::<f32>() < *c).then(|| up(it))).collect();
        let Some(p) = self.players.get_mut(&eid) else { return };
        if items::add(&mut p.s.bag, data, &main, 1, 0) > 0 {
            return p.toast("Túi đồ đã đầy", "bad");
        }
        let mut got = vec![json!([main, 1])];
        for it in bonus {
            if items::add(&mut p.s.bag, data, &it, 1, 0) == 0 {
                got.push(json!([it, 1]));
            }
        }
        p.dirty = true;
        p.send(&json!({"t": "loot", "items": got, "gold": 0}));
        let n = &mut self.chans[ch].nodes[idx];
        n.charges -= 1;
        if n.charges == 0 {
            n.respawn_at = now + kind.respawn;
        }
        self.quest_event(eid, "gather", &kind.item, 1);
    }

    // ------------------------------------------------------------ NPC & quests

    pub fn npc_open(&mut self, eid: u32, v: &Value) {
        let npc = vs(v, "npc").to_string();
        let Some(p) = self.players.get(&eid) else { return };
        if self.data.npc(&npc).is_none() {
            return;
        }
        if !self.near_npc(p, &npc) {
            return p.toast("Hãy đến gần NPC hơn", "info");
        }
        p.send(&json!({"t": "npc_open", "npc": npc}));
        self.quest_event(eid, "talk", &npc, 1);
    }

    pub fn quest_prog(&self, p: &Player, qid: &str) -> u32 {
        let Some(def) = self.data.quests.get(qid) else { return 0 };
        if def.kind == "collect" {
            return items::count(&p.s.bag, &def.target).min(def.count);
        }
        p.s.quests_active.iter().find(|q| q.id == qid).map(|q| q.prog.min(def.count)).unwrap_or(0)
    }

    pub fn quest_event(&mut self, eid: u32, kind: &str, target: &str, n: u32) {
        let data = self.data;
        let Some(p) = self.players.get_mut(&eid) else { return };
        let mut completed: Vec<String> = vec![];
        for q in p.s.quests_active.iter_mut() {
            let Some(def) = data.quests.get(&q.id) else { continue };
            let kind_ok = def.kind == kind || (kind == "kill" && def.kind == "duel");
            if kind_ok && def.target == target && q.prog < def.count {
                q.prog = (q.prog + n).min(def.count);
                if q.prog >= def.count {
                    completed.push(def.name.clone());
                }
                p.dirty = true;
            }
        }
        for name in completed {
            p.toast(&format!("Hoàn thành mục tiêu: {name} — hãy về trả nhiệm vụ"), "good");
        }
        if kind == "collect" {
            p.dirty = true;
        }
    }

    pub fn quest_accept(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let qid = vs(v, "quest").to_string();
        let Some(def) = data.quests.get(&qid) else { return };
        let Some(p) = self.players.get(&eid) else { return };
        if !self.near_npc(p, &def.npc) {
            return p.toast("Hãy đến gần NPC giao nhiệm vụ", "info");
        }
        if p.s.lv < def.lv {
            return p.toast(&format!("Cần đạt cấp {}", def.lv), "bad");
        }
        if let Some(pre) = &def.prereq {
            if !p.s.quests_done.contains(pre) {
                return p.toast("Chưa đủ điều kiện nhận nhiệm vụ này", "bad");
            }
        }
        if p.s.quests_active.iter().any(|q| q.id == qid) {
            return p.toast("Đã nhận nhiệm vụ này rồi", "info");
        }
        if !def.repeat && p.s.quests_done.contains(&qid) {
            return p.toast("Nhiệm vụ đã hoàn thành", "info");
        }
        if p.s.quests_active.len() >= MAX_ACTIVE_QUESTS {
            return p.toast("Đang làm nhiệm vụ khác — hoàn thành hoặc hủy trước khi nhận nhiệm vụ mới", "bad");
        }
        let p = self.players.get_mut(&eid).unwrap();
        p.s.quests_active.push(QuestProg { id: qid.clone(), prog: 0 });
        p.dirty = true;
        p.toast(&format!("Nhận nhiệm vụ: {}", def.name), "good");
        self.sk_on_accept(eid, &qid);
    }

    pub fn quest_turnin(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let qid = vs(v, "quest").to_string();
        let Some(def) = data.quests.get(&qid) else { return };
        let Some(p) = self.players.get(&eid) else { return };
        if !p.s.quests_active.iter().any(|q| q.id == qid) {
            return;
        }
        let near = self.near_npc(p, &def.npc) || (def.kind == "talk" && self.near_npc(p, &def.target));
        if !near {
            return p.toast("Hãy đến gần NPC để trả nhiệm vụ", "info");
        }
        if self.quest_prog(p, &qid) < def.count {
            return p.toast("Chưa hoàn thành nhiệm vụ", "bad");
        }
        let rewards: Vec<(String, u32, u32)> = def.items.iter().map(|(i, q)| (i.clone(), *q, 0)).collect();
        let p = self.players.get_mut(&eid).unwrap();
        let mut bag = p.s.bag.clone();
        if def.kind == "collect" {
            items::remove(&mut bag, &def.target, def.count);
        }
        if !items::add_all(&mut bag, data, &rewards) {
            return p.toast("Túi đồ đầy, không nhận được thưởng", "bad");
        }
        p.s.bag = bag;
        p.s.quests_active.retain(|q| q.id != qid);
        if !def.repeat {
            p.s.quests_done.push(qid.clone());
        }
        p.s.gold += def.gold;
        p.dirty = true;
        p.toast(&format!("Hoàn thành: {} (+{} EXP, +{} vàng)", def.name, def.exp, def.gold), "good");
        if !def.done.is_empty() || !def.lines.is_empty() {
            let who = if def.kind == "talk" && self_near_target(data, p, def) { def.target.clone() } else { def.npc.clone() };
            let name = data.npc(&who).map(|n| n.name.clone()).unwrap_or_default();
            // Sử Ký: hội thoại nhiều người — mỗi câu {speaker, name, text, portrait = mã người nói}
            let lines: Vec<Value> = def.lines.iter().map(|(sp, t)| json!({"speaker": sp, "name": data.sk.speaker_name(data, sp), "text": t, "portrait": sp})).collect();
            p.send(&json!({"t": "quest_story", "quest": qid, "npc": who, "name": name, "text": def.done, "portrait": who, "lines": lines}));
        }
        if let Some(c) = &def.codex {
            if !p.s.codex.contains(c) {
                p.s.codex.push(c.clone());
                let (year, title) = data.sk.codex.get(c).map(|pg| (pg.year, pg.title.clone())).unwrap_or_default();
                p.send(&json!({"t": "codex_unlock", "id": c, "year": year, "title": title}));
            }
        }
        if !rewards.is_empty() {
            let it: Vec<Value> = def.items.iter().map(|(i, q)| json!([i, q])).collect();
            p.send(&json!({"t": "loot", "items": it, "gold": 0}));
        }
        self.give_exp(eid, def.exp);
        self.sk_cleanup(eid, Some(&qid));
    }

    /// Trạm dịch: đi tới map trung tâm của vùng khác (đã mở).
    pub fn travel(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let to = vs(v, "to").to_string();
        let Some(p) = self.players.get(&eid) else { return };
        let Some(n) = data.npcs.iter().find(|n| n.services.iter().any(|s| s == "travel") && n.map == p.s.map) else { return };
        if !self.near_npc(p, &n.id) {
            return p.toast("Hãy đến gần Trạm dịch", "info");
        }
        let Some((_, name, lv, q)) = data.travel.iter().find(|t| t.0 == to) else { return };
        // nhiệm vụ Sử Ký đang nhận ở vùng này (vd. 191 Thành Nghiệp cấp 58 trong vùng Quan Độ cấp 90) → được đi
        let region = data.map_idx(&to).map(|i| data.maps[i].region);
        let sk_pass = p.s.quests_active.iter().any(|a| {
            data.quests.get(&a.id).and_then(|q| data.map_idx(&q.map)).map(|i| Some(data.maps[i].region) == region).unwrap_or(false)
        });
        if !sk_pass && p.s.lv < *lv {
            return p.toast(&format!("Cần đạt cấp {lv} để đi {name}"), "bad");
        }
        if let Some(q) = q.as_ref().filter(|_| !sk_pass) {
            if !p.s.quests_done.contains(q) {
                let qn = data.quests.get(q).map(|d| d.name.as_str()).unwrap_or(q);
                return p.toast(&format!("Cần hoàn thành nhiệm vụ \"{qn}\" trước"), "bad");
            }
        }
        if p.s.map == to {
            return p.toast("Đang ở đây rồi", "info");
        }
        let Some(mi) = data.map_idx(&to) else { return };
        let sp = data.maps[mi].spawn;
        self.transfer(eid, mi, sp.0, sp.1);
    }

    pub fn quest_abandon(&mut self, eid: u32, v: &Value) {
        let qid = vs(v, "quest");
        let Some(p) = self.players.get_mut(&eid) else { return };
        let before = p.s.quests_active.len();
        p.s.quests_active.retain(|q| q.id != qid);
        if before != p.s.quests_active.len() {
            p.dirty = true;
            p.toast("Đã huỷ nhiệm vụ", "info");
            let qid = qid.to_string();
            self.sk_cleanup(eid, Some(&qid));
        }
    }

    // ------------------------------------------------------------ shop

    pub fn shop_buy(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let shop = vs(v, "shop");
        let item = vs(v, "item").to_string();
        let qty = vu(v, "qty").unwrap_or(1).clamp(1, 999) as u32;
        let Some((_, list)) = data.shops.iter().find(|(id, _)| id == shop) else { return };
        if !list.contains(&item) {
            return;
        }
        let Some(def) = data.items.get(&item) else { return };
        let Some(p) = self.players.get(&eid) else { return };
        if !self.near_npc(p, shop) {
            return p.toast("Hãy đến gần cửa hàng", "info");
        }
        let cost = def.price * qty as u64;
        let p = self.players.get_mut(&eid).unwrap();
        if p.s.gold < cost {
            return p.toast("Không đủ vàng", "bad");
        }
        if !items::add_all(&mut p.s.bag, data, &[(item.clone(), qty, 0)]) {
            return p.toast("Túi đồ đã đầy", "bad");
        }
        p.s.gold -= cost;
        p.dirty = true;
        p.toast(&format!("Đã mua {} x{} (-{} vàng)", def.name, qty, cost), "good");
    }

    pub fn shop_sell(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let Some(slot) = vu(v, "slot").map(|s| s as usize) else { return };
        let qty = vu(v, "qty").unwrap_or(0) as u32;
        let Some(p) = self.players.get(&eid) else { return };
        if !self.near_service(p, "shop") {
            return p.toast("Hãy đến gần cửa hàng", "info");
        }
        let p = self.players.get_mut(&eid).unwrap();
        let Some(Some(st)) = p.s.bag.get(slot) else { return };
        let Some(def) = data.items.get(&st.item) else { return };
        let unit = def.price / 4;
        if unit == 0 {
            return p.toast("Không bán được vật phẩm này", "bad");
        }
        let Some(taken) = items::take_slot(&mut p.s.bag, slot, qty) else { return };
        let gain = unit * taken.qty as u64;
        p.s.gold += gain;
        p.dirty = true;
        p.toast(&format!("Đã bán {} x{} (+{} vàng)", def.name, taken.qty, gain), "good");
    }

    // ------------------------------------------------------------ forge

    pub fn craft(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let rid = vs(v, "recipe");
        let Some(r) = data.recipes.iter().find(|r| r.id == rid) else { return };
        let Some(p) = self.players.get(&eid) else { return };
        if !self.near_service(p, "forge") {
            return p.toast("Hãy đến lò rèn", "info");
        }
        let p = self.players.get_mut(&eid).unwrap();
        if p.s.lv < r.lv {
            return p.toast(&format!("Cần đạt cấp {}", r.lv), "bad");
        }
        if p.s.gold < r.gold {
            return p.toast("Không đủ vàng", "bad");
        }
        let mut bag = p.s.bag.clone();
        for (it, n) in &r.need {
            if !items::remove(&mut bag, it, *n) {
                let name = data.items.get(it).map(|d| d.name.as_str()).unwrap_or(it.as_str());
                return p.toast(&format!("Thiếu nguyên liệu: {name}"), "bad");
            }
        }
        // đồ chế ra: Trắng + hành ngẫu nhiên (ngũ hành tương sinh, craft.rs)
        let gear = data.items.get(&r.out).map(|d| d.is_gear() && d.tier > 0).unwrap_or(false);
        let ok = if gear {
            items::add_stack(&mut bag, data, &crate::craft::new_gear(&mut self.rng, &r.out)) == 0
        } else {
            items::add_all(&mut bag, data, &[(r.out.clone(), r.qty, 0)])
        };
        if !ok {
            return p.toast("Túi đồ đã đầy", "bad");
        }
        p.s.bag = bag;
        p.s.gold -= r.gold;
        p.dirty = true;
        let name = &data.items[&r.out].name;
        p.toast(&format!("Đúc thành công {name}!"), "good");
        p.send(&json!({"t": "loot", "items": [[r.out, r.qty]], "gold": 0}));
        let out = r.out.clone();
        self.quest_event(eid, "craft", &out, r.qty);
    }

    pub fn enhance(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let roll: u32 = self.rng.gen_range(0..100);
        let force_ok = self.cfg.force_success;
        let Some(p) = self.players.get(&eid) else { return };
        if !self.near_service(p, "forge") {
            return p.toast("Hãy đến lò rèn", "info");
        }
        let p = self.players.get_mut(&eid).unwrap();
        let in_equip = v["slot"].is_string();
        let stack = if in_equip {
            p.s.equip.get(vs(v, "slot")).cloned()
        } else {
            vu(v, "slot").and_then(|i| p.s.bag.get(i as usize).cloned().flatten())
        };
        let Some(stack) = stack else { return };
        let Some(def) = data.items.get(&stack.item) else { return };
        if !def.is_gear() {
            return p.toast("Chỉ cường hóa được trang bị", "bad");
        }
        if stack.plus >= ENH_MAX {
            return p.toast("Đã cường hóa tối đa", "info");
        }
        let cost = ENH_GOLD[stack.plus as usize];
        if p.s.gold < cost {
            return p.toast("Không đủ vàng", "bad");
        }
        let (stone, stone_name) = if stack.plus >= ENH_HIGH_FROM {
            (ENH_STONE_HIGH, "Đá Cường Hóa Cao Cấp")
        } else {
            (ENH_STONE, "Đá Cường Hóa")
        };
        let luck = v.get("luck").and_then(|x| x.as_bool()).unwrap_or(false);
        // bảo hiểm chỉ có ý nghĩa khi thất bại bị tụt cấp (từ +6 trở lên)
        let insure = v.get("insure").and_then(|x| x.as_bool()).unwrap_or(false) && stack.plus > 5;
        if luck && items::count(&p.s.bag, crate::craft::LUCK_STONE) == 0 {
            return p.toast("Thiếu Đá May Mắn", "bad");
        }
        if insure && items::count(&p.s.bag, crate::craft::INSURANCE) == 0 {
            return p.toast("Thiếu Bảo Hiểm", "bad");
        }
        if !items::remove(&mut p.s.bag, stone, 1) {
            return p.toast(&format!("Thiếu {stone_name}"), "bad");
        }
        if luck {
            items::remove(&mut p.s.bag, crate::craft::LUCK_STONE, 1);
        }
        if insure {
            items::remove(&mut p.s.bag, crate::craft::INSURANCE, 1);
        }
        p.s.gold -= cost;
        let rate = ENH_RATES[stack.plus as usize] + if luck { crate::craft::LUCK_PCT } else { 0 };
        let ok = force_ok || roll < rate;
        let new_plus = if ok {
            stack.plus + 1
        } else if stack.plus > 5 && !insure {
            stack.plus - 1
        } else {
            stack.plus
        };
        // re-locate the slot (bag indices unchanged except stone removal, which never touches gear)
        let target = if in_equip {
            p.s.equip.get_mut(vs(v, "slot"))
        } else {
            vu(v, "slot").and_then(|i| p.s.bag.get_mut(i as usize)).and_then(|s| s.as_mut())
        };
        if let Some(t) = target {
            t.plus = new_plus;
        }
        if ok {
            p.toast(&format!("Cường hóa thành công! {} +{}", def.name, new_plus), "good");
        } else if new_plus < stack.plus {
            p.toast(&format!("Cường hóa thất bại! {} giảm xuống +{}", def.name, new_plus), "bad");
        } else {
            p.toast("Cường hóa thất bại!", "bad");
        }
        p.recalc(data);
    }

    // ------------------------------------------------------------ skills

    pub fn skill_up(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let sid = vs(v, "skill");
        let Some(sk) = data.skills.get(sid) else { return };
        let Some(p) = self.players.get_mut(&eid) else { return };
        if sk.cls != p.s.cls {
            return;
        }
        if p.s.lv < sk.unlock {
            return p.toast(&format!("Cần đạt cấp {} để học", sk.unlock), "bad");
        }
        if p.s.sp == 0 {
            return p.toast("Không còn điểm kỹ năng", "bad");
        }
        let lv = p.s.skills.entry(sid.to_string()).or_insert(0);
        if *lv >= 10 {
            return p.toast("Kỹ năng đã đạt cấp tối đa", "info");
        }
        *lv += 1;
        let nl = *lv;
        p.s.sp -= 1;
        p.dirty = true;
        p.toast(&format!("{} đạt cấp {}", sk.name, nl), "good");
    }

    // ------------------------------------------------------------ storage

    pub fn storage_move(&mut self, eid: u32, v: &Value, put: bool) {
        let data = self.data;
        let Some(slot) = vu(v, "slot").map(|s| s as usize) else { return };
        let qty = vu(v, "qty").unwrap_or(0) as u32;
        let Some(p) = self.players.get(&eid) else { return };
        if !self.near_service(p, "storage") {
            return p.toast("Hãy đến gặp Thủ kho", "info");
        }
        let p = self.players.get_mut(&eid).unwrap();
        let (from, to) = if put {
            if slot >= BAG_SIZE {
                return;
            }
            (&mut p.s.bag, &mut p.s.storage)
        } else {
            if slot >= STORAGE_SIZE {
                return;
            }
            (&mut p.s.storage, &mut p.s.bag)
        };
        let Some(st) = items::take_slot(from, slot, qty) else { return };
        let left = items::add_stack(to, data, &st);
        if left > 0 {
            let mut back = st.clone();
            back.qty = left;
            items::add_stack(from, data, &back);
            p.toast(if put { "Kho đã đầy" } else { "Túi đồ đã đầy" }, "bad");
        }
        p.dirty = true;
    }
}

/// Talk quest turned in at its target NPC (the story line is spoken by the target).
fn self_near_target(data: &crate::data::Data, p: &crate::player::Player, def: &crate::data::QuestDef) -> bool {
    data.npcs.iter().any(|n| n.id == def.target && n.map == p.s.map && crate::world::dist(n.x, n.y, p.s.x, p.s.y) <= crate::world::NPC_RANGE)
}
