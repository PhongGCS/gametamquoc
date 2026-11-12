//! Vật phẩm nằm trên mặt đất: đồ người chơi vứt ra, và đồ quái rớt khi người chơi tắt "tự lượm"
//! (hoặc túi đầy). Mỗi kênh một danh sách; client nhận cả danh sách khi nó đổi (`ground`).

use crate::items;
use crate::world::{dist, World};
use serde_json::{json, Value};

/// Đồ nằm đất bao lâu thì biến mất (ms).
pub const GROUND_LIFE_MS: u64 = 120_000;
/// Đồ quái rớt: chỉ người hạ quái nhặt được trong khoảng này (ms), sau đó ai cũng nhặt được.
pub const GROUND_OWNER_MS: u64 = 30_000;
/// Đứng cách bao xa thì nhặt được.
pub const PICKUP_R: f32 = 110.0;
/// Tối đa đồ trên đất mỗi kênh (cũ nhất bị xoá trước).
const GROUND_MAX: usize = 300;

#[derive(Clone, Debug)]
pub struct GroundItem {
    pub id: u32,
    pub item: String,
    pub qty: u32,
    pub plus: u32,
    pub x: f32,
    pub y: f32,
    /// Tên người được ưu tiên nhặt (rỗng = ai cũng nhặt).
    pub owner: String,
    pub owner_until: u64,
    pub expire: u64,
    /// Đồ chế có phẩm chất / dòng phụ: giữ nguyên chiếc để nhặt lại đúng như cũ.
    pub meta: Option<crate::player::Stack>,
}

fn vu(v: &Value, k: &str) -> Option<u64> {
    v.get(k).and_then(|x| x.as_u64().or_else(|| x.as_f64().map(|f| f as u64)))
}

impl World {
    /// Đặt đồ xuống đất quanh (x, y) ở kênh `ch`.
    pub fn ground_add(&mut self, ch: usize, item: &str, qty: u32, plus: u32, x: f32, y: f32, owner: &str) {
        use rand::Rng;
        let now = self.now;
        self.ground_seq = self.ground_seq.wrapping_add(1).max(1);
        let id = self.ground_seq;
        let (ox, oy) = (self.rng.gen_range(-30.0..30.0), self.rng.gen_range(-20.0..20.0));
        let c = &mut self.chans[ch];
        if c.ground.len() >= GROUND_MAX {
            c.ground.remove(0);
        }
        c.ground.push(GroundItem {
            id,
            item: item.into(),
            qty,
            plus,
            x: x + ox,
            y: y + oy,
            owner: owner.into(),
            owner_until: if owner.is_empty() { 0 } else { now + GROUND_OWNER_MS },
            expire: now + GROUND_LIFE_MS,
            meta: None,
        });
        c.ground_ver += 1;
    }

    /// "drop_ground" {slot, qty}: vứt đồ trong túi xuống đất dưới chân.
    pub fn drop_ground(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let Some(slot) = vu(v, "slot").map(|s| s as usize) else { return };
        let Some(p) = self.players.get_mut(&eid) else { return };
        if p.dead || slot >= p.s.bag.len() {
            return;
        }
        let Some(st) = p.s.bag[slot].clone() else { return };
        if data.items.get(&st.item).map(|d| d.kind == "quest").unwrap_or(false) {
            return p.toast("Vật phẩm nhiệm vụ không vứt được, chỉ huỷ được", "bad");
        }
        let qty = vu(v, "qty").map(|q| q as u32).unwrap_or(st.qty).clamp(1, st.qty);
        if items::take_slot(&mut p.s.bag, slot, qty).is_none() {
            return;
        }
        p.dirty = true;
        let (ch, x, y) = (p.ch, p.s.x, p.s.y);
        p.toast("Đã vứt xuống đất (2 phút sau biến mất)", "info");
        self.ground_add(ch, &st.item, qty, st.plus, x, y, "");
        if st.has_ext() {
            if let Some(g) = self.chans[ch].ground.last_mut() {
                g.meta = Some(st.clone());
            }
        }
    }

    /// "pickup" {id}: nhặt một món trên đất (phải đứng gần).
    pub fn pickup(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let now = self.now;
        let Some(gid) = vu(v, "id").map(|i| i as u32) else { return };
        let Some(p) = self.players.get_mut(&eid) else { return };
        if p.dead {
            return;
        }
        let c = &mut self.chans[p.ch];
        let Some(i) = c.ground.iter().position(|g| g.id == gid) else { return };
        let g = &c.ground[i];
        if dist(p.s.x, p.s.y, g.x, g.y) > PICKUP_R {
            return p.toast("Lại gần hơn để nhặt", "info");
        }
        if !g.owner.is_empty() && g.owner != p.s.name && now < g.owner_until {
            return p.toast(&format!("Đồ của {} — {} giây nữa mới nhặt được", g.owner, (g.owner_until - now) / 1000 + 1), "bad");
        }
        let left = match &g.meta {
            Some(m) => items::add_stack(&mut p.s.bag, data, m),
            None => items::add(&mut p.s.bag, data, &g.item, g.qty, g.plus),
        };
        let got = g.qty - left;
        if got == 0 {
            return p.toast("Túi đồ đã đầy", "bad");
        }
        let item = g.item.clone();
        if left == 0 {
            c.ground.remove(i);
        } else {
            c.ground[i].qty = left;
        }
        c.ground_ver += 1;
        p.dirty = true;
        p.send(&json!({"t": "loot", "items": [[item, got]], "gold": 0}));
    }

    /// "auto_loot" {on}: bật/tắt tự lượm đồ quái rớt.
    pub fn set_auto_loot(&mut self, eid: u32, v: &Value) {
        let Some(p) = self.players.get_mut(&eid) else { return };
        let on = v.get("on").and_then(|x| x.as_bool()).unwrap_or(true);
        p.s.no_auto_loot = !on;
        p.dirty = true;
        p.toast(if on { "Tự lượm đồ: BẬT" } else { "Tự lượm đồ: TẮT — đồ quái rớt nằm dưới đất, chạm để nhặt" }, "info");
    }

    /// Mỗi tick: xoá đồ hết hạn, gửi danh sách cho người chơi khi kênh đổi.
    pub fn tick_ground(&mut self) {
        let now = self.now;
        if self.tick_n % 10 == 0 {
            for c in self.chans.iter_mut() {
                let n = c.ground.len();
                c.ground.retain(|g| now < g.expire);
                if c.ground.len() != n {
                    c.ground_ver += 1;
                }
            }
        }
        let ids: Vec<u32> = self.players.keys().copied().collect();
        for pid in ids {
            let p = &self.players[&pid];
            let c = &self.chans[p.ch];
            let key = (p.ch, c.ground_ver);
            if p.ground_seen == key {
                continue;
            }
            let list: Vec<Value> = c
                .ground
                .iter()
                .map(|g| {
                    let locked = !g.owner.is_empty() && g.owner != p.s.name && now < g.owner_until;
                    json!([g.id, g.item, g.qty, g.plus, g.x.round(), g.y.round(), locked])
                })
                .collect();
            let p = self.players.get_mut(&pid).unwrap();
            p.ground_seen = key;
            p.send(&json!({"t": "ground", "items": list}));
        }
    }
}
