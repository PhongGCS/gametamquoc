//! E2E mặc đồ: mỗi hệ × giới × bậc cấp, nhân vật trong World thật mặc trọn bộ qua `use_item` (đúng gói client gửi),
//! rồi kiểm: món vào đúng ô, chỉ số tăng, chặn sai hệ / thiếu cấp, đổi món trả món cũ về túi, tháo đồ, và
//! `ent.gear` (gear::look — thứ người khác nhìn thấy) khớp phẩm từng ô + client có sheet lớp đồ để vẽ
//! (client/assets/sprites/hero_g2_<ô>_<hệ|x>_<giới>_p<phẩm>_<hướng>.png, như gear_draw.gd::_v2_tex).
//! Chạy: `cargo test gear_e2e -- --nocapture`.

use crate::data::Data;
use crate::gear::{full_set, look, pham_of, CLASSES, GEAR_LEVELS};
use crate::world::World;
use serde_json::json;
use std::path::Path;

const SPRITES: &str = concat!(env!("CARGO_MANIFEST_DIR"), "/../client/assets/sprites");
const DIRS: [&str; 3] = ["down", "side", "up"];
/// Ô hiện hình v2: (ô trong equip, khoá trong gear.s, tên lớp sheet) — gear_draw.gd V2_ORDER + mũ + áo choàng.
const V2: [(&str, &str, &str); 9] = [
    ("armor", "a", "armor"),
    ("armor", "a", "pants"),
    ("boots", "b", "boots"),
    ("belt", "l", "belt"),
    ("jade", "j", "jade"),
    ("neck", "n", "neck"),
    ("gloves", "g", "gloves"),
    ("helmet", "h", "helmet"),
    ("cape", "c", "cape"),
];

fn world(data: &'static Data) -> (World, std::path::PathBuf) {
    let dir = std::env::temp_dir().join(format!("gear_e2e_{}", std::process::id()));
    let (db, guilds, market) = crate::db::open(dir.to_str().unwrap()).unwrap();
    let (ev_tx, _ev_rx) = tokio::sync::mpsc::unbounded_channel();
    (World::new(data, db, guilds, market, ev_tx), dir)
}

fn spawn(w: &mut World, eid: u32, cls: &str, gender: &str, lv: u32) {
    let data = w.data;
    let (tx, _rx) = tokio::sync::mpsc::unbounded_channel::<String>();
    let mut s = crate::player::PlayerSave::default();
    s.name = format!("Gear{eid}");
    s.cls = cls.into();
    s.gender = gender.into();
    s.lv = lv;
    s.normalize(data);
    let mi = data.map_idx(&s.map).unwrap_or(0);
    let mut p = crate::player::Player::new(eid, eid as u64, tx, s);
    p.recalc(data);
    p.ch = w.instance(mi, 0);
    w.players.insert(eid, p);
}

/// Bỏ `item` vào túi rồi gửi `use` như client. Trả về ô túi.
fn put_and_use(w: &mut World, eid: u32, item: &str) -> usize {
    let data = w.data;
    let p = w.players.get_mut(&eid).unwrap();
    let slot = p.s.bag.iter().position(|s| s.is_none()).expect("túi đầy");
    let st = crate::craft::new_gear(&mut w.rng, item);
    p.s.bag[slot] = Some(st);
    let _ = data;
    w.use_item(eid, &json!({"slot": slot}));
    slot
}

/// Sheet client vẽ cho (lớp, hệ, giới, phẩm): đúng phẩm, hoặc lùi phẩm thấp hơn (gear_draw.gd). None = không vẽ được.
fn sheet_tier(layer: &str, cls: &str, gender: &str, tier: u32) -> Option<u32> {
    let c = if matches!(layer, "cape" | "neck" | "jade") { "x" } else { cls };
    (1..=tier).rev().find(|p| DIRS.iter().all(|d| Path::new(SPRITES).join(format!("hero_g2_{layer}_{c}_{gender}_p{p}_{d}.png")).exists()))
}

#[test]
fn gear_e2e_equip_full_sets() {
    let rt = tokio::runtime::Runtime::new().unwrap();
    let _g = rt.enter();
    let data: &'static Data = Box::leak(Box::new(Data::new()));
    let (mut w, dir) = world(data);
    let mut errs: Vec<String> = vec![];
    let mut fallback: std::collections::BTreeSet<String> = Default::default();
    let mut eid = 0;
    for cls in CLASSES {
        for gender in ["nam", "nu"] {
            for &lv in &GEAR_LEVELS {
                for wb in [false, true] {
                    eid += 1;
                    let tag = format!("{cls}/{gender}/lv{lv}{}", if wb { "/vũ khí B" } else { "" });
                    let mut e = |s: String| errs.push(format!("{tag}: {s}"));
                    spawn(&mut w, eid, cls, gender, lv);
                    let naked = w.players[&eid].st.clone();
                    let set = full_set(cls, lv, wb);
                    for (slot, id) in &set {
                        let Some(def) = data.items.get(id) else {
                            e(format!("không có món {id}"));
                            continue;
                        };
                        if def.kind != *slot {
                            e(format!("{id} là {} chứ không phải {slot}", def.kind));
                        }
                        let bag_slot = put_and_use(&mut w, eid, id);
                        let p = &w.players[&eid];
                        if p.s.equip.get(*slot).map(|s| s.item.as_str()) != Some(id.as_str()) {
                            e(format!("mặc {id} không vào ô {slot}"));
                        }
                        if p.s.bag[bag_slot].as_ref().map(|s| data.items[&s.item].is_gear() && s.item == *id).unwrap_or(false) {
                            e(format!("{id} vẫn nằm trong túi"));
                        }
                    }
                    let p = &w.players[&eid];
                    let st = &p.st;
                    if st.atk <= naked.atk || st.def <= naked.def || st.hp <= naked.hp {
                        e(format!("chỉ số không tăng: atk {}→{}, def {}→{}, hp {}→{}", naked.atk, st.atk, naked.def, st.def, naked.hp, st.hp));
                    }
                    // ent.gear: vũ khí + phẩm từng ô
                    let g = look(data, &p.s);
                    let pham = pham_of(lv);
                    let wdef = &data.items[&set[0].1];
                    if g["w"].as_str() != Some(format!("{}_p{}", wdef.wtype, wdef.tier).as_str()) {
                        e(format!("gear.w = {} (cần {}_p{})", g["w"], wdef.wtype, wdef.tier));
                    }
                    for (slot, k, layer) in V2 {
                        let got = g["s"][k].as_u64().unwrap_or(0) as u32;
                        let want = data.items[&p.s.equip[slot].item].tier.min(6);
                        if got != want || want != pham {
                            e(format!("gear.s.{k} ({slot}) = {got}, món phẩm {want}, cấp {lv} → phẩm {pham}"));
                        }
                        match sheet_tier(layer, cls, gender, got) {
                            None => e(format!("client không có sheet {layer} phẩm ≤ {got} (vẽ trần)")),
                            Some(t) if t < got => {
                                fallback.insert(format!("{layer}_{}_{gender} p{got}→p{t}", if matches!(layer, "cape" | "neck" | "jade") { "x" } else { cls }));
                            }
                            _ => {}
                        }
                    }
                }
            }
        }
    }
    // luật mặc / tháo trên một nhân vật
    {
        eid += 1;
        spawn(&mut w, eid, "chien", "nam", 50);
        let e = &mut errs;
        // sai hệ
        put_and_use(&mut w, eid, "eq_armor_muu_50");
        if w.players[&eid].s.equip.contains_key("armor") {
            e.push("chiến mặc được giáp mưu".into());
        }
        // thiếu cấp
        put_and_use(&mut w, eid, "eq_armor_chien_60");
        if w.players[&eid].s.equip.contains_key("armor") {
            e.push("cấp 50 mặc được đồ cấp 60".into());
        }
        // đổi món: món cũ về đúng ô túi vừa dùng
        put_and_use(&mut w, eid, "eq_armor_chien_40");
        let def40 = w.players[&eid].st.def;
        let s = put_and_use(&mut w, eid, "eq_armor_chien_50");
        let p = &w.players[&eid];
        if p.s.equip["armor"].item != "eq_armor_chien_50" || p.s.bag[s].as_ref().map(|x| x.item.as_str()) != Some("eq_armor_chien_40") {
            e.push("đổi giáp: món cũ không về túi".into());
        }
        if p.st.def <= def40 {
            e.push("giáp cấp 50 không hơn cấp 40".into());
        }
        // tháo giáp → về túi, gear.s mất "a"; vũ khí không tháo được
        w.unequip(eid, &json!({"slot": "armor"}));
        let p = &w.players[&eid];
        if p.s.equip.contains_key("armor") || crate::items::count(&p.s.bag, "eq_armor_chien_50") != 1 {
            e.push("tháo giáp không về túi".into());
        }
        if look(data, &p.s)["s"].get("a").is_some() {
            e.push("tháo giáp nhưng gear.s vẫn còn a".into());
        }
        put_and_use(&mut w, eid, "eq_dao_50");
        w.unequip(eid, &json!({"slot": "weapon"}));
        if !w.players[&eid].s.equip.contains_key("weapon") {
            e.push("tháo được vũ khí".into());
        }
    }
    println!("[gear_e2e] {} nhân vật × {} món; {} lớp client vẽ lùi phẩm:", eid - 1, full_set("chien", 10, false).len(), fallback.len());
    for f in &fallback {
        println!("  {f}");
    }
    let _ = std::fs::remove_dir_all(&dir);
    assert!(errs.is_empty(), "{} lỗi:\n{}", errs.len(), errs.join("\n"));
}
