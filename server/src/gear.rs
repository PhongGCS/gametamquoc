//! Generated equipment (docs/KE_HOACH_TRANG_BI.md): levels 10..180 = phẩm P1–P6 (P5/P6 hình đang làm; thiếu hình → lùi phẩm thấp hơn).
//!
//! - IDs: `eq_<slot>_<cls>_<lv>` (helmet, armor, boots, ring, gloves, belt), `eq_<weapontype>_<lv>` (weapons),
//!   `eq_<slot>_<lv>` for class-free neck / jade / cape.
//! - Phẩm = lv / 30 + 1 (P1 = 1..29, P2 = 30..59, …); rarity = tier position inside the phẩm (lv / 10 % 3):
//!   Thường / Hiếm / Sử thi; level 170 = Huyền thoại.
//! - Stats: a per-slot linear formula in the level × rarity multiplier (1.0 / 1.1 / 1.2, legend 1.35).
//! - `visual` builds the compact `gear` object players see on each other (PROTOCOL `ent`).

use crate::data::{Data, St, C_BLUE, C_COMMON, C_GOLD, C_PURPLE};
use crate::player::Stack;
use serde_json::{json, Map, Value};
use std::collections::BTreeMap;

/// Levels generated in this batch.
pub const GEAR_LEVELS: [u32; 18] = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130, 140, 150, 160, 170, 180];
pub const CLASSES: [&str; 3] = ["chien", "muu", "cung"];
pub const PHAM_NAMES: [&str; 7] = ["", "Bố Y", "Bì Giáp", "Thiết Giáp", "Tinh Cương", "Long Văn", "Thiên Tướng"];
const ROMAN: [&str; 3] = ["I", "II", "III"];

/// (weapon A, weapon B) per class (KE_HOACH_TRANG_BI §1.5).
pub fn weapon_types(cls: &str) -> (&'static str, &'static str) {
    match cls {
        "muu" => ("quat", "truong"),
        "cung" => ("cung", "no"),
        _ => ("dao", "thuong"),
    }
}

pub fn pham_of(lv: u32) -> u32 {
    (lv / 30 + 1).min(6)
}

/// 0 = Thường, 1 = Hiếm, 2 = Sử thi, 3 = Huyền thoại.
pub fn rarity_of(lv: u32) -> usize {
    if lv >= 170 {
        3
    } else {
        ((lv / 10) % 3) as usize
    }
}

fn rarity_color(r: usize) -> &'static str {
    [C_COMMON, C_BLUE, C_PURPLE, C_GOLD][r.min(3)]
}


fn st(atk: f32, def: f32, hp: f32, mp: f32, crit: f32, spd: f32) -> St {
    St { atk, def, hp, mp, crit, spd, ..St::default() }
}

/// Base stats for a slot at a level (before the rarity multiplier). `wb` = weapon B variant.
pub fn slot_stats(slot: &str, cls: &str, lv: u32, wb: bool) -> St {
    let l = lv as f32;
    match slot {
        "weapon" => {
            let mut s = st(10.0 + 4.0 * l, 0.0, 0.0, 0.0, 0.0, 0.0);
            match cls {
                "chien" => s.hp = 3.0 * l,
                "muu" => s.mp = 4.0 * l,
                _ => s.crit = 1.0 + l / 20.0,
            }
            if wb {
                // loại B: công thấp hơn chút, đổi lấy máu
                s.atk *= 0.92;
                s.hp += 4.0 * l;
            }
            s
        }
        "armor" => st(0.0, 5.0 + 2.2 * l, 30.0 + 12.0 * l, 0.0, 0.0, 0.0),
        "helmet" => st(0.0, 3.0 + 1.2 * l, 20.0 + 8.0 * l, 0.0, 0.0, 0.0),
        "boots" => st(0.0, 2.0 + 0.6 * l, 0.0, 0.0, 0.0, 6.0 + l / 10.0),
        "ring" => st(3.0 + 1.2 * l, 0.0, 0.0, 0.0, 2.0 + l / 15.0, 0.0),
        "gloves" => st(3.0 + 1.5 * l, 0.0, 0.0, 0.0, 1.0 + l / 20.0, 0.0),
        "belt" => st(0.0, 2.0 + 1.0 * l, 30.0 + 10.0 * l, 0.0, 0.0, 0.0),
        // dây chuyền / ngọc bội: nội lực + kháng (chưa có chỉ số kháng riêng → cộng vào thủ)
        "neck" => st(0.0, 1.0 + 0.8 * l, 0.0, 30.0 + 6.0 * l, 0.0, 0.0),
        "jade" => st(0.0, 1.0 + 0.6 * l, 10.0 + 5.0 * l, 20.0 + 4.0 * l, 0.0, 0.0),
        "cape" => st(0.0, 3.0 + 1.5 * l, 15.0 + 5.0 * l, 0.0, 0.0, 0.0),
        _ => St::default(),
    }
}

fn scaled(mut s: St, k: f32) -> St {
    let r = |v: f32| (v * k).round();
    s.atk = r(s.atk);
    s.def = r(s.def);
    s.hp = r(s.hp);
    s.mp = r(s.mp);
    s.crit = (s.crit * k * 10.0).round() / 10.0;
    s.spd = r(s.spd);
    s
}

fn price(slot: &str, lv: u32) -> u64 {
    let f = match slot {
        "weapon" => 1.5,
        "armor" => 1.3,
        "cape" => 1.1,
        _ => 1.0,
    };
    ((40.0 * (lv as f32).powf(1.5)) * f).round() as u64
}

fn weapon_name(t: &str) -> &'static str {
    match t {
        "dao" => "Đại Đao",
        "thuong" => "Trường Thương",
        "quat" => "Quạt",
        "truong" => "Pháp Trượng",
        "cung" => "Cung",
        _ => "Nỏ",
    }
}

fn slot_name(slot: &str, cls: &str) -> &'static str {
    match (slot, cls) {
        ("armor", "chien") => "Chiến Giáp",
        ("armor", "muu") => "Đạo Bào",
        ("armor", _) => "Xạ Y",
        ("helmet", "chien") => "Mũ Chiến",
        ("helmet", "muu") => "Mũ Nho",
        ("helmet", _) => "Mũ Xạ",
        ("boots", _) => "Giày",
        ("ring", _) => "Nhẫn",
        ("gloves", _) => "Hộ Uyển",
        ("belt", _) => "Đai Lưng",
        ("neck", _) => "Dây Chuyền",
        ("jade", _) => "Ngọc Bội",
        _ => "Áo Choàng",
    }
}

/// Icon (art/gear/C names: icon_<slot>_<cls>_p<n>, gloves = "glove") and a fallback to an old generic icon.
fn icons(slot: &str, cls: &str, pham: u32, wtype: &str) -> (String, String) {
    match slot {
        "weapon" => {
            let alt = match wtype {
                "quat" | "truong" => "icon_quat_long",
                "cung" | "no" => "icon_cung_go",
                _ => "icon_dao_sat",
            };
            // icon v2 (art/gear_v2/final/icon) → thiếu thì icon chung cũ
            let _ = alt;
            (format!("icon_weapon_{wtype}_p{pham}"), format!("weapon_{wtype}_p{pham}"))
        }
        "armor" => (
            format!("icon_armor_{cls}_p{pham}"),
            ["icon_ao_vai", "icon_ao_vai", "icon_ao_giap_da", "icon_giap_sat"][pham.min(3) as usize].into(),
        ),
        "helmet" => (format!("icon_helmet_{cls}_p{pham}"), if pham <= 2 { "icon_mu_vai" } else { "icon_mu_sat" }.into()),
        "boots" => (format!("icon_boots_{cls}_p{pham}"), if pham <= 1 { "icon_giay_vai" } else { "icon_giay_da" }.into()),
        "ring" => (format!("icon_ring_{cls}_p{pham}"), if pham <= 2 { "icon_nhan_dong" } else { "icon_nhan_ngoc" }.into()),
        "gloves" => (format!("icon_gloves_{cls}_p{pham}"), String::new()),
        "belt" => (format!("icon_belt_{cls}_p{pham}"), String::new()),
        "neck" => (format!("icon_neck_p{pham}"), "icon_nhan_ngoc".into()),
        "jade" => (format!("icon_jade_p{pham}"), "icon_ngoc_bich".into()),
        _ => (format!("icon_cape_p{pham}"), String::new()),
    }
}

#[allow(clippy::too_many_arguments)]
fn add(d: &mut Data, id: String, slot: &str, cls: Option<&str>, lv: u32, wtype: &str, name: String, stats: St) {
    let pham = pham_of(lv);
    let r = rarity_of(lv);
    let k = [1.0, 1.1, 1.2, 1.35][r];
    let cname = match cls {
        Some("chien") => "Mãnh Tướng",
        Some("muu") => "Quân Sư",
        Some(_) => "Thần Xạ",
        None => "mọi hệ",
    };
    let desc = format!("Phẩm {} ({}), bậc cấp {}, dùng cho {}.", pham, PHAM_NAMES[pham as usize], lv, cname);
    // màu đồ = phẩm chất của từng chiếc (craft.rs); bậc trong phẩm chỉ còn trong tên (I/II/III) và chỉ số
    let _ = rarity_color(r);
    d.item(&id, &name, slot, cls, lv, price(slot, lv), scaled(stats, k), C_COMMON, &desc);
    let (icon, icon_alt) = icons(slot, cls.unwrap_or(""), pham, wtype);
    let it = d.items.get_mut(&id).unwrap();
    it.tier = pham;
    it.wtype = wtype.into();
    it.icon = icon;
    it.icon_alt = icon_alt;
    d.gear_list.push((lv, id));
}

pub fn gear_init(d: &mut Data) {
    for lv in GEAR_LEVELS {
        let pham = pham_of(lv);
        let sfx = format!("{} {}", PHAM_NAMES[pham as usize], ROMAN[rarity_of(lv).min(2)]);
        for cls in CLASSES {
            let (wa, wb) = weapon_types(cls);
            for (t, is_b) in [(wa, false), (wb, true)] {
                let name = format!("{} {}", weapon_name(t), sfx);
                add(d, format!("eq_{t}_{lv}"), "weapon", Some(cls), lv, t, name, slot_stats("weapon", cls, lv, is_b));
            }
            for slot in ["helmet", "armor", "boots", "ring", "gloves", "belt"] {
                let name = format!("{} {}", slot_name(slot, cls), sfx);
                add(d, format!("eq_{slot}_{cls}_{lv}"), slot, Some(cls), lv, "", name, slot_stats(slot, cls, lv, false));
            }
        }
        for slot in ["neck", "jade", "cape"] {
            let name = format!("{} {}", slot_name(slot, ""), sfx);
            add(d, format!("eq_{slot}_{lv}"), slot, None, lv, "", name, slot_stats(slot, "", lv, false));
        }
    }
}

/// Every generated item of exactly level `lv` (shop list; ordered class by class).
pub fn shop_list(d: &Data, lv: u32) -> Vec<String> {
    d.gear_list.iter().filter(|(l, _)| *l == lv).map(|(_, id)| id.clone()).collect()
}

/// Full set for a class at `lv` (rounded down to a generated level): slot -> item id. `b` = weapon type B.
pub fn full_set(cls: &str, lv: u32, b: bool) -> Vec<(&'static str, String)> {
    let lv = GEAR_LEVELS.iter().rev().find(|l| **l <= lv.max(10)).copied().unwrap_or(10);
    let (wa, wb) = weapon_types(cls);
    let mut v = vec![("weapon", format!("eq_{}_{lv}", if b { wb } else { wa }))];
    for slot in ["helmet", "armor", "boots", "ring", "gloves", "belt"] {
        v.push((slot, format!("eq_{slot}_{cls}_{lv}")));
    }
    for slot in ["neck", "jade", "cape"] {
        v.push((slot, format!("eq_{slot}_{lv}")));
    }
    v
}

/// `ent.gear` đầy đủ cho nhân vật: visual() + luôn có "s" (vẽ lớp v2 kể cả khi chưa mặc gì) + tóc "hs" / màu "hc".
pub fn look(d: &Data, s: &crate::player::PlayerSave) -> Value {
    let mut v = visual(d, &s.equip);
    if !v.is_object() {
        v = json!({});
    }
    if v.get("s").is_none() {
        v["s"] = json!({});
    }
    if !s.hs.is_empty() {
        v["hs"] = json!(s.hs);
    }
    if s.hc > 0 {
        v["hc"] = json!(s.hc);
    }
    v
}

/// Compact visual gear for entity snapshots: {"w": "<type>_p<n>", "a": n, "h": n, "c": n, "r": "#color"}
/// (only non-empty fields; `r` = màu phẩm chất cao nhất trong các món hiện hình, bỏ khi đều Trắng). Null = base look.
pub fn visual(d: &Data, equip: &BTreeMap<String, Stack>) -> Value {
    let mut o = Map::new();
    let mut best = 0u8;
    for slot in ["weapon", "armor", "helmet", "cape"] {
        let Some(st) = equip.get(slot) else { continue };
        let Some(def) = d.items.get(&st.item) else { continue };
        if def.tier == 0 {
            continue;
        }
        match slot {
            "weapon" if !def.wtype.is_empty() => {
                o.insert("w".into(), json!(format!("{}_p{}", def.wtype, def.tier)));
            }
            "armor" => {
                o.insert("a".into(), json!(def.tier));
            }
            "helmet" => {
                o.insert("h".into(), json!(def.tier));
            }
            "cape" => {
                o.insert("c".into(), json!(def.tier));
            }
            _ => {}
        }
        best = best.max(st.q.min(3));
    }
    if best >= 1 {
        o.insert("r".into(), json!(crate::craft::QUALITY_COLORS[best as usize]));
    }
    // Trang bị v2 (design/gdd/gear-v2.md): phẩm từng ô để client chồng lớp sheet riêng (áo kéo theo quần).
    let mut s = Map::new();
    for (slot, k) in [("helmet", "h"), ("armor", "a"), ("boots", "b"), ("gloves", "g"), ("belt", "l"), ("cape", "c"), ("neck", "n"), ("jade", "j")] {
        let Some(st) = equip.get(slot) else { continue };
        let Some(def) = d.items.get(&st.item) else { continue };
        let p = def.tier;
        if p > 0 {
            s.insert(k.into(), json!(p.min(6)));
        }
    }
    if !s.is_empty() {
        o.insert("s".into(), Value::Object(s));
    }
    if o.is_empty() {
        Value::Null
    } else {
        Value::Object(o)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn gear_table() {
        let d = Data::new();
        // mỗi bậc cấp × (3 hệ × 8 + 3 món dùng chung)
        assert_eq!(d.gear_list.len(), GEAR_LEVELS.len() * 27);
        assert_eq!(pham_of(180), 6);
        assert_eq!(rarity_of(170), 3);
        assert_eq!(pham_of(10), 1);
        assert_eq!(pham_of(20), 1);
        assert_eq!(pham_of(30), 2);
        assert_eq!(pham_of(60), 3);
        assert_eq!(pham_of(100), 4);
        assert_eq!(rarity_of(10), 1);
        assert_eq!(rarity_of(30), 0);
        assert_eq!(rarity_of(50), 2);
        let w = &d.items["eq_dao_60"];
        assert_eq!((w.kind.as_str(), w.cls.as_deref(), w.tier, w.wtype.as_str()), ("weapon", Some("chien"), 3, "dao"));
        assert_eq!(w.color, C_COMMON);
        assert_eq!(d.items["eq_no_100"].cls.as_deref(), Some("cung"));
        assert!(d.items["eq_neck_40"].cls.is_none());
        assert_eq!(d.items["eq_gloves_muu_20"].icon, "icon_glove_muu_p1");
        assert!(d.items["eq_armor_chien_100"].stats.def > d.items["eq_armor_chien_90"].stats.def);
        // old items stay phẩm 0
        assert_eq!(d.items["dao_sat"].tier, 0);
        // shop sells the lv10 tier
        // đồ không bán ở thợ rèn nữa (chỉ chế tạo, craft.rs)
        let shop = &d.shops.iter().find(|(id, _)| id == "tho_ren").unwrap().1;
        assert!(shop.iter().all(|i| !d.items[i].is_gear()));
        for (slot, id) in full_set("cung", 64, true) {
            assert_eq!(d.items[&id].kind, slot, "{id}");
        }
    }

    #[test]
    fn visual_json() {
        let d = Data::new();
        let mut eq = BTreeMap::new();
        assert!(visual(&d, &eq).is_null());
        eq.insert("weapon".to_string(), Stack::new("dao_sat", 1));
        assert!(visual(&d, &eq).is_null());
        eq.insert("weapon".to_string(), Stack::new("eq_thuong_70", 1));
        eq.insert("armor".to_string(), Stack::new("eq_armor_chien_60", 1));
        eq.insert("helmet".to_string(), Stack::new("eq_helmet_chien_10", 1));
        assert_eq!(visual(&d, &eq), json!({"w": "thuong_p3", "a": 3, "h": 1, "s": {"a": 3, "h": 1}}));
        eq.get_mut("armor").unwrap().q = 2;
        assert_eq!(visual(&d, &eq)["r"], json!(C_GOLD));
    }

}
