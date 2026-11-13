//! Player persistent save data, runtime state and stat computation.

use std::sync::atomic::{AtomicU64, Ordering};
use crate::data::{class_base, Data, St, ENH_PCT, EQUIP_SLOTS, GUILD_BUFF_PCT};
use crate::Tx;
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::collections::{BTreeMap, HashMap};

pub const BAG_SIZE: usize = 60;
pub const STORAGE_SIZE: usize = 80;

#[derive(Serialize, Deserialize, Clone, Debug, PartialEq)]
pub struct Stack {
    pub item: String,
    pub qty: u32,
    #[serde(default)]
    pub plus: u32,
    /// Phẩm chất đồ chế (craft.rs): 0 Trắng, 1 Xanh, 2 Cam, 3 Hoàn Mỹ.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub q: u8,
    /// Cấp phẩm trong phẩm chất: 1..5 (Nhất → Ngũ phẩm; Hoàn Mỹ 1..4).
    #[serde(default, skip_serializing_if = "is_zero")]
    pub g: u8,
    /// Dòng thuộc tính phụ [(mã, giá trị)].
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub aff: Vec<(String, f32)>,
    /// Ngũ hành của đồ chế: 0 không có, 1 Kim, 2 Mộc, 3 Thủy, 4 Hỏa, 5 Thổ (craft.rs ELEMENTS).
    #[serde(default, skip_serializing_if = "is_zero")]
    pub el: u8,
    /// Lỗ khảm đã đục: id Bảo Thạch hoặc "" (lỗ trống). Tối đa 3.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub sock: Vec<String>,
}

fn is_zero(v: &u8) -> bool {
    *v == 0
}

impl Stack {
    pub fn new(item: &str, qty: u32) -> Stack {
        Stack { item: item.into(), qty, plus: 0, q: 0, g: 0, aff: vec![], el: 0, sock: vec![] }
    }
    /// Đồ mang phẩm chất / dòng phụ: không gộp chồng, phải chuyển nguyên chiếc (items::add_stack).
    pub fn has_ext(&self) -> bool {
        self.q > 0 || !self.aff.is_empty() || self.el > 0 || !self.sock.is_empty()
    }
    pub fn to_json(&self) -> Value {
        let mut v = json!({"item": self.item, "qty": self.qty, "plus": self.plus});
        if self.has_ext() {
            v["q"] = json!(self.q);
            v["g"] = json!(self.g);
            v["aff"] = json!(self.aff.iter().map(|(k, x)| json!([k, x])).collect::<Vec<_>>());
            if self.el > 0 {
                v["el"] = json!(self.el);
            }
            if !self.sock.is_empty() {
                v["sock"] = json!(self.sock);
            }
        }
        v
    }
}

#[derive(Serialize, Deserialize, Clone, Debug, Default)]
pub struct QuestProg {
    pub id: String,
    pub prog: u32,
}

#[derive(Serialize, Deserialize, Clone, Debug, Default)]
#[serde(default)]
pub struct PlayerSave {
    pub name: String,
    pub pass: String,
    pub cls: String,
    /// "nam" | "nu" — cosmetic only.
    pub gender: String,
    pub lv: u32,
    pub exp: u64,
    pub gold: u64,
    pub hp: f32,
    pub mp: f32,
    pub x: f32,
    pub y: f32,
    pub bag: Vec<Option<Stack>>,
    pub equip: BTreeMap<String, Stack>,
    pub storage: Vec<Option<Stack>>,
    pub skills: BTreeMap<String, u32>,
    pub sp: u32,
    pub quests_active: Vec<QuestProg>,
    pub quests_done: Vec<String>,
    /// Map id the saved x/y belong to ("" = old save → town).
    pub map: String,
    /// Map layout version the saved x/y belong to (old saves → moved to the town plaza).
    pub map_ver: u32,
    /// Skill bar config (slot order, per-slot auto, auto target mode) — docs/AUTO_BATTLE.md.
    pub skill_bar: crate::skillbar::SkillBarCfg,
    /// Cooldowns still running at logout: skill id -> unix ms when ready.
    pub cd_ready: BTreeMap<String, u64>,
    /// PK flag (opt-in PvP) — see pk.rs. Re-activates with the on-delay after login.
    pub pk_flag: bool,
    /// PK points (≥ PK_RED_AT → red name); decay over online time.
    pub pk_points: u32,
    /// Online ms accumulated toward the next PK point decay.
    pub pk_online_ms: u64,
    /// Tắt tự lượm: đồ quái rớt nằm dưới đất (ground.rs), phải tự nhặt.
    pub no_auto_loot: bool,
    /// 1 = đồ cũ đã đổi độ hiếm theo cấp sang phẩm chất chế tạo (craft::migrate_old_gear), chạy 1 lần.
    pub craft_mig: u8,
    /// Sử Ký: các trang codex (`sk_<năm>`) đã mở.
    pub codex: Vec<String>,
    /// Tài khoản sở hữu (acc_key thường); "" = nhân vật cũ đăng nhập bằng tên nhân vật.
    pub acc: String,
    /// Kiểu tóc v2 (gear_draw.gd HAIR_STYLES) và chỉ số màu tóc 0–5.
    pub hs: String,
    pub hc: u8,
}

impl PlayerSave {
    pub fn normalize(&mut self, data: &Data) {
        self.bag.resize(BAG_SIZE, None);
        self.storage.resize(STORAGE_SIZE, None);
        if self.lv == 0 {
            self.lv = 1;
        }
        if self.gender != "nu" {
            self.gender = "nam".into();
        }
        // Make sure all class skills exist in the map.
        for id in &data.skill_order {
            let s = &data.skills[id];
            if s.cls == self.cls {
                let e = self.skills.entry(id.clone()).or_insert(0);
                if s.basic && *e == 0 {
                    *e = 1;
                }
            }
        }
        self.skills.retain(|k, _| data.skills.get(k).map(|s| s.cls == self.cls).unwrap_or(false));
        // id nguyên liệu cũ đã bỏ (quặng đồng → Ngọc cấp 1)
        crate::craft::migrate_slots(&mut self.bag);
        crate::craft::migrate_slots(&mut self.storage);
        if self.craft_mig == 0 {
            crate::craft::migrate_old_gear(self, data);
            self.craft_mig = 1;
        }
        // drop unknown items
        for s in self.bag.iter_mut().chain(self.storage.iter_mut()) {
            if let Some(st) = s {
                if !data.items.contains_key(&st.item) || st.qty == 0 {
                    *s = None;
                }
            }
        }
        self.equip.retain(|_, st| data.items.contains_key(&st.item));
    }
}

#[derive(Clone, Debug)]
pub struct Buff {
    pub skill: String,
    pub until: u64,
    pub def_pct: f32,
    pub atk_pct: f32,
    pub crit: f32,
}

#[derive(Clone, Debug)]
pub struct Gathering {
    pub node: u32,
    pub end: u64,
    pub total: u64,
}

/// Total bytes queued to clients (perf stats).
pub static BYTES_OUT: AtomicU64 = AtomicU64::new(0);

pub struct Player {
    pub eid: u32,
    #[allow(dead_code)]
    pub conn: u64,
    pub tx: Tx,
    pub s: PlayerSave,
    pub st: St,
    /// Extra % run speed from the mount while riding (NOT included in `st.spd`).
    pub mount_spd: f32,
    pub input: (f32, f32),
    pub cds: HashMap<String, u64>,
    pub buffs: Vec<Buff>,
    pub combat_until: u64,
    pub riding: bool,
    pub dead: bool,
    pub gathering: Option<Gathering>,
    pub anim: &'static str,
    pub anim_until: u64,
    pub facing: i32,
    pub dir: &'static str,
    pub moving: bool,
    pub dirty: bool,
    pub guild: Option<String>,
    pub guild_lv: u32,
    /// Instance index (World.chans) = (map, channel number).
    pub ch: usize,
    /// Portals are ignored until this time (ms) — set on map change / login.
    pub portal_cd: u64,
    /// Entities this client knows: eid -> (static hash, dynamic hash) last sent.
    pub known: HashMap<u32, (u64, u64)>,
    /// Only light `me` fields changed (hp/mp/exp/cds...) → partial `me`.
    pub dirty_lite: bool,
    pub last_chat: u64,
    pub snap_n: u32,
    /// `cast` rate limit window start / count (skillbar::rate_ok).
    pub cast_win: u64,
    pub cast_n: u32,
    /// PK flag becomes active at this time (0 = active / not pending).
    pub pk_ready_at: u64,
    /// Last PvP damage dealt/received + PK_COMBAT_LOCK_MS (can't turn PK off before).
    pub pvp_until: u64,
    /// Bình máu / nội lực dùng lại được sau mốc này (ms).
    pub hp_pot_at: u64,
    /// (kênh, phiên bản) danh sách đồ trên đất đã gửi cho client.
    pub ground_seen: (usize, u64),
    pub mp_pot_at: u64,
    /// Name of the player who killed us (cleared on respawn).
    pub killed_by: Option<String>,
    /// Admin test flags (admin web only; reset on relog): no damage taken, outgoing damage ×, move speed ×.
    pub god: bool,
    pub dmg_mul: f32,
    pub spd_mul: f32,
    /// Sử Ký: trạng thái lúc chạy (hộ tống, quái riêng của nhiệm vụ) — không lưu.
    pub sk: crate::su_ky::SkRun,
}

impl Player {
    pub fn new(eid: u32, conn: u64, tx: Tx, s: PlayerSave) -> Player {
        Player {
            eid,
            conn,
            tx,
            s,
            st: St::default(),
            mount_spd: 0.0,
            input: (0.0, 0.0),
            cds: HashMap::new(),
            buffs: vec![],
            combat_until: 0,
            riding: false,
            dead: false,
            gathering: None,
            anim: "idle",
            anim_until: 0,
            facing: 1,
            dir: "down",
            moving: false,
            dirty: true,
            guild: None,
            guild_lv: 0,
            ch: 0,
            portal_cd: 0,
            known: HashMap::new(),
            dirty_lite: false,
            last_chat: 0,
            snap_n: 0,
            cast_win: 0,
            cast_n: 0,
            pk_ready_at: 0,
            pvp_until: 0,
            hp_pot_at: 0,
            ground_seen: (usize::MAX, 0),
            mp_pot_at: 0,
            killed_by: None,
            god: false,
            dmg_mul: 1.0,
            spd_mul: 1.0,
            sk: Default::default(),
        }
    }

    pub fn send(&self, v: &Value) {
        self.send_str(v.to_string());
    }

    pub fn send_str(&self, s: String) {
        BYTES_OUT.fetch_add(s.len() as u64, Ordering::Relaxed);
        let _ = self.tx.send(s);
    }

    pub fn toast(&self, msg: &str, kind: &str) {
        self.send(&json!({"t": "toast", "msg": msg, "kind": kind}));
    }

    pub fn recalc(&mut self, data: &Data) {
        let mut st = class_base(&self.s.cls, self.s.lv);
        let mut mount_spd = 0.0;
        let mut els: Vec<u8> = vec![];
        for slot in EQUIP_SLOTS {
            if let Some(stack) = self.s.equip.get(slot) {
                if let Some(def) = data.items.get(&stack.item) {
                    let k = 1.0 + ENH_PCT / 100.0 * stack.plus as f32;
                    let mut is = def.stats;
                    if slot == "mount" {
                        mount_spd = if self.riding { is.spd } else { 0.0 };
                        is.spd = 0.0;
                    }
                    st.add(&is, k);
                    for (c, x) in &stack.aff {
                        st.add_affix(c, *x);
                    }
                    for gem in &stack.sock {
                        crate::craft::add_gem(&mut st, gem, def.tier);
                    }
                    if stack.el > 0 {
                        els.push(stack.el);
                    }
                }
            }
        }
        let g = GUILD_BUFF_PCT / 100.0 * self.guild_lv as f32;
        let mut atk_pct = g;
        let mut def_pct = g;
        for b in &self.buffs {
            atk_pct += b.atk_pct / 100.0;
            def_pct += b.def_pct / 100.0;
            st.crit += b.crit;
        }
        // ngũ hành tương sinh: mỗi hành có hành sinh ra nó cũng đang mặc → +2 % công và thủ
        st.wx = crate::craft::wuxing_links(&els) as f32;
        atk_pct += st.wx * crate::craft::WX_PCT / 100.0;
        def_pct += st.wx * crate::craft::WX_PCT / 100.0;
        // dòng phụ % công / % thủ; giảm sát thương, phản, xuyên giáp có trần để PK không bất tử
        atk_pct += st.atk_pct / 100.0;
        def_pct += st.def_pct / 100.0;
        st.red_phys = st.red_phys.min(crate::craft::CAP_RED);
        st.red_mag = st.red_mag.min(crate::craft::CAP_RED);
        st.reflect = st.reflect.min(crate::craft::CAP_REFLECT);
        st.pierce = st.pierce.min(crate::craft::CAP_PIERCE);
        st.skill = st.skill.min(crate::craft::CAP_SKILL);
        st.atk *= 1.0 + atk_pct;
        st.def *= 1.0 + def_pct;
        self.st = st;
        self.mount_spd = mount_spd;
        self.s.hp = self.s.hp.min(self.st.hp);
        self.s.mp = self.s.mp.min(self.st.mp);
        self.dirty = true;
    }

    pub fn power(&self) -> u64 {
        let sk: u32 = self.s.skills.values().sum();
        let st = &self.st;
        let extra = (st.crit_dmg / 2.0 + st.pierce + st.reflect + st.red_phys + st.red_mag) * 15.0 + st.skill * 60.0;
        (st.atk * 2.0 + st.def * 2.0 + st.hp / 5.0 + st.mp / 10.0 + st.crit * 20.0 + sk as f32 * 30.0 + extra).round() as u64
    }

    pub fn in_combat(&self, now: u64) -> bool {
        now < self.combat_until
    }

    /// Current animation name for snapshots.
    pub fn anim_now(&self, now: u64) -> &'static str {
        if self.dead {
            "dead"
        } else if now < self.anim_until {
            self.anim
        } else if self.gathering.is_some() {
            "gather"
        } else if self.moving {
            "walk"
        } else {
            "idle"
        }
    }
}
