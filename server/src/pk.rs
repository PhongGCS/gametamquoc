//! PK (player vs player): opt-in flag, safe zones, PK points / red name, PvP death penalty, kill feed.
//! Only two players who both have an *active* flag can damage each other, never in the town map / safe rects.

use crate::player::Player;
use crate::skillbar::{rej, Reject};
use crate::world::{World, AOI};
use serde_json::{json, Value};

/// Minimum level to turn PK on (protects new players).
pub const PK_MIN_LV: u32 = 10;
/// Turning PK on takes effect after this delay (no instant ambush toggle).
pub const PK_ON_DELAY_MS: u64 = 5_000;
/// PK can only be turned off this long after the last PvP damage dealt / received.
pub const PK_COMBAT_LOCK_MS: u64 = 30_000;
/// PK points at/above this → red name.
pub const PK_RED_AT: u32 = 3;
/// One PK point decays per this much online time.
pub const PK_DECAY_MS: u64 = 10 * 60 * 1000;
/// EXP lost on death by a player: % of the current level's EXP requirement (capped at current EXP → never delevels).
pub const PK_DEATH_EXP_PCT: u64 = 2;
/// EXP lost by a red-name player on any death.
pub const PK_RED_DEATH_EXP_PCT: u64 = 5;
/// PvP damage multiplier (%) so fights last a few hits.
pub const PVP_DMG_PCT: f32 = 60.0;

impl Player {
    /// Flag on and its activation delay elapsed.
    pub fn pk_active(&self, now: u64) -> bool {
        self.s.pk_flag && now >= self.pk_ready_at
    }
    pub fn pk_red(&self) -> bool {
        self.s.pk_points >= PK_RED_AT
    }
    /// `me.pk` block.
    pub fn pk_json(&self, now: u64) -> Value {
        json!({
            "on": self.s.pk_flag, "active": self.pk_active(now), "ready_ms": if self.s.pk_flag { self.pk_ready_at.saturating_sub(now) } else { 0 },
            "lock_ms": self.pvp_until.saturating_sub(now), "pts": self.s.pk_points, "red": self.pk_red(),
            "killed_by": self.killed_by,
        })
    }
}

impl World {
    /// Map + position is a PvP-free zone (whole town map, or any safe rect).
    pub fn pvp_safe(&self, p: &Player) -> bool {
        let map = self.map_of(p.ch);
        map.id == crate::mapgen::TOWN_ID || map.in_safe(p.s.x, p.s.y)
    }

    /// Can `a` damage player `b`? (reason code for `cast_res`)
    pub fn pvp_check(&self, a: u32, b: u32) -> Result<(), Reject> {
        let now = self.now;
        let (Some(pa), Some(pb)) = (self.players.get(&a), self.players.get(&b)) else { return Err(rej("no_target", "Mục tiêu không tồn tại")) };
        if a == b || pb.dead || pa.ch != pb.ch {
            return Err(rej("no_target", "Mục tiêu không hợp lệ"));
        }
        if self.pvp_safe(pa) || self.pvp_safe(pb) {
            return Err(rej("safe_zone", "Vùng an toàn, không thể PK"));
        }
        if !pa.pk_active(now) {
            return Err(rej("pvp_off", "Bạn chưa bật PK"));
        }
        if !pb.pk_active(now) {
            return Err(rej("pvp_off", "Mục tiêu không bật PK"));
        }
        Ok(())
    }

    /// `pk_toggle {on}` → `pk_res {ok, on, reason?, msg}` (+ toast).
    pub fn pk_toggle(&mut self, eid: u32, v: &Value) {
        let now = self.now;
        let on_delay = self.cfg.pk_on_delay_ms;
        let on_msg = if on_delay == PK_ON_DELAY_MS { "PK sẽ bật sau 5 giây".to_string() } else { format!("PK sẽ bật sau {:.1} giây", on_delay as f32 / 1000.0) };
        let Some(p) = self.players.get_mut(&eid) else { return };
        let want = v.get("on").and_then(|x| x.as_bool()).unwrap_or(!p.s.pk_flag);
        let res: Result<&str, (&str, String)> = if want == p.s.pk_flag {
            Ok(if want { "PK đang bật" } else { "PK đang tắt" })
        } else if want {
            if p.s.lv < PK_MIN_LV {
                Err(("level", format!("Cần đạt cấp {PK_MIN_LV} để bật PK")))
            } else {
                p.s.pk_flag = true;
                p.pk_ready_at = now + on_delay;
                Ok(on_msg.as_str())
            }
        } else if now < p.pvp_until {
            Err(("combat", "Đang giao tranh, chưa thể tắt PK".to_string()))
        } else {
            p.s.pk_flag = false;
            p.pk_ready_at = 0;
            Ok("Đã tắt PK")
        };
        p.dirty_lite = true;
        let on = p.s.pk_flag;
        match res {
            Ok(msg) => {
                p.send(&json!({"t": "pk_res", "ok": true, "on": on, "msg": msg, "ms": p.pk_ready_at.saturating_sub(now)}));
                p.toast(msg, "info");
            }
            Err((reason, msg)) => {
                let ms = p.pvp_until.saturating_sub(now);
                p.send(&json!({"t": "pk_res", "ok": false, "on": on, "reason": reason, "msg": msg, "ms": ms}));
                p.toast(&msg, "bad");
            }
        }
    }

    /// Per second: flag activation notice + PK point decay over online time.
    pub fn pk_tick(&mut self) {
        let now = self.now;
        for p in self.players.values_mut() {
            if p.s.pk_flag && p.pk_ready_at != 0 && now >= p.pk_ready_at {
                p.pk_ready_at = 0;
                p.dirty_lite = true;
                p.toast("PK đã bật — người chơi bật PK có thể tấn công bạn ngoài thành", "bad");
            }
            if p.s.pk_points > 0 {
                p.s.pk_online_ms += 1000;
                if p.s.pk_online_ms >= PK_DECAY_MS {
                    p.s.pk_online_ms = 0;
                    p.s.pk_points -= 1;
                    p.dirty_lite = true;
                }
            } else {
                p.s.pk_online_ms = 0;
            }
        }
    }

    /// EXP lost on death (`by_player` = killed by another player); never delevels.
    pub fn death_exp_loss(&self, p: &Player, by_player: bool) -> u64 {
        let need = self.data.exp_table.get(p.s.lv as usize).copied().unwrap_or(0);
        let pct = if p.pk_red() {
            PK_RED_DEATH_EXP_PCT
        } else if by_player {
            PK_DEATH_EXP_PCT
        } else {
            return p.s.exp / 50;
        };
        (need * pct / 100).min(p.s.exp)
    }

    /// Killer bookkeeping + kill feed (near chat around the victim) + toasts.
    pub fn pk_kill(&mut self, killer: u32, victim: u32, victim_was_red: bool) {
        let Some(vn) = self.players.get(&victim).map(|p| p.s.name.clone()) else { return };
        let Some(k) = self.players.get_mut(&killer) else { return };
        let kn = k.s.name.clone();
        let was_red = k.pk_red();
        if !victim_was_red {
            k.s.pk_points += 1;
            k.s.pk_online_ms = 0;
        }
        k.dirty_lite = true;
        let pts = k.s.pk_points;
        let gain = if victim_was_red { "kẻ ác danh, không bị cộng điểm PK" } else { "+1 điểm PK" };
        k.toast(&format!("Bạn đã hạ gục {vn} ({gain}, tổng {pts})"), "good");
        if !was_red && k.pk_red() {
            k.toast("Điểm PK cao — bạn đã bị đỏ tên!", "bad");
        }
        let (c, x, y) = {
            let v = &self.players[&victim];
            v.toast(&format!("Bạn đã bị {kn} hạ gục!"), "bad");
            (v.ch, v.s.x, v.s.y)
        };
        let msg = json!({"t": "chat", "ch": "near", "from": "Hệ thống", "text": format!("{kn} đã hạ gục {vn}"), "sys": true}).to_string();
        for q in self.players.values() {
            let (dx, dy) = (q.s.x - x, q.s.y - y);
            if q.ch == c && dx * dx + dy * dy <= AOI * AOI {
                q.send_str(msg.clone());
            }
        }
    }
}
