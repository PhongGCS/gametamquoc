//! Monsters (spawn, AI), skills/casting, damage, kills, exp and death.

use crate::data::{MonDef, MAX_LV};
use crate::items;
use crate::player::Buff;
use crate::skillbar;
use crate::world::{dist, vf, vs, vu, World, MON_BASE, MON_STRIDE, PLAYER_R};
use rand::Rng;
use serde_json::{json, Value};
use std::collections::HashMap;

const MON_R: f32 = 16.0;
const LEASH: f32 = 650.0;
const DMG_SHARE_RANGE: f32 = 1500.0;
const BOSS_SLAM_CD: u64 = 8000;
const BOSS_SLAM_R: f32 = 200.0;
/// Boss slam wind-up: the "skill" row (8 frames @10 fps) hits the ground on frame 5 → damage + fx 500 ms after it starts.
const BOSS_SLAM_WINDUP: u64 = 500;
const BOSS_SLAM_ANIM: u64 = 800;

pub struct Monster {
    pub eid: u32,
    pub def: &'static MonDef,
    pub x: f32,
    pub y: f32,
    pub hx: f32,
    pub hy: f32,
    pub spawn_r: f32,
    pub hp: f32,
    pub dead: bool,
    pub died_at: u64,
    pub respawn_at: u64,
    pub target: Option<u32>,
    pub atk_ready: u64,
    pub wander: Option<(f32, f32)>,
    pub next_wander: u64,
    pub slow_until: u64,
    pub facing: i32,
    pub dir: &'static str,
    pub anim: &'static str,
    pub anim_until: u64,
    pub moving: bool,
    pub returning: bool,
    pub dmg: HashMap<u32, f32>,
    pub next_slam: u64,
    /// Pending slam impact time (0 = none) — the boss is in its "skill" animation until then.
    pub slam_at: u64,
}

impl Monster {
    pub fn anim_now(&self, now: u64) -> &'static str {
        if self.dead {
            "dead"
        } else if now < self.anim_until {
            self.anim
        } else if self.moving {
            "walk"
        } else {
            "idle"
        }
    }

    fn face(&mut self, tx: f32, ty: f32) {
        let dx = tx - self.x;
        let dy = ty - self.y;
        if dx.abs() > 1.0 {
            self.facing = if dx > 0.0 { 1 } else { -1 };
        }
        self.dir = if dy.abs() > dx.abs() {
            if dy > 0.0 {
                "down"
            } else {
                "up"
            }
        } else {
            "side"
        };
    }
}

/// Raw damage from attacker atk vs defender def (PROTOCOL §5).
fn calc_dmg(rng: &mut impl Rng, atk: f32, mult: f32, slv: u32, crit: f32, def: f32) -> (f32, bool) {
    let base = atk * mult * (1.0 + 0.12 * (slv.max(1) - 1) as f32) * rng.gen_range(0.9..1.1);
    let mut d = (base - def * 0.6).max(1.0);
    let is_crit = rng.gen_range(0.0..100.0) < crit;
    if is_crit {
        d *= 1.8;
    }
    (d.round(), is_crit)
}

/// Monster → player damage uses percentage mitigation so armor never zeroes damage.
fn mon_dmg(rng: &mut impl Rng, atk: f32, mult: f32, def: f32) -> f32 {
    (atk * mult * rng.gen_range(0.85..1.15) * 100.0 / (100.0 + def)).max(1.0).round()
}

impl World {
    /// Fresh monster set of `map` for instance `ch` (eid = MON_BASE + ch*MON_STRIDE + index).
    pub fn new_monsters(&mut self, ch: usize, map: usize) -> Vec<Monster> {
        let data = self.data;
        let md = &data.maps[map];
        let mut out: Vec<Monster> = vec![];
        for sp in &md.spawns {
            let def = &data.monsters[&sp.mon];
            for _ in 0..sp.count {
                let (x, y) = random_point(&mut self.rng, md, sp.x, sp.y, sp.r);
                let eid = MON_BASE + ch as u32 * MON_STRIDE + out.len() as u32;
                out.push(Monster {
                    eid,
                    def,
                    x,
                    y,
                    hx: sp.x,
                    hy: sp.y,
                    spawn_r: sp.r,
                    hp: def.hp,
                    dead: false,
                    died_at: 0,
                    respawn_at: 0,
                    target: None,
                    atk_ready: 0,
                    wander: None,
                    next_wander: 0,
                    slow_until: 0,
                    facing: 1,
                    dir: "down",
                    anim: "idle",
                    anim_until: 0,
                    moving: false,
                    returning: false,
                    dmg: HashMap::new(),
                    next_slam: 0,
                    slam_at: 0,
                });
            }
        }
        out
    }

    /// (channel, index) of a monster eid.
    pub fn mon_loc(&self, eid: u32) -> Option<(usize, usize)> {
        if eid < MON_BASE {
            return None;
        }
        let ch = ((eid - MON_BASE) / MON_STRIDE) as usize;
        let i = ((eid - MON_BASE) % MON_STRIDE) as usize;
        (ch < self.chans.len() && i < self.chans[ch].monsters.len()).then_some((ch, i))
    }

    fn nearest_monster(&self, ch: usize, x: f32, y: f32, maxd: f32) -> Option<usize> {
        let c = &self.chans[ch];
        let mut ids = Vec::new();
        c.mgrid.query(x, y, maxd, &mut ids);
        let mut best: Option<(usize, f32)> = None;
        for i in ids {
            let m = &c.monsters[i as usize];
            if m.dead {
                continue;
            }
            let d = dist(x, y, m.x, m.y);
            if d <= maxd && best.map(|b| d < b.1).unwrap_or(true) {
                best = Some((i as usize, d));
            }
        }
        best.map(|b| b.0)
    }

    /// Alive monster indices in channel `ch` within r of (x,y).
    fn monsters_in(&self, ch: usize, x: f32, y: f32, r: f32) -> Vec<usize> {
        let c = &self.chans[ch];
        let mut ids = Vec::new();
        c.mgrid.query(x, y, r, &mut ids);
        ids.into_iter()
            .map(|i| i as usize)
            .filter(|&i| {
                let m = &c.monsters[i];
                !m.dead && dist(x, y, m.x, m.y) <= r
            })
            .collect()
    }

    // ------------------------------------------------------------ monster AI

    pub fn update_monsters(&mut self, dt: f32) {
        let now = self.now;
        let data = self.data;
        let chans = &self.chans;
        // eid -> (x, y, attackable)
        let pinfo: HashMap<u32, (f32, f32, bool)> = self
            .players
            .values()
            .map(|p| (p.eid, (p.s.x, p.s.y, !p.dead && !data.maps[chans[p.ch].map].in_safe(p.s.x, p.s.y))))
            .collect();
        let mut hits: Vec<(u32, f32, usize, usize)> = vec![]; // (player, dmg, ch, monster idx)
        let mut slams: Vec<(usize, usize)> = vec![];
        let mut near: Vec<u32> = Vec::new();
        for c in 0..self.chans.len() {
            let empty = self.chans[c].players.is_empty();
            let map = &data.maps[self.chans[c].map];
            let rng = &mut self.rng;
            let ch = &mut self.chans[c];
            for i in 0..ch.monsters.len() {
                let m = &mut ch.monsters[i];
                if m.dead {
                    m.slam_at = 0;
                    if now >= m.respawn_at {
                        m.dead = false;
                        m.hp = m.def.hp;
                        m.x = m.hx;
                        m.y = m.hy;
                        m.target = None;
                        m.dmg.clear();
                        m.returning = false;
                        m.slow_until = 0;
                        m.next_slam = 0;
                    }
                    continue;
                }
                if m.slam_at != 0 && now >= m.slam_at {
                    m.slam_at = 0;
                    slams.push((c, i));
                }
                // sleep: nobody nearby → no AI at all
                if empty || (m.target.is_none() && !m.returning && !ch.active[ch.mgrid.idx(m.x, m.y)]) {
                    m.moving = false;
                    continue;
                }
                let mut m_rng: f32 = rng.gen();
                m.moving = false;
                let speed_mul = if now < m.slow_until { 0.5 } else { 1.0 };
                if let Some(t) = m.target {
                    let ok = pinfo.get(&t).map(|p| p.2).unwrap_or(false);
                    if !ok || dist(m.x, m.y, m.hx, m.hy) > LEASH {
                        m.target = None;
                        m.returning = true;
                    }
                }
                if m.target.is_none() && !m.returning && m.def.aggro > 0.0 {
                    near.clear();
                    ch.pgrid.query(m.x, m.y, m.def.aggro, &mut near);
                    let mut best: Option<(u32, f32)> = None;
                    for pid in near.iter() {
                        let Some(p) = pinfo.get(pid) else { continue };
                        if !p.2 {
                            continue;
                        }
                        let d = dist(m.x, m.y, p.0, p.1);
                        if d <= m.def.aggro && best.map(|b| d < b.1).unwrap_or(true) {
                            best = Some((*pid, d));
                        }
                    }
                    m.target = best.map(|b| b.0);
                }
                if let Some(t) = m.target {
                    let p = pinfo[&t];
                    let d = dist(m.x, m.y, p.0, p.1);
                    m.face(p.0, p.1);
                    if m.slam_at != 0 {
                        // winding up the ground slam: stand still, no basic attack
                    } else if d > m.def.range {
                        step(m, map, p.0, p.1, m.def.speed * speed_mul * dt);
                    } else if now >= m.atk_ready {
                        m.atk_ready = now + m.def.atk_cd;
                        m.anim = "atk";
                        m.anim_until = now + 400;
                        let dmg = mon_dmg(rng, m.def.atk, 1.0, 0.0); // def applied later
                        hits.push((t, dmg, c, i));
                    }
                    if m.def.boss && m.slam_at == 0 && now >= m.next_slam {
                        if m.next_slam == 0 {
                            m.next_slam = now + BOSS_SLAM_CD / 2;
                        } else {
                            // "skill" row starts now; impact (fx + damage) lands on frame 5
                            m.next_slam = now + BOSS_SLAM_CD;
                            m.anim = "skill";
                            m.anim_until = now + BOSS_SLAM_ANIM;
                            m.slam_at = now + BOSS_SLAM_WINDUP;
                        }
                    }
                } else if m.returning {
                    let (hx, hy) = (m.hx, m.hy);
                    m.face(hx, hy);
                    step(m, map, hx, hy, m.def.speed * 1.5 * dt);
                    m.hp = (m.hp + m.def.hp * 0.05 * dt * 4.0).min(m.def.hp);
                    if dist(m.x, m.y, hx, hy) < 20.0 || !m.moving {
                        m.returning = false;
                        m.hp = m.def.hp;
                        m.dmg.clear();
                    }
                } else {
                    if m.wander.is_none() && now >= m.next_wander && m.spawn_r > 0.0 {
                        if m_rng < 0.5 {
                            let a = m_rng * 4.0 * std::f32::consts::PI;
                            let r = m.spawn_r.min(140.0) * (0.3 + m_rng);
                            m.wander = Some((m.hx + a.cos() * r, m.hy + a.sin() * r));
                        }
                        m_rng = self_rand_reset(m_rng);
                        m.next_wander = now + 2000 + (m_rng * 3000.0) as u64;
                    }
                    if let Some((wx, wy)) = m.wander {
                        m.face(wx, wy);
                        step(m, map, wx, wy, m.def.speed * 0.4 * dt);
                        if dist(m.x, m.y, wx, wy) < 8.0 || !m.moving {
                            m.wander = None;
                        }
                    }
                }
            }
        }
        for (pid, raw, c, mi) in hits {
            let (mx, my, eid) = {
                let m = &self.chans[c].monsters[mi];
                (m.x, m.y, m.eid)
            };
            let info = self.players.get(&pid).map(|p| (p.st.def, p.s.x, p.s.y));
            if let Some((def, px, py)) = info {
                let dmg = (raw * 100.0 / (100.0 + def)).max(1.0).round();
                self.push_fx(c, mx, my, json!({"t": "fx", "k": "skill", "src": eid, "skill": "mon_atk", "x": px.round(), "y": py.round(), "tid": pid}));
                self.damage_player(pid, dmg);
            }
        }
        for (c, mi) in slams {
            let (mx, my, atk, eid) = {
                let m = &self.chans[c].monsters[mi];
                (m.x, m.y, m.def.atk, m.eid)
            };
            self.push_fx(c, mx, my, json!({"t": "fx", "k": "skill", "src": eid, "skill": "boss_slam", "x": mx.round(), "y": my.round(), "tid": null}));
            let map = &data.maps[self.chans[c].map];
            let mut ids = Vec::new();
            self.chans[c].pgrid.query(mx, my, BOSS_SLAM_R, &mut ids);
            let targets: Vec<(u32, f32)> = ids
                .into_iter()
                .filter_map(|pid| self.players.get(&pid))
                .filter(|p| !p.dead && !map.in_safe(p.s.x, p.s.y) && dist(mx, my, p.s.x, p.s.y) <= BOSS_SLAM_R)
                .map(|p| (p.eid, p.st.def))
                .collect();
            for (pid, def) in targets {
                let dmg = mon_dmg(&mut self.rng, atk, 1.5, def);
                self.damage_player(pid, dmg);
            }
        }
    }

    pub fn damage_player(&mut self, pid: u32, dmg: f32) {
        let now = self.now;
        let Some(p) = self.players.get_mut(&pid) else { return };
        if p.dead {
            return;
        }
        p.s.hp -= dmg;
        p.combat_until = now + 4000;
        p.gathering = None;
        if now >= p.anim_until {
            p.anim = "hurt";
            p.anim_until = now + 200;
        }
        p.dirty_lite = true;
        let (x, y, ch) = (p.s.x, p.s.y, p.ch);
        let mut died = false;
        if p.s.hp <= 0.0 {
            p.s.hp = 0.0;
            p.dead = true;
            p.input = (0.0, 0.0);
            p.riding = false;
            let lost = p.s.exp / 50;
            p.s.exp -= lost;
            p.toast(&format!("Bạn đã tử trận! Mất {lost} kinh nghiệm."), "bad");
            died = true;
        }
        if died {
            for m in self.chans[ch].monsters.iter_mut() {
                if m.target == Some(pid) {
                    m.target = None;
                    m.returning = true;
                }
            }
            let data = self.data;
            self.players.get_mut(&pid).unwrap().recalc(data);
        }
        self.push_fx(ch, x, y, json!({"t": "fx", "k": "dmg", "id": pid, "v": dmg as i64, "crit": false, "heal": false}));
    }

    // ------------------------------------------------------------ casting

    /// `cast` message: rate limit → validation (`cast_checked`) → reply. With `req` the client gets `cast_res`
    /// (ok / reason code); without it (old clients) the previous toasts are kept. Rejections never cost MP or start a cooldown.
    pub fn cast(&mut self, eid: u32, v: &Value) {
        let now = self.now;
        let req = v.get("req").filter(|r| !r.is_null()).cloned();
        let sid = vs(v, "skill").to_string();
        let Some(p) = self.players.get_mut(&eid) else { return };
        let res = if skillbar::rate_ok(&mut p.cast_win, &mut p.cast_n, now) {
            self.cast_checked(eid, v)
        } else {
            Err(skillbar::rej("rate", "Thao tác quá nhanh"))
        };
        let Some(p) = self.players.get(&eid) else { return };
        match (res, req) {
            (Ok(()), Some(r)) => {
                let cd = p.cds.get(&sid).map(|t| t.saturating_sub(now)).unwrap_or(0);
                p.send(&json!({"t": "cast_res", "req": r, "skill": sid, "ok": true, "cd": cd, "mp": p.s.mp.round() as i64}));
            }
            (Ok(()), None) => {}
            (Err(e), Some(r)) => {
                p.send(&json!({"t": "cast_res", "req": r, "skill": sid, "ok": false, "reason": e.reason, "msg": e.msg, "ms": e.ms}));
            }
            (Err(e), None) => {
                // legacy client: same toasts as before (silent for basic attack spam / unknown / dead / rate)
                let basic = self.data.skills.get(&sid).map(|s| s.basic).unwrap_or(false);
                let kind = match e.reason {
                    "locked" | "mp" => "bad",
                    "cooldown" | "no_target" | "range" if !basic => "info",
                    _ => return,
                };
                p.toast(&e.msg, kind);
            }
        }
    }

    fn cast_checked(&mut self, eid: u32, v: &Value) -> Result<(), skillbar::Reject> {
        use skillbar::rej;
        let data = self.data;
        let now = self.now;
        let sid = vs(v, "skill");
        let Some(sk) = data.skills.get(sid) else { return Err(rej("unknown", "Kỹ năng không tồn tại")) };
        let Some(p) = self.players.get(&eid) else { return Err(rej("unknown", "")) };
        let slv = p.s.skills.get(sid).copied().unwrap_or(0);
        let cd_until = p.cds.get(sid).copied().unwrap_or(0);
        skillbar::precheck(sk, &p.s.cls, p.dead, p.s.lv, slv, cd_until, p.s.mp, now)?;
        let (px, py, ch) = (p.s.x, p.s.y, p.ch);
        let (atk, crit) = (p.st.atk, p.st.crit);
        let reach = sk.range + 40.0;
        // resolve target: a given living monster of this instance must be within reach (no silent retarget)
        let tid = vu(v, "target").map(|t| t as u32);
        let given_alive = tid.and_then(|t| self.mon_loc(t)).filter(|&(c, i)| c == ch && !self.chans[c].monsters[i].dead);
        let needs_target = matches!(sk.kind.as_str(), "melee" | "single" | "dash" | "aoe_target");
        if let (true, Some((c, i))) = (needs_target, given_alive) {
            let m = &self.chans[c].monsters[i];
            if dist(px, py, m.x, m.y) > reach {
                return Err(rej("range", "Mục tiêu ngoài tầm"));
            }
        }
        let given = given_alive.map(|(_, i)| i);
        let mut center = (px, py);
        let mut target: Option<usize> = None;
        match sk.kind.as_str() {
            "melee" | "single" | "dash" => {
                target = given.or_else(|| self.nearest_monster(ch, px, py, reach));
                match target {
                    Some(i) => center = (self.chans[ch].monsters[i].x, self.chans[ch].monsters[i].y),
                    None => return Err(rej("no_target", "Không có mục tiêu trong tầm")),
                }
            }
            "aoe_target" => {
                target = given;
                if let Some(i) = target {
                    center = (self.chans[ch].monsters[i].x, self.chans[ch].monsters[i].y);
                } else if let (Some(x), Some(y)) = (vf(v, "x"), vf(v, "y")) {
                    if dist(px, py, x, y) <= reach {
                        center = (x, y);
                    } else if let Some(i) = self.nearest_monster(ch, px, py, reach) {
                        center = (self.chans[ch].monsters[i].x, self.chans[ch].monsters[i].y);
                    } else {
                        return Err(rej("range", "Ngoài tầm thi triển"));
                    }
                } else if let Some(i) = self.nearest_monster(ch, px, py, reach) {
                    center = (self.chans[ch].monsters[i].x, self.chans[ch].monsters[i].y);
                } else {
                    return Err(rej("no_target", "Không có mục tiêu trong tầm"));
                }
            }
            _ => {}
        }
        // pay & set state
        let offensive = !matches!(sk.kind.as_str(), "buff" | "heal");
        let mut dash_to: Option<(f32, f32)> = None;
        if sk.kind == "dash" {
            let (tx, ty) = center;
            let d = dist(px, py, tx, ty).max(1.0);
            let k = ((d - 40.0) / d).max(0.0);
            let (nx, ny) = (px + (tx - px) * k, py + (ty - py) * k);
            if !self.map_of(ch).blocked(nx, ny, PLAYER_R) {
                dash_to = Some((nx, ny));
            }
        }
        {
            let p = self.players.get_mut(&eid).unwrap();
            p.s.mp -= sk.mp;
            p.cds.insert(sid.to_string(), now + sk.cd);
            p.anim = if sk.basic || sk.kind == "melee" || sk.kind == "dash" { "atk" } else { "cast" };
            p.anim_until = now + 400;
            p.gathering = None;
            if center.0 != px {
                p.facing = if center.0 > px { 1 } else { -1 };
            }
            if let Some((nx, ny)) = dash_to {
                p.s.x = nx;
                p.s.y = ny;
            }
            if offensive {
                p.combat_until = now + 4000;
            }
            match sk.kind.as_str() {
                "buff" => {
                    let k = 1.0 + 0.1 * (slv - 1) as f32;
                    p.buffs.retain(|b| b.skill != sk.id);
                    p.buffs.push(Buff {
                        skill: sk.id.clone(),
                        until: now + sk.dur,
                        def_pct: sk.buff_def * k,
                        atk_pct: sk.buff_atk * k,
                        crit: sk.buff_crit * k,
                    });
                    p.recalc(data);
                }
                "heal" => {
                    let amt = (p.st.hp * sk.heal_pct / 100.0 * (1.0 + 0.12 * (slv - 1) as f32)).round();
                    p.s.hp = (p.s.hp + amt).min(p.st.hp);
                    let (x, y) = (p.s.x, p.s.y);
                    self.chans[ch].fx.push((x, y, json!({"t": "fx", "k": "dmg", "id": eid, "v": amt as i64, "crit": false, "heal": true}).to_string()));
                }
                _ => {}
            }
            p.dirty_lite = true;
        }
        let tid_json = target.map(|i| json!(self.chans[ch].monsters[i].eid)).unwrap_or(Value::Null);
        self.push_fx(
            ch,
            px,
            py,
            json!({"t": "fx", "k": "skill", "src": eid, "skill": sid, "x": center.0.round(), "y": center.1.round(), "tid": tid_json}),
        );
        if !offensive {
            return Ok(());
        }
        // collect hits
        let hits: Vec<usize> = match sk.kind.as_str() {
            "aoe_self" | "aoe_target" => {
                let (cx, cy) = if sk.kind == "aoe_self" { (px, py) } else { center };
                let mut v = self.monsters_in(ch, cx, cy, sk.radius + MON_R);
                v.truncate(12);
                v
            }
            _ => target.into_iter().collect(),
        };
        for i in hits {
            let def = self.chans[ch].monsters[i].def.def;
            let (dmg, is_crit) = calc_dmg(&mut self.rng, atk, sk.mult, slv, crit, def);
            if sk.slow {
                self.chans[ch].monsters[i].slow_until = now + 3000;
            }
            self.damage_monster(ch, i, eid, dmg, is_crit);
        }
        Ok(())
    }

    pub fn damage_monster(&mut self, ch: usize, i: usize, attacker: u32, dmg: f32, crit: bool) {
        let now = self.now;
        let m = &mut self.chans[ch].monsters[i];
        if m.dead {
            return;
        }
        m.hp -= dmg;
        *m.dmg.entry(attacker).or_insert(0.0) += dmg;
        if m.target.is_none() {
            m.target = Some(attacker);
            m.returning = false;
        }
        if now >= m.anim_until {
            m.anim = "hurt";
            m.anim_until = now + 200;
        }
        let (x, y, eid) = (m.x, m.y, m.eid);
        let dead = m.hp <= 0.0;
        self.push_fx(ch, x, y, json!({"t": "fx", "k": "dmg", "id": eid, "v": dmg as i64, "crit": crit, "heal": false}));
        if dead {
            self.kill_monster(ch, i);
        }
    }

    fn kill_monster(&mut self, ch: usize, i: usize) {
        let now = self.now;
        let data = self.data;
        let (def, mx, my, dmg_map) = {
            let m = &mut self.chans[ch].monsters[i];
            m.dead = true;
            m.hp = 0.0;
            m.died_at = now;
            m.respawn_at = now + m.def.respawn;
            m.target = None;
            (m.def, m.x, m.y, std::mem::take(&mut m.dmg))
        };
        // contributors still online & nearby
        let mut contrib: Vec<(u32, f32)> = dmg_map
            .into_iter()
            .filter(|(pid, _)| {
                self.players.get(pid).map(|p| p.ch == ch && dist(p.s.x, p.s.y, mx, my) <= DMG_SHARE_RANGE).unwrap_or(false)
            })
            .collect();
        contrib.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap_or(std::cmp::Ordering::Equal));
        for (pid, _) in &contrib {
            self.give_exp(*pid, def.exp);
            self.quest_event(*pid, "kill", &def.id, 1);
        }
        // loot to top damage dealer
        let Some(&(winner, _)) = contrib.first() else { return };
        let gold = self.rng.gen_range(def.gold.0..=def.gold.1);
        let mut got: Vec<(String, u32)> = vec![];
        for d in &def.drops {
            if self.rng.gen::<f32>() < d.chance {
                let q = self.rng.gen_range(d.min..=d.max);
                got.push((d.item.clone(), q));
            }
        }
        let p = self.players.get_mut(&winner).unwrap();
        p.s.gold += gold;
        let mut added: Vec<Value> = vec![];
        let mut lost = false;
        for (it, q) in got {
            let left = items::add(&mut p.s.bag, data, &it, q, 0);
            if left < q {
                added.push(json!([it, q - left]));
            }
            if left > 0 {
                lost = true;
            }
        }
        p.dirty = true;
        p.send(&json!({"t": "loot", "items": added, "gold": gold}));
        if lost {
            p.toast("Túi đồ đã đầy, vật phẩm bị mất!", "bad");
        }
        if def.boss {
            let (mname, num) = (&data.maps[self.chans[ch].map].name, self.chans[ch].num);
            let msg = format!("{} đã trảm {} ({}, kênh {})!", p.s.name, def.name, mname, num + 1);
            let v = json!({"t": "chat", "ch": "world", "from": "Hệ thống", "text": msg}).to_string();
            for p in self.players.values() {
                p.send_str(v.clone());
            }
        }
    }

    pub fn give_exp(&mut self, pid: u32, amount: u64) {
        let data = self.data;
        let Some(p) = self.players.get_mut(&pid) else { return };
        if p.s.lv >= MAX_LV {
            return;
        }
        p.s.exp += amount;
        let mut leveled = false;
        while p.s.lv < MAX_LV {
            let need = data.exp_table[p.s.lv as usize];
            if need == 0 || p.s.exp < need {
                break;
            }
            p.s.exp -= need;
            p.s.lv += 1;
            p.s.sp += 1;
            leveled = true;
        }
        if p.s.lv >= MAX_LV {
            p.s.exp = 0;
        }
        p.dirty_lite = true;
        if leveled {
            p.recalc(data);
            p.s.hp = p.st.hp;
            p.s.mp = p.st.mp;
            let lv = p.s.lv;
            p.toast(&format!("Lên cấp {lv}! Nhận 1 điểm kỹ năng."), "good");
            let (x, y, ch) = (p.s.x, p.s.y, p.ch);
            self.push_fx(ch, x, y, json!({"t": "fx", "k": "lvup", "id": pid}));
        }
    }
}

fn self_rand_reset(r: f32) -> f32 {
    (r * 7.31).fract()
}

/// Move monster toward (tx,ty) with wall collision; never enters the safe zone.
fn step(m: &mut Monster, map: &crate::data::MapDef, tx: f32, ty: f32, amount: f32) {
    let dx = tx - m.x;
    let dy = ty - m.y;
    let d = (dx * dx + dy * dy).sqrt();
    if d < 1.0 {
        return;
    }
    let s = amount.min(d);
    let nx = m.x + dx / d * s;
    let ny = m.y + dy / d * s;
    let mut moved = false;
    if !map.blocked(nx, m.y, MON_R) && !map.in_safe(nx, m.y) {
        m.x = nx;
        moved = true;
    }
    if !map.blocked(m.x, ny, MON_R) && !map.in_safe(m.x, ny) {
        m.y = ny;
        moved = true;
    }
    m.moving = moved;
}

fn random_point(rng: &mut impl Rng, map: &crate::data::MapDef, cx: f32, cy: f32, r: f32) -> (f32, f32) {
    for _ in 0..30 {
        let a = rng.gen_range(0.0..std::f32::consts::TAU);
        let d = if r > 0.0 { rng.gen_range(0.0..r) } else { 0.0 };
        let (x, y) = (cx + a.cos() * d, cy + a.sin() * d);
        if !map.blocked(x, y, MON_R) && !map.in_safe(x, y) {
            return (x, y);
        }
    }
    (cx, cy)
}
