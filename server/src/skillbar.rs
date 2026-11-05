//! Skill bar: cast validation helpers (reason codes, rate limit), per-character slot config (order / per-slot auto /
//! auto target mode), cooldown persistence across relog, and derived skill metadata for `defs`. See docs/AUTO_BATTLE.md.

use crate::data::{Data, SkillDef};
use crate::player::Player;
use crate::world::{vs, World};
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::collections::BTreeMap;

/// Max `cast` messages per player per window (extra ones are rejected with reason `rate`, nothing else happens).
pub const CAST_RATE_MAX: u32 = 8;
pub const CAST_RATE_WINDOW_MS: u64 = 1000;
pub const AUTO_MODES: [&str; 4] = ["nearest", "lowest_hp", "keep", "in_range"];

/// Per-character skill bar config (stored inside `PlayerSave` JSON → no DB migration needed).
#[derive(Serialize, Deserialize, Clone, Debug, Default, PartialEq)]
#[serde(default)]
pub struct SkillBarCfg {
    /// The class's 4 non-basic skill ids in slot order (slot 1 first).
    pub order: Vec<String>,
    /// Per-skill "use in AUTO" flag (missing = on).
    pub auto: BTreeMap<String, bool>,
    /// Auto target mode: nearest | lowest_hp | keep | in_range.
    pub mode: String,
}

/// Why a cast was refused: (reason code, Vietnamese message).
#[derive(Debug, Clone, PartialEq)]
pub struct Reject {
    pub reason: &'static str,
    pub msg: String,
    /// For `cooldown`: ms left.
    pub ms: u64,
}

pub fn rej(reason: &'static str, msg: &str) -> Reject {
    Reject { reason, msg: msg.into(), ms: 0 }
}

/// Pure pre-target checks (no side effects): alive, unlock level + learned, cooldown, MP.
pub fn precheck(sk: &SkillDef, cls: &str, dead: bool, lv: u32, slv: u32, cd_until: u64, mp: f32, now: u64) -> Result<(), Reject> {
    if sk.cls != cls {
        return Err(rej("unknown", "Kỹ năng không thuộc hệ của bạn"));
    }
    if dead {
        return Err(rej("dead", "Đã tử trận"));
    }
    if lv < sk.unlock {
        return Err(rej("locked", &format!("{} mở ở cấp {}", sk.name, sk.unlock)));
    }
    if slv == 0 {
        return Err(rej("locked", &format!("Chưa học {} (dùng điểm kỹ năng)", sk.name)));
    }
    if cd_until > now {
        let ms = cd_until - now;
        return Err(Reject { reason: "cooldown", msg: format!("{} đang hồi ({:.1}s)", sk.name, ms as f32 / 1000.0), ms });
    }
    if mp < sk.mp {
        return Err(rej("mp", "Không đủ nội lực"));
    }
    Ok(())
}

/// Fixed-window rate limiter: returns true if this cast message is allowed.
pub fn rate_ok(win_start: &mut u64, n: &mut u32, now: u64) -> bool {
    if now >= *win_start + CAST_RATE_WINDOW_MS {
        *win_start = now;
        *n = 0;
    }
    *n += 1;
    *n <= CAST_RATE_MAX
}

/// The class's non-basic skills in data order (= the 4 slot skills).
pub fn class_slots(data: &Data, cls: &str) -> Vec<String> {
    data.skill_order
        .iter()
        .filter(|id| data.skills.get(*id).map(|s| s.cls == cls && !s.basic).unwrap_or(false))
        .cloned()
        .collect()
}

/// Normalised config: order = permutation of the class slots (unknown ids dropped, missing appended), mode valid.
pub fn normalize(cfg: &SkillBarCfg, slots: &[String]) -> SkillBarCfg {
    let mut order: Vec<String> = vec![];
    for id in &cfg.order {
        if slots.contains(id) && !order.contains(id) {
            order.push(id.clone());
        }
    }
    for id in slots {
        if !order.contains(id) {
            order.push(id.clone());
        }
    }
    let auto = slots.iter().map(|id| (id.clone(), cfg.auto.get(id).copied().unwrap_or(true))).collect();
    let mode = if AUTO_MODES.contains(&cfg.mode.as_str()) { cfg.mode.clone() } else { "nearest".into() };
    SkillBarCfg { order, auto, mode }
}

/// Derived fields for `defs.skills.<id>` (spec fields mapped from existing data; no IDs renamed).
pub fn skill_meta(s: &SkillDef) -> Value {
    let target_type = match s.kind.as_str() {
        "melee" | "single" | "dash" => "enemy",
        "aoe_target" => "area",
        "aoe_self" => "self_area",
        _ => "self",
    };
    let damage_type = match s.kind.as_str() {
        "buff" | "heal" => "none",
        _ if s.cls == "muu" => "magic",
        _ => "physical",
    };
    let animation = if s.basic || matches!(s.kind.as_str(), "melee" | "dash") || s.cls == "chien" { "atk" } else { "cast" };
    json!({
        "skill_id": s.id, "icon": format!("skill_{}", s.id), "type": if s.basic { "basic" } else { "active" },
        "damage_type": damage_type, "mana_cost": s.mp as i64, "cooldown": s.cd, "cast_time": 0,
        "target_type": target_type, "animation": animation, "effect_id": s.id, "unlock_level": s.unlock,
    })
}

fn unix_ms() -> u64 {
    std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_millis() as u64).unwrap_or(0)
}

impl World {
    pub fn skill_bar_json(&self, p: &Player) -> Value {
        let cfg = normalize(&p.s.skill_bar, &class_slots(self.data, &p.s.cls));
        json!({"order": cfg.order, "auto": cfg.auto, "mode": cfg.mode})
    }

    /// `skill_bar_set {order?, auto?, mode?}` — partial update, normalised, saved with the character.
    pub fn skill_bar_set(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let Some(p) = self.players.get_mut(&eid) else { return };
        let slots = class_slots(data, &p.s.cls);
        let mut cfg = normalize(&p.s.skill_bar, &slots);
        if let Some(o) = v["order"].as_array() {
            let order: Vec<String> = o.iter().filter_map(|x| x.as_str().map(String::from)).collect();
            // must be exactly a permutation of the class slots, otherwise ignored
            let mut a = order.clone();
            let mut b = slots.clone();
            a.sort();
            b.sort();
            if a != b {
                return p.toast("Thứ tự ô kỹ năng không hợp lệ", "bad");
            }
            cfg.order = order;
        }
        if let Some(m) = v["auto"].as_object() {
            for (k, val) in m {
                if let (true, Some(on)) = (slots.contains(k), val.as_bool()) {
                    cfg.auto.insert(k.clone(), on);
                }
            }
        }
        let mode = vs(v, "mode");
        if !mode.is_empty() {
            if !AUTO_MODES.contains(&mode) {
                return p.toast("Chế độ tự đánh không hợp lệ", "bad");
            }
            cfg.mode = mode.into();
        }
        p.s.skill_bar = normalize(&cfg, &slots);
        p.dirty = true;
    }

    /// On logout: remember running cooldowns as unix ms (so relogging doesn't reset them).
    pub fn stash_cds(p: &mut Player, now: u64) {
        let base = unix_ms();
        p.s.cd_ready = p.cds.iter().filter(|(_, t)| **t > now).map(|(k, t)| (k.clone(), base + (t - now))).collect();
    }

    /// On login: restore cooldowns saved by `stash_cds`.
    pub fn restore_cds(p: &mut Player, now: u64) {
        let base = unix_ms();
        for (k, t) in std::mem::take(&mut p.s.cd_ready) {
            if t > base {
                p.cds.insert(k, now + (t - base).min(600_000));
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn data() -> &'static Data {
        Box::leak(Box::new(Data::new()))
    }

    #[test]
    fn every_class_has_four_slot_skills_with_meta() {
        let d = data();
        for cls in ["chien", "muu", "cung"] {
            let s = class_slots(d, cls);
            assert_eq!(s.len(), 4, "{cls}");
            for id in &s {
                let m = skill_meta(&d.skills[id]);
                for k in ["skill_id", "icon", "type", "damage_type", "mana_cost", "cooldown", "cast_time", "target_type", "animation", "effect_id", "unlock_level"] {
                    assert!(!m[k].is_null(), "{id}.{k}");
                }
            }
        }
    }

    #[test]
    fn precheck_reasons() {
        let d = data();
        let c1 = &d.skills["c_1"];
        let c2 = &d.skills["c_2"]; // unlock 3
        assert_eq!(precheck(c1, "chien", false, 1, 1, 0, 100.0, 10).map_err(|e| e.reason), Ok(()));
        assert_eq!(precheck(c1, "muu", false, 1, 1, 0, 100.0, 10).unwrap_err().reason, "unknown");
        assert_eq!(precheck(c1, "chien", true, 1, 1, 0, 100.0, 10).unwrap_err().reason, "dead");
        assert_eq!(precheck(c2, "chien", false, 2, 1, 0, 100.0, 10).unwrap_err().reason, "locked");
        assert_eq!(precheck(c1, "chien", false, 1, 0, 0, 100.0, 10).unwrap_err().reason, "locked");
        let e = precheck(c1, "chien", false, 1, 1, 2010, 100.0, 10).unwrap_err();
        assert_eq!((e.reason, e.ms), ("cooldown", 2000));
        assert_eq!(precheck(c1, "chien", false, 1, 1, 0, 14.0, 10).unwrap_err().reason, "mp");
    }

    #[test]
    fn rate_limit_window() {
        let (mut w, mut n) = (0u64, 0u32);
        let ok: Vec<bool> = (0..10).map(|_| rate_ok(&mut w, &mut n, 5000)).collect();
        assert_eq!(ok.iter().filter(|b| **b).count(), CAST_RATE_MAX as usize);
        assert!(rate_ok(&mut w, &mut n, 6000), "new window allows again");
    }

    #[test]
    fn normalize_skill_bar() {
        let d = data();
        let slots = class_slots(d, "muu");
        let cfg = SkillBarCfg { order: vec!["m_3".into(), "x".into(), "c_1".into(), "m_3".into()], auto: [("m_2".to_string(), false)].into(), mode: "bad".into() };
        let n = normalize(&cfg, &slots);
        assert_eq!(n.order, vec!["m_3", "m_1", "m_2", "m_4"]);
        assert_eq!(n.auto["m_2"], false);
        assert_eq!(n.auto["m_1"], true);
        assert_eq!(n.mode, "nearest");
    }
}
