//! Monsters (spawn, AI), skills/casting, damage, kills, exp and death.

use crate::data::{MonDef, MAX_LV};
use crate::items;
use crate::player::Buff;
use crate::skillbar;
use crate::world::{dist, vf, vs, vu, World, MON_BASE, MON_STRIDE, PLAYER_R};
use rand::Rng;
use serde_json::{json, Value};
use std::collections::HashMap;

const MON_R: f32 = 12.0;
const LEASH: f32 = 650.0;
/// Quái hồi sinh cách người chơi ít nhất chừng này (thử lại vài điểm trong bãi; bãi kín người thì đành mọc gần).
const RESPAWN_CLEAR: f32 = 220.0;
const DMG_SHARE_RANGE: f32 = 1500.0;
const BOSS_SLAM_CD: u64 = 8000;
const BOSS_SLAM_R: f32 = 200.0;
/// Boss slam wind-up: the "skill" row (8 frames @10 fps) hits the ground on frame 5 → damage + fx 500 ms after it starts.
const BOSS_SLAM_WINDUP: u64 = 500;
const BOSS_SLAM_ANIM: u64 = 800;
/// Phép vùng của quái: tầm tung, chu kỳ, bán kính, thời gian báo trước.
const CAST_RANGE: f32 = 340.0;
const CAST_CD: u64 = 7000;
const CAST_R: f32 = 110.0;
const CAST_WARN: u64 = 1000;
/// Gọi quân: chu kỳ, số quân tối đa còn sống quanh người gọi.
const SUMMON_CD: u64 = 15000;
const SUMMON_MAX: usize = 4;
/// Hồi máu đồng đội (mưu sĩ): chu kỳ, bán kính, % máu tối đa.
const HEAL_CD: u64 = 9000;
const HEAL_R: f32 = 300.0;
const HEAL_PCT: f32 = 0.15;
/// Bán kính nổ của quái tự nổ.
const EXPLODE_R: f32 = 130.0;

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
    /// Chase / return path (waypoints, world units) when the straight line is blocked; see `chase`.
    pub path: Vec<(f32, f32)>,
    /// Target position the path was planned for, and when.
    pub path_goal: (f32, f32),
    pub path_at: u64,
    /// Spawned by the admin web / summoned: never respawns after death.
    pub temp: bool,
    /// Next area spell (MonDef.cast) / summon (MonDef.summon); 0 = not started.
    pub next_cast: u64,
    pub next_summon: u64,
    /// Sử Ký: quái riêng của nhiệm vụ (eid người chơi, 0 = quái chung) — chỉ người này đánh / bị đánh.
    pub owner: u32,
}

impl Monster {
    pub fn anim_now(&self, now: u64) -> &'static str {
        if self.dead {
            "dead"
        } else if self.def.stealth && self.target.is_none() && !self.returning && now >= self.anim_until {
            "hide"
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
/// `cdmg` = % sát thương chí mạng cộng thêm, `pierce` = % bỏ qua phòng thủ (dòng phụ đồ chế).
fn calc_dmg(rng: &mut impl Rng, atk: f32, mult: f32, slv: u32, crit: f32, def: f32, cdmg: f32, pierce: f32) -> (f32, bool) {
    let base = atk * mult * (1.0 + 0.12 * (slv.max(1) - 1) as f32) * rng.gen_range(0.9..1.1);
    let def = def * (1.0 - pierce / 100.0).max(0.0);
    let mut d = (base - def * 0.6).max(1.0);
    let is_crit = rng.gen_range(0.0..100.0) < crit;
    if is_crit {
        d *= 1.8 + cdmg / 100.0;
    }
    (d.round(), is_crit)
}

/// Giảm sát thương nhận vào theo dòng phụ (vật lý / phép), % đã có trần ở recalc.
fn reduce(dmg: f32, red: f32) -> f32 {
    (dmg * (1.0 - red / 100.0)).max(1.0).round()
}

/// Monster → player damage uses percentage mitigation so armor never zeroes damage.
fn now_past(t: u64, now: u64, ms: u64) -> bool {
    now >= t + ms
}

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
                    path: vec![],
                    path_goal: (0.0, 0.0),
                    path_at: 0,
                    temp: false,
                    next_cast: 0,
                    next_summon: 0,
                    owner: 0,
                });
            }
        }
        out
    }

    /// Admin: spawn one extra monster of `def` near (x,y) in instance `ch` (never respawns). Returns its eid.
    pub fn spawn_temp_monster(&mut self, ch: usize, def: &'static MonDef, x: f32, y: f32) -> Option<u32> {
        // dùng lại chỗ của quái tạm đã chết (quân gọi ra chết không hồi sinh)
        if let Some(i) = self.chans[ch].monsters.iter().position(|m| m.temp && m.dead && now_past(m.died_at, self.now, 3000)) {
            let map = &self.data.maps[self.chans[ch].map];
            let (x, y) = random_point(&mut self.rng, map, x, y, 60.0);
            let eid = self.chans[ch].monsters[i].eid;
            let mut m = self.new_monsters_one(def, eid, x, y);
            m.temp = true;
            self.chans[ch].monsters[i] = m;
            return Some(eid);
        }
        let i = self.chans[ch].monsters.len();
        if i as u32 >= MON_STRIDE {
            return None;
        }
        let map = &self.data.maps[self.chans[ch].map];
        let (x, y) = random_point(&mut self.rng, map, x, y, 60.0);
        let eid = MON_BASE + ch as u32 * MON_STRIDE + i as u32;
        let mut m = self.new_monsters_one(def, eid, x, y);
        m.temp = true;
        self.chans[ch].monsters.push(m);
        Some(eid)
    }

    fn new_monsters_one(&self, def: &'static MonDef, eid: u32, x: f32, y: f32) -> Monster {
        Monster {
            eid, def, x, y, hx: x, hy: y, spawn_r: 0.0, hp: def.hp, dead: false, died_at: 0, respawn_at: 0, target: None,
            atk_ready: 0, wander: None, next_wander: 0, slow_until: 0, facing: 1, dir: "down", anim: "idle", anim_until: 0,
            moving: false, returning: false, dmg: HashMap::new(), next_slam: 0, slam_at: 0, path: vec![], path_goal: (0.0, 0.0), path_at: 0,
            temp: false, next_cast: 0, next_summon: 0, owner: 0,
        }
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
        let mut casts: Vec<(usize, usize, f32, f32)> = vec![]; // (ch, monster idx, target x, y)
        let mut summons: Vec<(usize, usize)> = vec![];
        let mut heals: Vec<(usize, usize)> = vec![];
        let mut reveals: Vec<(usize, f32, f32, u32)> = vec![];
        let mut explodes: Vec<(usize, usize)> = vec![];
        let mut near: Vec<u32> = Vec::new();
        for c in 0..self.chans.len() {
            let empty = self.chans[c].players.is_empty();
            let map = &data.maps[self.chans[c].map];
            let rng = &mut self.rng;
            let ch = &mut self.chans[c];
            // vị trí người chơi trong kênh: quái hồi sinh không mọc ngay cạnh người chơi
            let ppos: Vec<(f32, f32)> = ch.players.iter().filter_map(|e| pinfo.get(e)).map(|p| (p.0, p.1)).collect();
            // A* budget for this instance this tick (monsters without one keep their old path / go straight)
            let mut repaths = REPATH_PER_TICK;
            let mut awake: Vec<usize> = vec![];
            for i in 0..ch.monsters.len() {
                let m = &mut ch.monsters[i];
                if m.dead {
                    m.slam_at = 0;
                    if now >= m.respawn_at {
                        m.dead = false;
                        m.hp = m.def.hp;
                        // hồi sinh rải trong bãi (không chồng hết lên tâm bãi sau khi bị farm sạch)
                        let mut pt = random_point(rng, map, m.hx, m.hy, m.spawn_r * 0.85);
                        for _ in 0..6 {
                            if ppos.iter().all(|q| dist(q.0, q.1, pt.0, pt.1) > RESPAWN_CLEAR) {
                                break;
                            }
                            pt = random_point(rng, map, m.hx, m.hy, m.spawn_r * 0.85);
                        }
                        let (x, y) = pt;
                        m.x = x;
                        m.y = y;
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
                awake.push(i);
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
                        if !p.2 || (m.owner != 0 && *pid != m.owner) {
                            continue;
                        }
                        let d = dist(m.x, m.y, p.0, p.1);
                        if d <= m.def.aggro && best.map(|b| d < b.1).unwrap_or(true) {
                            best = Some((*pid, d));
                        }
                    }
                    m.target = best.map(|b| b.0);
                    if m.def.stealth && m.target.is_some() {
                        reveals.push((c, m.x, m.y, m.eid));
                    }
                }
                if let Some(t) = m.target {
                    let p = pinfo[&t];
                    let d = dist(m.x, m.y, p.0, p.1);
                    m.face(p.0, p.1);
                    // boss dưới 50% máu: giai đoạn 2 (chiêu nhanh gấp đôi)
                    let phase2 = m.def.boss && m.hp < m.def.hp * 0.5;
                    if !m.def.cast.is_empty() && m.slam_at == 0 && d <= CAST_RANGE {
                        if m.next_cast == 0 {
                            m.next_cast = now + 2000;
                        } else if now >= m.next_cast {
                            m.next_cast = now + if phase2 { CAST_CD / 2 } else { CAST_CD };
                            m.anim = if m.def.elite || m.def.boss { "skill" } else { "atk" };
                            m.anim_until = now + 600;
                            casts.push((c, i, p.0, p.1));
                        }
                    } else if m.def.heal {
                        if m.next_cast == 0 {
                            m.next_cast = now + 3000;
                        } else if now >= m.next_cast {
                            m.next_cast = now + HEAL_CD;
                            m.anim = "atk";
                            m.anim_until = now + 600;
                            heals.push((c, i));
                        }
                    }
                    if !m.def.summon.is_empty() {
                        if m.next_summon == 0 {
                            m.next_summon = now + 3000;
                        } else if now >= m.next_summon {
                            m.next_summon = now + SUMMON_CD;
                            summons.push((c, i));
                        }
                    }
                    if m.slam_at != 0 {
                        // winding up the ground slam: stand still, no basic attack
                    } else if d > m.def.range {
                        chase(m, map, p.0, p.1, m.def.speed * speed_mul * dt, now, &mut repaths);
                    } else if m.def.explode && now >= m.atk_ready {
                        explodes.push((c, i));
                    } else if now >= m.atk_ready {
                        m.atk_ready = now + m.def.atk_cd;
                        m.anim = "atk";
                        m.anim_until = now + 400;
                        let dmg = mon_dmg(rng, m.def.atk, 1.0, 0.0); // def applied later
                        hits.push((t, dmg, c, i));
                    }
                    if (m.def.boss || m.def.elite) && m.slam_at == 0 && now >= m.next_slam {
                        if m.next_slam == 0 {
                            m.next_slam = now + BOSS_SLAM_CD / 2;
                        } else {
                            // "skill" row starts now; impact (fx + damage) lands on frame 5
                            let phase2 = m.def.boss && m.hp < m.def.hp * 0.5;
                            m.next_slam = now + if phase2 { BOSS_SLAM_CD / 2 } else { BOSS_SLAM_CD };
                            m.anim = "skill";
                            m.anim_until = now + BOSS_SLAM_ANIM;
                            m.slam_at = now + BOSS_SLAM_WINDUP;
                        }
                    }
                } else if m.returning {
                    let (hx, hy) = (m.hx, m.hy);
                    m.face(hx, hy);
                    chase(m, map, hx, hy, m.def.speed * 1.5 * dt, now, &mut repaths);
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
                            let (wx, wy) = (m.hx + a.cos() * r, m.hy + a.sin() * r);
                            // không lang thang vào chỗ bị cây / đá / nhà che (người chơi farm AUTO / đánh xa phải thấy quái)
                            if !map.hidden(wx, wy) {
                                m.wander = Some((wx, wy));
                            }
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
            separate(ch, map, &awake, &mut near, &pinfo);
        }
        for (pid, raw, c, mi) in hits {
            let (mx, my, eid, proj) = {
                let m = &self.chans[c].monsters[mi];
                (m.x, m.y, m.eid, m.def.proj.as_str())
            };
            let info = self.players.get(&pid).map(|p| (p.st.def, p.s.x, p.s.y, p.st.red_phys, p.st.reflect));
            if let Some((def, px, py, red, refl)) = info {
                let dmg = reduce(raw * 100.0 / (100.0 + def), red);
                if refl > 0.0 && !self.chans[c].monsters[mi].dead {
                    self.damage_monster(c, mi, pid, (dmg * refl / 100.0).max(1.0).round(), false);
                }
                let mut fx = json!({"t": "fx", "k": "skill", "src": eid, "skill": "mon_atk", "x": px.round(), "y": py.round(), "tid": pid});
                if !proj.is_empty() {
                    fx["proj"] = json!(proj);
                }
                self.push_fx(c, mx, my, fx);
                if self.chans[c].monsters[mi].def.poison {
                    self.push_fx(c, px, py, json!({"t": "fx", "k": "skill", "src": eid, "skill": "mon_fx", "fx": "fx_mon_doc_hit", "x": px.round(), "y": py.round(), "tid": pid}));
                    self.dots.retain(|d| d.0 != pid);
                    self.dots.push((pid, (dmg * 0.2).max(1.0), self.now + 1000, 4));
                }
                self.damage_player(pid, dmg);
            }
        }
        for (c, mi) in slams {
            let (mx, my, atk, eid, sfx, elite) = {
                let m = &self.chans[c].monsters[mi];
                (m.x, m.y, m.def.atk, m.eid, m.def.skill_fx.clone(), m.def.elite)
            };
            let mut fx = json!({"t": "fx", "k": "skill", "src": eid, "skill": "boss_slam", "x": mx.round(), "y": my.round(), "tid": null});
            if !sfx.is_empty() {
                fx["fx"] = json!(sfx);
            }
            self.push_fx(c, mx, my, fx);
            let atk = if elite { atk * 0.8 } else { atk };
            let map = &data.maps[self.chans[c].map];
            let mut ids = Vec::new();
            self.chans[c].pgrid.query(mx, my, BOSS_SLAM_R, &mut ids);
            let targets: Vec<(u32, f32, f32)> = ids
                .into_iter()
                .filter_map(|pid| self.players.get(&pid))
                .filter(|p| !p.dead && !map.in_safe(p.s.x, p.s.y) && dist(mx, my, p.s.x, p.s.y) <= BOSS_SLAM_R)
                .map(|p| (p.eid, p.st.def, p.st.red_phys))
                .collect();
            for (pid, def, red) in targets {
                let dmg = reduce(mon_dmg(&mut self.rng, atk, 1.5, def), red);
                self.damage_player(pid, dmg);
            }
        }
        // phép vùng: vòng báo trước ở chỗ mục tiêu đứng, CAST_WARN ms sau mới nổ
        for (c, mi, tx, ty) in casts {
            let (eid, atk, fxn, boss) = {
                let m = &self.chans[c].monsters[mi];
                (m.eid, m.def.atk, m.def.cast.clone(), m.def.boss)
            };
            let r = if boss { CAST_R * 1.3 } else { CAST_R };
            self.push_fx(c, tx, ty, json!({"t": "fx", "k": "warn", "src": eid, "x": tx.round(), "y": ty.round(), "r": r, "ms": CAST_WARN}));
            self.aoes.push((c, tx, ty, r, atk * 1.3, now + CAST_WARN, fxn));
        }
        // gọi quân: tối đa SUMMON_MAX quân còn sống quanh người gọi
        for (c, mi) in summons {
            let (mx, my, eid, sid) = {
                let m = &self.chans[c].monsters[mi];
                (m.x, m.y, m.eid, m.def.summon.clone())
            };
            let Some(def) = data.monsters.get(&sid) else { continue };
            let alive = self.chans[c].monsters.iter().filter(|o| o.temp && !o.dead && o.def.id == sid && dist(o.x, o.y, mx, my) < 600.0).count();
            if alive >= SUMMON_MAX {
                continue;
            }
            self.push_fx(c, mx, my, json!({"t": "fx", "k": "skill", "src": eid, "skill": "mon_fx", "fx": "fx_mon_trieu_hoi", "x": mx.round(), "y": my.round(), "tid": null}));
            for _ in 0..(SUMMON_MAX - alive).min(2) {
                self.spawn_temp_monster(c, def, mx, my);
            }
        }
        // mưu sĩ: hồi HEAL_PCT máu cho quái còn sống quanh mình (kể cả chính nó)
        for (c, mi) in heals {
            let (mx, my, eid) = {
                let m = &self.chans[c].monsters[mi];
                (m.x, m.y, m.eid)
            };
            let ids = self.monsters_in(c, mx, my, HEAL_R);
            for j in ids {
                let o = &mut self.chans[c].monsters[j];
                let amt = (o.def.hp * HEAL_PCT).round();
                if o.hp < o.def.hp {
                    o.hp = (o.hp + amt).min(o.def.hp);
                    let (ox, oy, oe) = (o.x, o.y, o.eid);
                    self.chans[c].fx.push((ox, oy, json!({"t": "fx", "k": "dmg", "id": oe, "v": amt as i64, "crit": false, "heal": true}).to_string()));
                }
            }
            self.push_fx(c, mx, my, json!({"t": "fx", "k": "skill", "src": eid, "skill": "mon_fx", "fx": "fx_mon_hoi_mau", "x": mx.round(), "y": my.round(), "tid": null}));
        }
        for (c, x, y, eid) in reveals {
            self.push_fx(c, x, y, json!({"t": "fx", "k": "skill", "src": eid, "skill": "mon_fx", "fx": "fx_mon_khoi", "x": x.round(), "y": y.round(), "tid": null}));
        }
        // tự nổ: nổ ngay tại chỗ (vùng EXPLODE_R), quái chết không cho EXP / đồ
        for (c, mi) in explodes {
            let (x, y, atk) = {
                let m = &mut self.chans[c].monsters[mi];
                if m.dead {
                    continue;
                }
                m.dmg.clear();
                (m.x, m.y, m.def.atk)
            };
            self.aoes.push((c, x, y, EXPLODE_R, atk * 2.5, now, "fx_mon_hoa_thuyen_no".into()));
            self.kill_monster(c, mi);
        }
        self.tick_aoes_dots();
    }

    /// Nổ phép vùng đã tới giờ, trừ máu độc theo nhịp.
    fn tick_aoes_dots(&mut self) {
        let now = self.now;
        let data = self.data;
        let due: Vec<(usize, f32, f32, f32, f32, u64, String)> = {
            let (d, keep): (Vec<_>, Vec<_>) = std::mem::take(&mut self.aoes).into_iter().partition(|a| now >= a.5);
            self.aoes = keep;
            d
        };
        for (c, x, y, r, raw, _, fxn) in due {
            if c >= self.chans.len() {
                continue;
            }
            self.push_fx(c, x, y, json!({"t": "fx", "k": "skill", "src": null, "skill": "mon_fx", "fx": fxn, "x": x.round(), "y": y.round(), "tid": null}));
            let map = &data.maps[self.chans[c].map];
            let mut ids = Vec::new();
            self.chans[c].pgrid.query(x, y, r, &mut ids);
            let targets: Vec<(u32, f32, f32)> = ids
                .into_iter()
                .filter_map(|pid| self.players.get(&pid))
                .filter(|p| p.ch == c && !p.dead && !map.in_safe(p.s.x, p.s.y) && dist(x, y, p.s.x, p.s.y) <= r)
                .map(|p| (p.eid, p.st.def, p.st.red_mag))
                .collect();
            for (pid, def, red) in targets {
                let dmg = reduce(mon_dmg(&mut self.rng, raw, 1.0, def), red);
                self.damage_player(pid, dmg);
            }
        }
        let mut ticks: Vec<(u32, f32)> = vec![];
        for d in self.dots.iter_mut() {
            if now >= d.2 && d.3 > 0 {
                ticks.push((d.0, d.1));
                d.2 = now + 1000;
                d.3 -= 1;
            }
        }
        self.dots.retain(|d| d.3 > 0);
        for (pid, dmg) in ticks {
            let alive = self.players.get(&pid).map(|p| !p.dead).unwrap_or(false);
            if alive {
                self.damage_player(pid, dmg.round());
            }
        }
    }

    pub fn damage_player(&mut self, pid: u32, dmg: f32) {
        self.damage_player_by(pid, dmg, None, false);
    }

    /// Damage a player; `by` = attacking player (PvP: combat lock, kill credit, PvP death penalty).
    pub fn damage_player_by(&mut self, pid: u32, dmg: f32, by: Option<u32>, crit: bool) {
        let now = self.now;
        let lock_ms = self.cfg.pk_combat_lock_ms;
        let Some(p) = self.players.get(&pid) else { return };
        if p.dead || p.god {
            return;
        }
        let dies = p.s.hp - dmg <= 0.0;
        let victim_red = p.pk_red();
        let lost = if dies { self.death_exp_loss(p, by.is_some()) } else { 0 };
        let killer_name = by.and_then(|k| self.players.get(&k)).map(|k| k.s.name.clone());
        if let Some(k) = by.and_then(|k| self.players.get_mut(&k)) {
            k.pvp_until = now + lock_ms;
            k.combat_until = now + 4000;
        }
        let p = self.players.get_mut(&pid).unwrap();
        p.s.hp -= dmg;
        p.combat_until = now + 4000;
        if by.is_some() {
            p.pvp_until = now + lock_ms;
        }
        p.gathering = None;
        if now >= p.anim_until {
            p.anim = "hurt";
            p.anim_until = now + 200;
        }
        p.dirty_lite = true;
        let (x, y, ch) = (p.s.x, p.s.y, p.ch);
        if dies {
            p.s.hp = 0.0;
            p.dead = true;
            p.input = (0.0, 0.0);
            p.riding = false;
            p.s.exp -= lost;
            p.killed_by = killer_name;
            p.dirty = true;
            p.toast(&format!("Bạn đã tử trận! Mất {lost} kinh nghiệm."), "bad");
        }
        if dies {
            for m in self.chans[ch].monsters.iter_mut() {
                if m.target == Some(pid) {
                    m.target = None;
                    m.returning = true;
                }
            }
            let data = self.data;
            self.players.get_mut(&pid).unwrap().recalc(data);
            if let Some(k) = by {
                self.pk_kill(k, pid, victim_red);
            }
        }
        self.push_fx(ch, x, y, json!({"t": "fx", "k": "dmg", "id": pid, "v": dmg as i64, "crit": crit, "heal": false}));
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
                    "pvp_off" | "safe_zone" => "info",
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
        let (atk, crit, cdmg, pierce) = (p.st.atk, p.st.crit, p.st.crit_dmg, p.st.pierce);
        // dòng phụ "Cộng cấp kỹ năng": tính như kỹ năng cao hơn khi ra đòn
        let slv_eff = slv + p.st.skill.round() as u32;
        let magic = p.s.cls == "muu";
        let reach = sk.range + 40.0;
        // resolve target: a given living monster of this instance must be within reach (no silent retarget)
        let tid = vu(v, "target").map(|t| t as u32);
        let needs_target = matches!(sk.kind.as_str(), "melee" | "single" | "dash" | "aoe_target");
        // explicit player target (PK): must be attackable — never falls back to another target
        let mut ptarget: Option<u32> = None;
        if let Some(t) = tid.filter(|t| self.players.contains_key(t)) {
            if needs_target {
                self.pvp_check(eid, t)?;
                let q = &self.players[&t];
                if dist(px, py, q.s.x, q.s.y) > reach {
                    return Err(rej("range", "Mục tiêu ngoài tầm"));
                }
                ptarget = Some(t);
            }
        }
        let given_alive = tid.and_then(|t| self.mon_loc(t)).filter(|&(c, i)| c == ch && !self.chans[c].monsters[i].dead);
        if let (true, Some((c, i))) = (needs_target, given_alive) {
            let m = &self.chans[c].monsters[i];
            if dist(px, py, m.x, m.y) > reach {
                return Err(rej("range", "Mục tiêu ngoài tầm"));
            }
        }
        let given = given_alive.map(|(_, i)| i);
        let mut center = (px, py);
        let mut target: Option<usize> = None;
        if let Some(t) = ptarget {
            center = (self.players[&t].s.x, self.players[&t].s.y);
        } else {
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
        let tid_json = match (ptarget, target) {
            (Some(t), _) => json!(t),
            (None, Some(i)) => json!(self.chans[ch].monsters[i].eid),
            _ => Value::Null,
        };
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
        // PvP hits: the explicit player target, or flagged players inside an AOE (only if both may fight)
        let phits: Vec<u32> = match sk.kind.as_str() {
            "aoe_self" | "aoe_target" => {
                let (cx, cy) = if sk.kind == "aoe_self" { (px, py) } else { center };
                let mut ids = Vec::new();
                self.chans[ch].pgrid.query(cx, cy, sk.radius + PLAYER_R, &mut ids);
                ids.retain(|&q| {
                    self.players.get(&q).map(|o| dist(cx, cy, o.s.x, o.s.y) <= sk.radius + PLAYER_R).unwrap_or(false) && self.pvp_check(eid, q).is_ok()
                });
                ids.truncate(12);
                ids
            }
            _ => ptarget.into_iter().collect(),
        };
        let dmg_mul = self.players.get(&eid).map(|p| p.dmg_mul).unwrap_or(1.0);
        for q in phits {
            let (def, red, refl) = {
                let o = &self.players[&q].st;
                (o.def, if magic { o.red_mag } else { o.red_phys }, o.reflect)
            };
            let (dmg, is_crit) = calc_dmg(&mut self.rng, atk, sk.mult, slv_eff, crit, def, cdmg, pierce);
            let dmg = reduce(dmg * dmg_mul * crate::pk::PVP_DMG_PCT / 100.0, red);
            self.damage_player_by(q, dmg, Some(eid), is_crit);
            if refl > 0.0 {
                // phản sát thương: không tính là PK của người bị đánh, không phản lại lần nữa
                self.damage_player(eid, (dmg * refl / 100.0).max(1.0).round());
            }
        }
        for i in hits {
            let def = self.chans[ch].monsters[i].def.def;
            let (dmg, is_crit) = calc_dmg(&mut self.rng, atk, sk.mult, slv_eff, crit, def, cdmg, pierce);
            let dmg = (dmg * dmg_mul).round();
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
        if m.dead || (m.owner != 0 && m.owner != attacker) {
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

    pub(crate) fn kill_monster(&mut self, ch: usize, i: usize) {
        let now = self.now;
        let data = self.data;
        let (def, mx, my, dmg_map) = {
            let m = &mut self.chans[ch].monsters[i];
            m.dead = true;
            m.hp = 0.0;
            m.died_at = now;
            m.respawn_at = if m.temp { u64::MAX } else { now + (m.def.respawn as f32 * self.cfg.respawn_mul.max(0.0)) as u64 };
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
            self.give_exp(*pid, (def.exp as f64 * self.cfg.exp_mul.max(0.0) as f64).round() as u64);
            self.quest_event(*pid, "kill", &def.id, 1);
        }
        // loot to top damage dealer
        let Some(&(winner, _)) = contrib.first() else { return };
        let gold = (self.rng.gen_range(def.gold.0..=def.gold.1) as f64 * self.cfg.gold_mul.max(0.0) as f64).round() as u64;
        let drop_mul = self.cfg.drop_mul.max(0.0);
        let mut got: Vec<(String, u32)> = vec![];
        for d in &def.drops {
            // vật phẩm nhiệm vụ chỉ rơi khi người nhận đồ đang làm nhiệm vụ gom món đó và còn thiếu (không rơi thừa)
            let is_quest = data.items.get(&d.item).is_some_and(|it| it.kind == "quest");
            let need = if is_quest {
                let have: u32 = got.iter().filter(|(it, _)| *it == d.item).map(|(_, q)| *q).sum();
                self.players.get(&winner).map(|p| quest_item_need(data, &p.s, &d.item).saturating_sub(have)).unwrap_or(0)
            } else {
                u32::MAX
            };
            if need == 0 {
                continue;
            }
            if self.rng.gen::<f32>() < d.chance * drop_mul {
                let q = self.rng.gen_range(d.min..=d.max).min(need);
                got.push((d.item.clone(), q));
            }
        }
        // trang bị không rơi (chỉ chế tạo): quái rơi nguyên liệu sơ cấp đúng cấp vùng (craft.rs)
        let rolls = if drop_mul >= 1.0 { (drop_mul.round() as u32).min(5) } else { 1 };
        for _ in 0..rolls {
            if drop_mul >= 1.0 || self.rng.gen::<f32>() < drop_mul {
                got.extend(crate::craft::mon_loot(&mut self.rng, def.lv, def.boss));
            }
        }
        let p = self.players.get_mut(&winner).unwrap();
        p.s.gold += gold;
        let mut added: Vec<Value> = vec![];
        // tắt tự lượm → mọi món nằm đất; túi đầy → phần thừa nằm đất (không mất)
        let mut to_ground: Vec<(String, u32)> = vec![];
        let auto = !p.s.no_auto_loot;
        for (it, q) in got {
            let left = if auto { items::add(&mut p.s.bag, data, &it, q, 0) } else { q };
            if left < q {
                added.push(json!([it, q - left]));
            }
            if left > 0 {
                to_ground.push((it, left));
            }
        }
        p.dirty = true;
        p.send(&json!({"t": "loot", "items": added, "gold": gold}));
        if auto && !to_ground.is_empty() {
            p.toast("Túi đồ đã đầy — đồ rớt nằm dưới đất, dọn túi rồi nhặt", "bad");
        }
        let owner = p.s.name.clone();
        for (it, q) in to_ground {
            self.ground_add(ch, &it, q, 0, mx, my, &owner);
        }
        if def.boss {
            let (mname, num) = (&data.maps[self.chans[ch].map].name, self.chans[ch].num);
            let msg = format!("{} đã trảm {} ({}, kênh {})!", owner, def.name, mname, num + 1);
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
        let leveled = apply_exp(data, &mut p.s, amount);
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

/// Adds exp to a save, levelling up (+1 skill point per level) up to MAX_LV. Returns true if it levelled.
pub fn apply_exp(data: &crate::data::Data, s: &mut crate::player::PlayerSave, amount: u64) -> bool {
    if s.lv >= MAX_LV {
        return false;
    }
    s.exp += amount;
    let mut leveled = false;
    while s.lv < MAX_LV {
        let need = data.exp_table[s.lv as usize];
        if need == 0 || s.exp < need {
            break;
        }
        s.exp -= need;
        s.lv += 1;
        s.sp += 1;
        leveled = true;
    }
    if s.lv >= MAX_LV {
        s.exp = 0;
    }
    leveled
}

fn self_rand_reset(r: f32) -> f32 {
    (r * 7.31).fract()
}

/// Max A* searches per instance per tick (monster chase / return). 20 Hz × 8 = 160/s per instance at most.
const REPATH_PER_TICK: u32 = 8;
/// Node expansions per monster A* (a few hundred cells around an obstacle is plenty; caps the worst case).
const MON_ASTAR_BUDGET: usize = 1500;
/// Re-plan when the target moved this far from where the path was planned, or after this long.
const REPATH_DIST: f32 = 64.0;
const REPATH_MS: u64 = 2000;

/// Move monster toward (tx,ty) with collision (sliding); never enters the safe zone.
fn step(m: &mut Monster, map: &crate::data::MapDef, tx: f32, ty: f32, amount: f32) {
    let dx = tx - m.x;
    let dy = ty - m.y;
    let d = (dx * dx + dy * dy).sqrt();
    if d < 1.0 {
        return;
    }
    let (nx, ny, moved) = crate::nav::slide(m.x, m.y, dx / d, dy / d, amount.min(d), &|x, y| map.blocked(x, y, MON_R) || map.in_safe(x, y), &|x, y| map.col.round_at(x, y, MON_R));
    m.x = nx;
    m.y = ny;
    m.moving = moved;
}

/// Chase (tx, ty): straight while the nav grid has line of sight, otherwise follow an A* path around obstacles
/// (re-planned when the target moves > REPATH_DIST or every REPATH_MS, never more than `budget` searches per tick).
pub fn chase(m: &mut Monster, map: &crate::data::MapDef, tx: f32, ty: f32, amount: f32, now: u64, budget: &mut u32) {
    let nav = &map.nav;
    let no_safe = |c: crate::nav::Cell| {
        let (x, y) = nav.centre(c);
        map.in_safe(x, y)
    };
    if m.path.is_empty() && nav.los((m.x, m.y), (tx, ty), MON_R * 0.6, &no_safe) {
        step(m, map, tx, ty, amount);
        if m.moving {
            return;
        }
        // grid says clear but the body (radius > grid agent) is caught on a corner → plan around it
    } else if !m.path.is_empty() && nav.los((m.x, m.y), (tx, ty), MON_R * 0.6, &no_safe) && dist(m.x, m.y, tx, ty) < 200.0 {
        m.path.clear();
        step(m, map, tx, ty, amount);
        if m.moving {
            return;
        }
    }
    let stale = m.path.is_empty() || dist(m.path_goal.0, m.path_goal.1, tx, ty) > REPATH_DIST || now >= m.path_at + REPATH_MS;
    if stale && *budget > 0 {
        *budget -= 1;
        m.path = nav.find_path((m.x, m.y), (tx, ty), MON_ASTAR_BUDGET, &no_safe).pts;
        m.path_goal = (tx, ty);
        m.path_at = now;
    }
    while m.path.len() > 1 && dist(m.x, m.y, m.path[0].0, m.path[0].1) < 12.0 {
        m.path.remove(0);
    }
    let (wx, wy) = m.path.first().copied().unwrap_or((tx, ty));
    step(m, map, wx, wy, amount);
}

/// Soft separation: awake monsters closer than 2·MON_R push each other apart a little (never into obstacles),
/// and step off players they overlap,
/// so packs don't stack on one spot or lock each other in a corridor.
fn separate(ch: &mut crate::world::Channel, map: &crate::data::MapDef, awake: &[usize], near: &mut Vec<u32>, pinfo: &HashMap<u32, (f32, f32, bool)>) {
    let min_d = MON_R * 2.0;
    // players are never pushed (no body-blocking / griefing); a monster standing on a player steps off instead
    let min_p = MON_R + PLAYER_R;
    for &i in awake {
        let (x, y) = (ch.monsters[i].x, ch.monsters[i].y);
        near.clear();
        ch.mgrid.query(x, y, min_d, near);
        let (mut px, mut py) = (0.0f32, 0.0f32);
        for &j in near.iter() {
            let j = j as usize;
            if j == i || j >= ch.monsters.len() || ch.monsters[j].dead {
                continue;
            }
            let (ox, oy) = (ch.monsters[j].x, ch.monsters[j].y);
            let (dx, dy) = (x - ox, y - oy);
            let d = (dx * dx + dy * dy).sqrt();
            if d >= min_d {
                continue;
            }
            let (ux, uy) = if d > 0.01 { (dx / d, dy / d) } else if i < j { (1.0, 0.0) } else { (-1.0, 0.0) };
            let k = (min_d - d) * 0.25;
            px += ux * k;
            py += uy * k;
        }
        near.clear();
        ch.pgrid.query(x, y, min_p, near);
        for pid in near.iter() {
            let Some(&(ox, oy, _)) = pinfo.get(pid) else { continue };
            let (dx, dy) = (x - ox, y - oy);
            let d = (dx * dx + dy * dy).sqrt();
            if d >= min_p || d < 0.01 {
                continue;
            }
            let k = (min_p - d) * 0.3;
            px += dx / d * k;
            py += dy / d * k;
        }
        let l = (px * px + py * py).sqrt();
        if l < 0.05 {
            continue;
        }
        let s = l.min(3.0) / l;
        let (nx, ny) = (x + px * s, y + py * s);
        if !map.blocked(nx, ny, MON_R) && !map.in_safe(nx, ny) {
            ch.monsters[i].x = nx;
            ch.monsters[i].y = ny;
        }
    }
}

/// Điểm mọc trong bãi: ưu tiên chỗ thoáng, nhìn thấy được (`MapDef::spawn_ok`: không bị cây / đá / nhà che,
/// không sát NPC / điểm khai thác); bãi chật quá thì nới về "không chạm vật, ngoài thành".
fn random_point(rng: &mut impl Rng, map: &crate::data::MapDef, cx: f32, cy: f32, r: f32) -> (f32, f32) {
    for strict in [true, false] {
        for _ in 0..30 {
            let a = rng.gen_range(0.0..std::f32::consts::TAU);
            let d = if r > 0.0 { rng.gen_range(0.0..r) } else { 0.0 };
            let (x, y) = (cx + a.cos() * d, cy + a.sin() * d);
            let ok = if strict { map.spawn_ok(x, y, MON_R) } else { !map.blocked(x, y, MON_R) && !map.in_safe(x, y) };
            if ok {
                return (x, y);
            }
        }
    }
    (cx, cy)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn mon(def: &'static MonDef, x: f32, y: f32) -> Monster {
        Monster {
            eid: 1, def, x, y, hx: x, hy: y, spawn_r: 0.0, hp: def.hp, dead: false, died_at: 0, respawn_at: 0, target: None,
            atk_ready: 0, wander: None, next_wander: 0, slow_until: 0, facing: 1, dir: "down", anim: "idle", anim_until: 0,
            moving: false, returning: false, dmg: HashMap::new(), next_slam: 0, slam_at: 0, path: vec![], path_goal: (0.0, 0.0), path_at: 0, temp: false,
            next_cast: 0, next_summon: 0, owner: 0,
        }
    }

    /// Chase from one side of an obstacle to the other: never inside an obstacle, gets there, few A* searches.
    fn run_chase(map: &crate::data::MapDef, def: &'static MonDef, from: (f32, f32), to: (f32, f32)) -> (bool, u32) {
        // điểm thử có thể rơi vào thân nhà / tán cây (va chạm phủ cả thân): dời ra chỗ trống gần nhất cùng phía
        let free = |(x, y): (f32, f32)| -> (f32, f32) {
            for r in (0..400).step_by(8) {
                for dx in [0.0, -1.0, 1.0] {
                    let (px, py) = (x + dx * r as f32, y);
                    if !map.blocked(px, py, MON_R) {
                        return (px, py);
                    }
                }
            }
            (x, y)
        };
        let (from, to) = (free(from), free(to));
        let mut m = mon(def, from.0, from.1);
        let mut searches = 0;
        for t in 0..600u64 {
            let mut budget = REPATH_PER_TICK;
            chase(&mut m, map, to.0, to.1, def.speed * 0.05, t * 50, &mut budget);
            searches += REPATH_PER_TICK - budget;
            assert!(!map.blocked(m.x, m.y, MON_R), "monster inside an obstacle at ({}, {})", m.x, m.y);
            if dist(m.x, m.y, to.0, to.1) < 30.0 {
                return (true, searches);
            }
        }
        println!("chase stuck at ({}, {}) path {:?}", m.x, m.y, m.path);
        (false, searches)
    }

    #[test]
    fn monster_chases_around_rock_house_and_fence() {
        let data: &'static crate::data::Data = Box::leak(Box::new(crate::data::Data::new()));
        for (id, d) in &data.monsters {
            let (ok, _) = run_chase(&data.maps[data.map_idx("trai_khan_vang").unwrap()], d, (1300.0, 1230.0), (1300.0, 1360.0));
            assert!(ok, "{id} (speed {}) around the fence", d.speed);
        }
        let def = &data.monsters["soi_xam"];
        let map_of = |id: &str| &data.maps[data.map_idx(id).unwrap()];
        // rock wall on rung_dong [3000,1300,120,80]: west → east
        let (ok, n) = run_chase(map_of("rung_dong"), def, (2960.0, 1340.0), (3160.0, 1340.0));
        assert!(ok, "around the rock");
        assert!(n <= 10, "too many A* searches: {n}");
        // town map (outside the safe walls): rock [3950,2950,120,80] north → south
        let (ok, _) = run_chase(map_of("trac_quan"), def, (4010.0, 2920.0), (4010.0, 3060.0));
        assert!(ok, "around the town-map rock");
        // monsters never path into the safe town: target inside → stops outside, never enters
        let town = map_of("trac_quan");
        let mut m = mon(def, 1100.0, 1800.0);
        for t in 0..300u64 {
            let mut b = REPATH_PER_TICK;
            chase(&mut m, town, 1700.0, 1800.0, def.speed * 0.05, t * 50, &mut b);
            assert!(!town.in_safe(m.x, m.y));
        }
        // trai_khan_vang palisade [1100,1280,400,30]: north → south
        let (ok, _) = run_chase(map_of("trai_khan_vang"), def, (1300.0, 1230.0), (1300.0, 1360.0));
        assert!(ok, "around the fence");
    }
}

/// Số vật phẩm nhiệm vụ `item` người chơi còn thiếu: nhiều nhất trong các nhiệm vụ gom ("collect") đang nhận
/// có mục tiêu là món đó (cần − đang có trong túi). 0 = không cần → quái không rơi.
pub fn quest_item_need(data: &crate::data::Data, s: &crate::player::PlayerSave, item: &str) -> u32 {
    let have = crate::items::count(&s.bag, item);
    s.quests_active
        .iter()
        .filter_map(|q| data.quests.get(&q.id))
        .filter(|d| d.kind == "collect" && d.target == item)
        .map(|d| d.count.saturating_sub(have))
        .max()
        .unwrap_or(0)
}

#[cfg(test)]
mod quest_drop_tests {
    use super::quest_item_need;
    use crate::data::Data;
    use crate::player::{PlayerSave, QuestProg};

    #[test]
    fn quest_item_only_when_needed() {
        let d = Data::new();
        let mut s = PlayerSave::default();
        s.bag.resize(crate::player::BAG_SIZE, None);
        // chưa nhận q7 (gom 10 Khăn Vàng) → không cần
        assert_eq!(quest_item_need(&d, &s, "khan_vang"), 0);
        s.quests_active.push(QuestProg { id: "q7".into(), prog: 0 });
        assert_eq!(quest_item_need(&d, &s, "khan_vang"), 10);
        crate::items::add(&mut s.bag, &d, "khan_vang", 7, 0);
        assert_eq!(quest_item_need(&d, &s, "khan_vang"), 3);
        crate::items::add(&mut s.bag, &d, "khan_vang", 3, 0);
        assert_eq!(quest_item_need(&d, &s, "khan_vang"), 0, "đủ rồi → thôi rơi");
    }
}
