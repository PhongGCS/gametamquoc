//! Chế tạo trang bị (docs/CHE_TAO.md): đồ không rơi / không bán — chỉ chế ở lò rèn.
//!
//! - Nguyên liệu sơ cấp 5 họ × cấp 1–6: Gỗ, Sắt, Vải, Da Mềm, Ngọc. Một số cấp dùng lại id cũ để nhiệm vụ /
//!   điểm khai thác / bảng rơi cũ vẫn chạy (quang_sat = Sắt cấp 1, huyen_thiet = Sắt cấp 3, …).
//! - Hợp thành: 3/4/5 viên cùng loại cùng cấp → 1 viên cấp trên, tỉ lệ 50/70/100 %; trượt mất nguyên liệu.
//! - Nguyên liệu cao cấp (mua ở Phú Ông): Gỗ Sưa, Bạc, Tơ Lụa, Da Cứng, Thủy Tinh — cần cho bậc II trở lên.
//! - Đồ chế ra là phẩm chất Trắng. Đá Ngũ Hợp nâng Trắng → Xanh, Đá Ngũ Hợp Cao Cấp Xanh → Cam,
//!   Đá Ngũ Hợp Tinh Khiết Cam → Hoàn Mỹ. Mỗi lần lên phẩm chất: tung cấp phẩm (Nhất → Ngũ phẩm) và dòng phụ
//!   (Xanh 1, Cam 2, Hoàn Mỹ 3 dòng). Dùng lại đá cùng phẩm chất = luyện lại (tung lại cấp phẩm + dòng phụ).

use crate::data::{Data, Recipe, St, C_BLUE, C_COMMON, C_GOLD, C_GREEN, C_PURPLE};
use crate::gear::{pham_of, rarity_of};
use crate::items;
use crate::player::Stack;
use crate::world::World;
use rand::Rng;
use serde_json::{json, Value};

/// Họ nguyên liệu sơ cấp: (mã, tên, nguyên liệu cao cấp đi kèm).
pub const FAMILIES: [(&str, &str, &str); 5] =
    [("go", "Gỗ", "go_sua"), ("sat", "Sắt", "bac"), ("vai", "Vải", "to_lua"), ("da", "Da Mềm", "da_cung"), ("ngoc", "Ngọc", "thuy_tinh")];
/// Id cũ giữ làm một cấp của họ mới (họ, cấp, id).
const LEGACY: [(&str, u32, &str); 6] =
    [("go", 1, "go"), ("go", 3, "go_co_thu"), ("sat", 1, "quang_sat"), ("sat", 3, "huyen_thiet"), ("da", 1, "da_thu"), ("ngoc", 2, "ngoc_bich")];
/// Quặng đồng cũ → Ngọc cấp 1 (Mỏ Đồng thành Mỏ Ngọc Thô); đổi 1:1 trong túi khi đăng nhập.
pub const RENAMED: [(&str, &str); 1] = [("quang_dong", "nl_ngoc_1")];
pub const PREMIUM: [(&str, &str, u64); 5] =
    [("go_sua", "Gỗ Sưa", 400), ("bac", "Bạc", 500), ("to_lua", "Tơ Lụa", 400), ("da_cung", "Da Cứng", 400), ("thuy_tinh", "Thủy Tinh", 500)];
pub const MAX_TIER: u32 = 6;
/// Hợp thành: số viên → tỉ lệ thành công (%).
pub const MERGE_RATES: [(u32, u32); 3] = [(3, 50), (4, 70), (5, 100)];

pub const QUALITY_NAMES: [&str; 4] = ["Trắng", "Xanh", "Cam", "Hoàn Mỹ"];
pub const QUALITY_COLORS: [&str; 4] = [C_COMMON, C_BLUE, C_GOLD, C_GREEN];
pub const GRADE_NAMES: [&str; 6] = ["", "Nhất phẩm", "Nhị phẩm", "Tam phẩm", "Tứ phẩm", "Ngũ phẩm"];
/// Đá nâng lên phẩm chất q+1 (chỉ số = phẩm chất hiện tại), số đá = phẩm đồ (P1 = 1 viên … P6 = 6 viên).
pub const STONES: [(&str, &str, u64); 3] =
    [("da_ngu_hop", "Đá Ngũ Hợp", 2000), ("da_ngu_hop_cao", "Đá Ngũ Hợp Cao Cấp", 12000), ("da_ngu_hop_tk", "Đá Ngũ Hợp Tinh Khiết", 60000)];
/// Tỉ lệ nâng phẩm chất thành công (%): Trắng→Xanh, Xanh→Cam, Cam→Hoàn Mỹ. Trượt chỉ mất đá.
pub const REFINE_RATES: [u32; 3] = [100, 75, 50];
/// Trọng số tung cấp phẩm (Nhất → Ngũ); Hoàn Mỹ chỉ tới Tứ phẩm.
const GRADE_W: [u32; 5] = [40, 28, 18, 10, 4];

/// Dòng thuộc tính phụ: (mã, tên, giá trị gốc, đơn vị). Giá trị = gốc × cấp phẩm × phẩm chất × phẩm đồ.
pub const AFFIXES: [(&str, &str, f32, &str); 9] = [
    ("atk_pct", "Tấn công", 3.0, "%"),
    ("def_pct", "Phòng thủ", 3.0, "%"),
    ("crit", "Chí mạng", 1.5, "%"),
    ("crit_dmg", "Sát thương chí mạng", 8.0, "%"),
    ("pierce", "Bỏ qua phòng thủ", 4.0, "%"),
    ("reflect", "Phản sát thương", 3.0, "%"),
    ("red_phys", "Giảm sát thương vật lý", 3.0, "%"),
    ("red_mag", "Giảm sát thương phép", 3.0, "%"),
    ("skill", "Cộng cấp kỹ năng", 1.0, ""),
];
/// Bảo Thạch khảm vào lỗ: (id, tên, chỉ số, giá trị mỗi phẩm của đồ).
pub const GEMS: [(&str, &str, &str, f32); 5] = [
    ("bt_hong", "Bảo Thạch Hồng", "atk", 8.0),
    ("bt_lam", "Bảo Thạch Lam", "mp", 40.0),
    ("bt_luc", "Bảo Thạch Lục", "hp", 60.0),
    ("bt_hoang", "Bảo Thạch Hoàng", "def", 6.0),
    ("bt_tu", "Bảo Thạch Tử", "crit", 0.5),
];
/// Đục mở lỗ khảm thứ 1 / 2 / 3.
pub const CHISELS: [(&str, &str); 3] = [("duc_4", "Đục Cấp 4"), ("duc_5", "Đục Cấp 5"), ("duc_6", "Đục Cấp 6")];
pub const LOCK_GEM: &str = "ngoc_huyen_minh";
pub const LUCK_STONE: &str = "da_may_man";
pub const LUCK_PCT: u32 = 15;
pub const INSURANCE: &str = "bao_hiem";
/// Ngũ hành: 1 Kim, 2 Mộc, 3 Thủy, 4 Hỏa, 5 Thổ; tương sinh Mộc→Hỏa→Thổ→Kim→Thủy→Mộc.
pub const ELEMENTS: [&str; 6] = ["", "Kim", "Mộc", "Thủy", "Hỏa", "Thổ"];
/// Hành sinh ra hành i (index theo ELEMENTS).
const MOTHER: [u8; 6] = [0, 5, 3, 1, 2, 4];
pub const WX_PCT: f32 = 2.0;
pub const CAP_RED: f32 = 50.0;
pub const CAP_REFLECT: f32 = 30.0;
pub const CAP_PIERCE: f32 = 60.0;
pub const CAP_SKILL: f32 = 3.0;

/// Id nguyên liệu (họ, cấp).
pub fn mat_id(fam: &str, tier: u32) -> String {
    LEGACY.iter().find(|(f, t, _)| *f == fam && *t == tier).map(|l| l.2.to_string()).unwrap_or_else(|| format!("nl_{fam}_{tier}"))
}

/// (họ, cấp) của một nguyên liệu sơ cấp; None nếu không phải.
pub fn mat_of(id: &str) -> Option<(&'static str, u32)> {
    for (f, _, _) in FAMILIES {
        for t in 1..=MAX_TIER {
            if mat_id(f, t) == id {
                return Some((f, t));
            }
        }
    }
    None
}

/// Cấp nguyên liệu theo cấp quái / cấp vùng (khớp phẩm đồ: cấp 1–29 → 1, 30–59 → 2, …).
pub fn tier_for_lv(lv: u32) -> u32 {
    pham_of(lv.max(1)).clamp(1, MAX_TIER)
}

fn premium_of(fam: &str) -> &'static str {
    FAMILIES.iter().find(|f| f.0 == fam).map(|f| f.2).unwrap_or("bac")
}

/// Nguyên liệu chính / phụ theo ô đồ, hệ, loại vũ khí.
fn families(slot: &str, cls: &str, wtype: &str) -> (&'static str, &'static str) {
    match slot {
        "weapon" => match wtype {
            "dao" | "thuong" => ("sat", "go"),
            "quat" => ("go", "vai"),
            "truong" => ("go", "ngoc"),
            "cung" => ("go", "da"),
            _ => ("go", "sat"), // nỏ
        },
        "armor" => match cls {
            "chien" => ("sat", "da"),
            "muu" => ("vai", "ngoc"),
            _ => ("da", "vai"),
        },
        "helmet" => match cls {
            "chien" => ("sat", "vai"),
            "muu" => ("vai", "ngoc"),
            _ => ("da", "vai"),
        },
        "boots" => ("da", "vai"),
        "gloves" | "belt" => ("da", "sat"),
        "ring" => ("ngoc", "sat"),
        "neck" => ("ngoc", "vai"),
        "jade" => ("ngoc", "da"),
        _ => ("vai", "da"), // áo choàng
    }
}

/// Đăng ký nguyên liệu, nguyên liệu cao cấp, đá Ngũ Hợp (gọi sau khi item cũ đã có).
pub fn materials_init(d: &mut Data) {
    let z = St::default();
    let tcol = [C_COMMON, C_COMMON, C_COMMON, C_BLUE, C_BLUE, C_PURPLE, C_GOLD];
    for (fam, fname, _) in FAMILIES {
        for t in 1..=MAX_TIER {
            let id = mat_id(fam, t);
            let name = format!("{fname} Cấp {t}");
            let desc = format!(
                "Nguyên liệu chế đồ phẩm {t}. Hợp thành 3–5 viên cùng cấp ở lò rèn để lên cấp {}.",
                (t + 1).min(MAX_TIER)
            );
            let price = 6 * 3u64.pow(t - 1);
            if let Some(it) = d.items.get_mut(&id) {
                // id cũ: đổi tên theo họ, giữ giá cũ nếu cao hơn
                it.name = name;
                it.desc = desc;
                it.color = tcol[t as usize].into();
                it.price = it.price.max(price);
            } else {
                d.item(&id, &name, "material", None, 1, price, z, tcol[t as usize], &desc);
            }
            let it = d.items.get_mut(&id).unwrap();
            it.tier = t;
            it.icon = format!("icon_nl_{fam}_{t}");
        }
    }
    for (id, name, price) in PREMIUM {
        d.item(id, name, "material", None, 1, price, z, C_PURPLE, "Nguyên liệu cao cấp (Phú Ông bán). Cần cho đồ bậc II trở lên.");
        d.items.get_mut(id).unwrap().icon = format!("icon_{id}");
    }
    for (i, (id, name, price)) in STONES.iter().enumerate() {
        let desc = format!(
            "Nâng phẩm chất đồ chế {} → {} ở lò rèn (dùng lại trên đồ {} để luyện lại dòng phụ). Cần số viên bằng phẩm của đồ.",
            QUALITY_NAMES[i],
            QUALITY_NAMES[i + 1],
            QUALITY_NAMES[i + 1]
        );
        d.item(id, name, "material", None, 1, *price, z, QUALITY_COLORS[i + 1], &desc);
        d.items.get_mut(*id).unwrap().icon = format!("icon_{id}");
    }
    for (id, name, stat, v) in GEMS {
        let desc = format!("Khảm vào lỗ trên đồ chế: +{} {} × phẩm của đồ. Khảm đè lên lỗ đã có ngọc thì ngọc cũ vỡ.", v, stat_name(stat));
        d.item(id, name, "material", None, 1, 3000, z, C_BLUE, &desc);
        d.items.get_mut(id).unwrap().icon = format!("icon_{id}");
    }
    for (i, (id, name)) in CHISELS.iter().enumerate() {
        d.item(id, name, "material", None, 1, 5000 * (i as u64 + 1), z, [C_BLUE, C_PURPLE, C_GOLD][i],
            &format!("Đục lỗ khảm thứ {} trên đồ chế (ở lò rèn).", i + 1));
        d.items.get_mut(*id).unwrap().icon = format!("icon_{id}");
    }
    for (id, name, price, col, desc) in [
        (LOCK_GEM, "Ngọc Huyền Minh", 20000u64, C_PURPLE, "Khoá 1 dòng phụ khi luyện lại: dòng đó giữ nguyên, các dòng khác tung lại."),
        (LUCK_STONE, "Đá May Mắn", 1500, C_BLUE, "Dùng kèm khi cường hoá: +15 % tỉ lệ thành công."),
        (INSURANCE, "Bảo Hiểm", 3000, C_BLUE, "Dùng kèm khi cường hoá từ +5: thất bại không bị tụt cấp."),
    ] {
        d.item(id, name, "material", None, 1, price, z, col, desc);
        d.items.get_mut(id).unwrap().icon = format!("icon_{id}");
    }
    // quặng đồng cũ: còn trong túi người chơi cũ cho tới khi đổi (player normalize)
    if let Some(it) = d.items.get_mut("quang_dong") {
        it.name = "Quặng Đồng (cũ)".into();
        it.desc = "Đã thay bằng Ngọc Cấp 1 — tự đổi khi đăng nhập.".into();
    }
}

fn stat_name(code: &str) -> &'static str {
    match code {
        "atk" => "Công",
        "def" => "Thủ",
        "hp" => "Máu",
        "mp" => "Nội lực",
        _ => "Chí mạng %",
    }
}

/// Chỗ đứng NPC gần (x, y): không vướng vật cản (bán kính 40) và cách NPC khác ≥ 110, dò theo vòng xoắn.
fn free_spot(d: &Data, map: &str, x: f32, y: f32) -> (f32, f32) {
    let Some(mi) = d.map_idx(map) else { return (x, y) };
    let m = &d.maps[mi];
    let ok = |px: f32, py: f32| {
        !m.blocked(px, py, 40.0)
            && d.npcs.iter().filter(|n| n.map == map).all(|n| crate::world::dist(n.x, n.y, px, py) >= 110.0)
    };
    for ring in 0..12 {
        let r = ring as f32 * 40.0;
        let steps = if ring == 0 { 1 } else { 8 * ring };
        for k in 0..steps {
            let a = std::f32::consts::TAU * k as f32 / steps as f32;
            let (px, py) = (x + r * a.cos(), y + r * a.sin());
            if ok(px, py) {
                return (px.round(), py.round());
            }
        }
    }
    (x, y)
}

fn ren(id: &mut String) {
    if let Some((_, to)) = RENAMED.iter().find(|(f, _)| *f == id.as_str()) {
        *id = to.to_string();
    }
}

/// Gọi cuối Data::new: nguyên liệu mới, đổi id cũ, bỏ bán / rơi trang bị, công thức chế đồ, Phú Ông.
pub fn finalize(d: &mut Data) {
    materials_init(d);
    for m in d.monsters.values_mut() {
        for x in m.drops.iter_mut() {
            ren(&mut x.item);
        }
    }
    for r in d.recipes.iter_mut() {
        for (i, _) in r.need.iter_mut() {
            ren(i);
        }
    }
    for q in d.quests.values_mut() {
        ren(&mut q.target);
        for (i, _) in q.items.iter_mut() {
            ren(i);
        }
    }
    for k in d.node_kinds.values_mut() {
        ren(&mut k.item);
        for (i, _) in k.bonus.iter_mut() {
            ren(i);
        }
        if k.id == "quang_dong" {
            k.name = "Mỏ Ngọc Thô".into();
        }
    }
    // đồ chỉ có từ chế tạo: bỏ khỏi cửa hàng và bảng rơi (thú cưỡi không tính là trang bị)
    let items = &d.items;
    for (_, list) in d.shops.iter_mut() {
        for i in list.iter_mut() {
            ren(i);
        }
        list.retain(|i| items.get(i).map(|x| !x.is_gear()).unwrap_or(false));
    }
    // thợ rèn hết đồ để bán: luôn còn đá cường hoá (không để tab "Mua" trống)
    for (id, list) in d.shops.iter_mut() {
        if id.starts_with("tho_ren") && !list.iter().any(|i| i == "da_cuong_hoa") {
            list.push("da_cuong_hoa".into());
        }
    }
    for m in d.monsters.values_mut() {
        m.drops.retain(|x| items.get(&x.item).map(|it| !it.is_gear()).unwrap_or(false));
    }
    gear_recipes(d);
    // Phú Ông: Trác Quận + cạnh thợ rèn mỗi vùng; bán nguyên liệu cao cấp + đá Ngũ Hợp thường / cao cấp
    let mut stock: Vec<String> = PREMIUM.iter().map(|p| p.0.to_string()).collect();
    stock.push(STONES[0].0.into());
    stock.push(STONES[1].0.into());
    stock.push(LUCK_STONE.into());
    stock.push(INSURANCE.into());
    stock.extend(GEMS.iter().map(|g| g.0.to_string()));
    let mut spots: Vec<(String, String, f32, f32)> = vec![("phu_ong".into(), crate::mapgen::TOWN_ID.into(), 1700.0, 1110.0)];
    for n in d.npcs.iter().filter(|n| n.id.starts_with("tho_ren_")) {
        spots.push((n.id.replacen("tho_ren", "phu_ong", 1), n.map.clone(), n.x - 200.0, n.y));
    }
    spots.dedup_by(|a, b| a.0 == b.0);
    for (id, map, x0, y0) in spots {
        let (x, y) = free_spot(d, &map, x0, y0);
        d.npcs.push(crate::data::NpcDef {
            id: id.clone(),
            name: "Phú Ông".into(),
            title: "Nguyên liệu quý".into(),
            x,
            y,
            color: "#D4A537".into(),
            services: vec!["shop".into()],
            line: "Gỗ sưa, tơ lụa, bạc trắng, đá Ngũ Hợp… tiền nào của nấy!".into(),
            map,
            sprite: "phu_ong".into(),
        });
        d.shops.push((id, stock.clone()));
    }
}

/// Công thức chế mọi món trang bị sinh tự động (gear::gear_init).
pub fn gear_recipes(d: &mut Data) {
    let list = d.gear_list.clone();
    for (lv, id) in list {
        let def = &d.items[&id];
        let pham = pham_of(lv);
        let r = rarity_of(lv) as u32; // bậc trong phẩm: 0 Thường, 1, 2, 3 = cấp 170
        let (main, sub) = families(&def.kind, def.cls.as_deref().unwrap_or(""), &def.wtype);
        let big = matches!(def.kind.as_str(), "weapon" | "armor");
        let n_main = (6 + 3 * r) * if big { 3 } else { 2 } / 2;
        let mut need = vec![(mat_id(main, pham), n_main), (mat_id(sub, pham), n_main / 2)];
        if r > 0 {
            // cao cấp tăng theo phẩm (giá cố định nên phẩm cao phải tốn nhiều hơn)
            need.push((premium_of(main).to_string(), r * (1 + pham / 2) * if big { 2 } else { 1 }));
        }
        let gold = (def.price / 3).max(50);
        d.recipes.push(Recipe { id: format!("r_{id}"), out: id.clone(), qty: 1, gold, need, lv });
    }
}

/// Cấp phẩm ngẫu nhiên cho phẩm chất q (1..3).
fn roll_grade(rng: &mut impl Rng, q: u8) -> u8 {
    let n = if q >= 3 { 4 } else { 5 };
    let total: u32 = GRADE_W[..n].iter().sum();
    let mut x = rng.gen_range(0..total);
    for (i, w) in GRADE_W[..n].iter().enumerate() {
        if x < *w {
            return i as u8 + 1;
        }
        x -= w;
    }
    1
}

/// Tung dòng phụ: q dòng khác nhau; "Cộng cấp kỹ năng" chỉ từ phẩm chất Cam.
pub fn roll_affixes(rng: &mut impl Rng, q: u8, g: u8, pham: u32) -> Vec<(String, f32)> {
    roll_affixes_ex(rng, q, g, pham, &[], q.min(3) as usize)
}

/// Tung `n` dòng, bỏ các mã trong `skip` (dòng đã khoá bằng Ngọc Huyền Minh).
pub fn roll_affixes_ex(rng: &mut impl Rng, q: u8, g: u8, pham: u32, skip: &[String], n: usize) -> Vec<(String, f32)> {
    let mut pool: Vec<usize> =
        (0..AFFIXES.len()).filter(|&i| (AFFIXES[i].0 != "skill" || q >= 2) && !skip.iter().any(|c| c == AFFIXES[i].0)).collect();
    let qk = [0.0, 1.0, 1.3, 1.7][q.min(3) as usize];
    let gk = 1.0 + 0.2 * (g.max(1) - 1) as f32;
    let pk = 0.8 + 0.1 * pham as f32;
    let mut out = vec![];
    for _ in 0..n {
        if pool.is_empty() {
            break;
        }
        let i = pool.remove(rng.gen_range(0..pool.len()));
        let (code, _, base, _) = AFFIXES[i];
        let v = if code == "skill" { 1.0 } else { (base * qk * gk * pk * 10.0).round() / 10.0 };
        out.push((code.to_string(), v));
    }
    out
}

/// Tên đầy đủ phẩm chất, vd "Cam · Tam phẩm".
pub fn quality_label(q: u8, g: u8) -> String {
    if q == 0 {
        QUALITY_NAMES[0].into()
    } else {
        format!("{} · {}", QUALITY_NAMES[q.min(3) as usize], GRADE_NAMES[g.min(5) as usize])
    }
}

/// Thông số chế tạo gửi client (defs.craft).
pub fn defs_json() -> Value {
    json!({
        "families": FAMILIES.iter().map(|(f, n, p)| json!({"id": f, "name": n, "premium": p,
            "tiers": (1..=MAX_TIER).map(|t| mat_id(f, t)).collect::<Vec<_>>()})).collect::<Vec<_>>(),
        "premium": PREMIUM.iter().map(|p| p.0).collect::<Vec<_>>(),
        "merge": MERGE_RATES.iter().map(|(n, r)| json!([n, r])).collect::<Vec<_>>(),
        "qualities": QUALITY_NAMES, "quality_colors": QUALITY_COLORS, "grades": GRADE_NAMES,
        "stones": STONES.iter().map(|s| s.0).collect::<Vec<_>>(), "refine_rates": REFINE_RATES,
        "affixes": AFFIXES.iter().map(|(c, n, _, u)| json!([c, n, u])).collect::<Vec<_>>(),
        "gems": GEMS.iter().map(|(id, _, stat, v)| json!([id, stat, v])).collect::<Vec<_>>(),
        "chisels": CHISELS.iter().map(|c| c.0).collect::<Vec<_>>(),
        "lock_gem": LOCK_GEM, "luck": [LUCK_STONE, LUCK_PCT], "insurance": INSURANCE,
        "elements": ELEMENTS, "wx_pct": WX_PCT,
    })
}

impl World {
    /// "merge" {item, n}: hợp thành n (3..5) viên nguyên liệu cùng loại cùng cấp → 1 viên cấp trên.
    pub fn merge(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let item = v.get("item").and_then(|x| x.as_str()).unwrap_or("").to_string();
        let n = v.get("n").and_then(|x| x.as_u64()).unwrap_or(5) as u32;
        let Some(p) = self.players.get(&eid) else { return };
        if !self.near_service(p, "forge") {
            return p.toast("Hãy đến lò rèn để hợp thành", "info");
        }
        let Some((fam, tier)) = mat_of(&item) else { return p.toast("Chỉ hợp thành được nguyên liệu sơ cấp", "bad") };
        if tier >= MAX_TIER {
            return p.toast("Nguyên liệu đã ở cấp cao nhất", "info");
        }
        let Some(&(_, rate)) = MERGE_RATES.iter().find(|(k, _)| *k == n) else { return };
        let roll: u32 = self.rng.gen_range(0..100);
        let p = self.players.get_mut(&eid).unwrap();
        let mut bag = p.s.bag.clone();
        if !items::remove(&mut bag, &item, n) {
            return p.toast(&format!("Cần {n} {}", data.items[&item].name), "bad");
        }
        let out = mat_id(fam, tier + 1);
        if roll < rate {
            if items::add(&mut bag, data, &out, 1, 0) > 0 {
                return p.toast("Túi đồ đã đầy", "bad");
            }
            p.toast(&format!("Hợp thành thành công: {}", data.items[&out].name), "good");
            p.send(&json!({"t": "loot", "items": [[out, 1]], "gold": 0}));
        } else {
            p.toast(&format!("Hợp thành thất bại, mất {n} {}", data.items[&item].name), "bad");
        }
        p.s.bag = bag;
        p.dirty = true;
    }

    /// "refine" {from: "bag"|"equip", slot}: nâng phẩm chất bằng đá Ngũ Hợp; đồ đã ở phẩm chất cao nhất
    /// (hoặc gửi `reroll: true`) thì luyện lại cấp phẩm + dòng phụ bằng đá của phẩm chất hiện tại.
    pub fn refine(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let from_equip = v.get("from").and_then(|x| x.as_str()) == Some("equip");
        let reroll = v.get("reroll").and_then(|x| x.as_bool()).unwrap_or(false);
        let slot_s = v.get("slot").and_then(|x| x.as_str().map(|s| s.to_string()).or_else(|| x.as_u64().map(|n| n.to_string())));
        let Some(slot_s) = slot_s else { return };
        let Some(p) = self.players.get(&eid) else { return };
        if !self.near_service(p, "forge") {
            return p.toast("Hãy đến lò rèn để nâng phẩm chất", "info");
        }
        let cur = if from_equip {
            p.s.equip.get(&slot_s).cloned()
        } else {
            slot_s.parse::<usize>().ok().and_then(|i| p.s.bag.get(i).cloned().flatten())
        };
        let Some(cur) = cur else { return };
        let Some(def) = data.items.get(&cur.item) else { return };
        if !def.is_gear() || def.tier == 0 {
            return p.toast("Chỉ nâng được trang bị chế tạo (có phẩm)", "bad");
        }
        let q = cur.q;
        let up = !reroll && q < 3;
        if !up && q == 0 {
            return p.toast("Đồ Trắng chưa có dòng phụ để luyện lại", "bad");
        }
        let si = if up { q as usize } else { q as usize - 1 };
        let (stone, sname, _) = STONES[si];
        let need = def.tier;
        let rate = if up { REFINE_RATES[q as usize] } else { 100 };
        let roll: u32 = self.rng.gen_range(0..100);
        let nq = if up { q + 1 } else { q };
        // luyện lại: khoá dòng (mỗi dòng 1 Ngọc Huyền Minh) — dòng khoá giữ nguyên giá trị, cấp phẩm vẫn tung lại
        let mut locks: Vec<usize> = if up {
            vec![]
        } else {
            v.get("lock").and_then(|x| x.as_array()).map(|a| a.iter().filter_map(|i| i.as_u64().map(|i| i as usize)).collect()).unwrap_or_default()
        };
        locks.sort_unstable();
        locks.dedup();
        locks.retain(|&i| i < cur.aff.len());
        if !locks.is_empty() && locks.len() >= cur.aff.len() {
            return p.toast("Phải để ít nhất 1 dòng không khoá", "bad");
        }
        let kept: Vec<(String, f32)> = locks.iter().map(|&i| cur.aff[i].clone()).collect();
        let skip: Vec<String> = kept.iter().map(|k| k.0.clone()).collect();
        let g = roll_grade(&mut self.rng, nq);
        let mut aff = kept.clone();
        aff.extend(roll_affixes_ex(&mut self.rng, nq, g, def.tier, &skip, nq.min(3) as usize - kept.len()));
        let p = self.players.get_mut(&eid).unwrap();
        if items::count(&p.s.bag, LOCK_GEM) < locks.len() as u32 {
            return p.toast(&format!("Cần {} Ngọc Huyền Minh để khoá {} dòng", locks.len(), locks.len()), "bad");
        }
        if !items::remove(&mut p.s.bag, stone, need) {
            return p.toast(&format!("Cần {need} {sname}"), "bad");
        }
        items::remove(&mut p.s.bag, LOCK_GEM, locks.len() as u32);
        p.dirty = true;
        if roll >= rate {
            return p.toast(&format!("Nâng phẩm chất thất bại, mất {need} {sname}"), "bad");
        }
        let target = if from_equip {
            p.s.equip.get_mut(&slot_s)
        } else {
            slot_s.parse::<usize>().ok().and_then(|i| p.s.bag.get_mut(i)).and_then(|s| s.as_mut())
        };
        let Some(t) = target else { return };
        t.q = nq;
        t.g = g;
        t.aff = aff;
        let label = quality_label(nq, g);
        let name = def.name.clone();
        if from_equip {
            p.recalc(data);
        }
        p.toast(&format!("{} {name}: {label}", if up { "Nâng thành công" } else { "Luyện lại" }), "good");
    }
}

/// Ô đồ đích của các lệnh lò rèn: {from: "bag"|"equip", slot}.
fn target_slot(v: &Value) -> Option<(bool, String)> {
    let from_equip = v.get("from").and_then(|x| x.as_str()) == Some("equip");
    let s = v.get("slot").and_then(|x| x.as_str().map(|s| s.to_string()).or_else(|| x.as_u64().map(|n| n.to_string())))?;
    Some((from_equip, s))
}

fn slot_mut<'a>(p: &'a mut crate::player::Player, eq: bool, s: &str) -> Option<&'a mut Stack> {
    if eq {
        p.s.equip.get_mut(s)
    } else {
        s.parse::<usize>().ok().and_then(|i| p.s.bag.get_mut(i)).and_then(|x| x.as_mut())
    }
}

impl World {
    /// "socket" {from, slot}: đục thêm 1 lỗ khảm (lỗ thứ n cần Đục cấp 3+n), tối đa 3 lỗ.
    pub fn socket(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let Some((eq, s)) = target_slot(v) else { return };
        let Some(p) = self.players.get(&eid) else { return };
        if !self.near_service(p, "forge") {
            return p.toast("Hãy đến lò rèn", "info");
        }
        let p = self.players.get_mut(&eid).unwrap();
        let Some(st) = slot_mut(p, eq, &s).cloned() else { return };
        let Some(def) = data.items.get(&st.item) else { return };
        if !def.is_gear() || def.tier == 0 {
            return p.toast("Chỉ đục lỗ được trang bị chế tạo", "bad");
        }
        let n = st.sock.len();
        if n >= CHISELS.len() {
            return p.toast("Đã đủ 3 lỗ khảm", "info");
        }
        let (cid, cname) = CHISELS[n];
        if !items::remove(&mut p.s.bag, cid, 1) {
            return p.toast(&format!("Cần {cname}"), "bad");
        }
        if let Some(t) = slot_mut(p, eq, &s) {
            t.sock.push(String::new());
        }
        p.dirty = true;
        p.toast(&format!("Đã đục lỗ khảm thứ {} trên {}", n + 1, def.name), "good");
    }

    /// "gem" {from, slot, idx, gem}: khảm Bảo Thạch vào lỗ idx (ngọc cũ trong lỗ vỡ).
    pub fn gem(&mut self, eid: u32, v: &Value) {
        let data = self.data;
        let Some((eq, s)) = target_slot(v) else { return };
        let idx = v.get("idx").and_then(|x| x.as_u64()).unwrap_or(0) as usize;
        let gem = v.get("gem").and_then(|x| x.as_str()).unwrap_or("").to_string();
        let Some(p) = self.players.get(&eid) else { return };
        if !self.near_service(p, "forge") {
            return p.toast("Hãy đến lò rèn", "info");
        }
        if !GEMS.iter().any(|g| g.0 == gem) {
            return;
        }
        let p = self.players.get_mut(&eid).unwrap();
        let Some(st) = slot_mut(p, eq, &s).cloned() else { return };
        if idx >= st.sock.len() {
            return p.toast("Lỗ khảm chưa được đục", "bad");
        }
        if !items::remove(&mut p.s.bag, &gem, 1) {
            return p.toast("Không có Bảo Thạch này", "bad");
        }
        if let Some(t) = slot_mut(p, eq, &s) {
            t.sock[idx] = gem.clone();
        }
        if eq {
            p.recalc(data);
        }
        p.dirty = true;
        p.toast(&format!("Đã khảm {}", data.items[&gem].name), "good");
    }
}

/// Đổi id cũ đã bỏ (quặng đồng → Ngọc cấp 1) trong một dãy ô.
pub fn migrate_slots(slots: &mut [Option<Stack>]) {
    for s in slots.iter_mut().flatten() {
        if let Some((_, to)) = RENAMED.iter().find(|(from, _)| *from == s.item) {
            s.item = to.to_string();
        }
    }
}

/// Rương phẩm p: nguyên liệu cấp p (+ cao cấp, đá Ngũ Hợp theo phẩm).
pub fn box_loot(rng: &mut impl Rng, p: u32) -> Vec<(String, u32)> {
    let mut out: Vec<(String, u32)> = vec![];
    let t = p.clamp(1, MAX_TIER);
    for _ in 0..3 {
        let f = FAMILIES[rng.gen_range(0..FAMILIES.len())].0;
        out.push((mat_id(f, t), rng.gen_range(3..=6)));
    }
    if rng.gen::<f32>() < 0.5 {
        out.push((PREMIUM[rng.gen_range(0..PREMIUM.len())].0.to_string(), rng.gen_range(1..=2)));
    }
    if p >= 2 && rng.gen::<f32>() < 0.5 {
        out.push((STONES[0].0.into(), 1));
    }
    if p >= 4 && rng.gen::<f32>() < 0.3 {
        out.push((STONES[1].0.into(), 1));
    }
    if p >= 5 && rng.gen::<f32>() < 0.15 {
        out.push((STONES[2].0.into(), 1));
    }
    if p >= 3 && rng.gen::<f32>() < 0.3 {
        out.push((LOCK_GEM.into(), 1));
    }
    for (i, (id, _)) in CHISELS.iter().enumerate() {
        if p >= 3 + i as u32 && rng.gen::<f32>() < 0.25 - 0.05 * i as f32 {
            out.push((id.to_string(), 1));
        }
    }
    if rng.gen::<f32>() < 0.4 {
        out.push((GEMS[rng.gen_range(0..GEMS.len())].0.into(), 1));
    }
    out
}

/// Nguyên liệu rơi từ quái cấp `lv` (ngoài bảng rơi riêng): quái thường 35 % 1 viên, boss 3 loại × 3–6 (+ Bảo Thạch 30 %).
pub fn mon_loot(rng: &mut impl Rng, lv: u32, boss: bool) -> Vec<(String, u32)> {
    let t = tier_for_lv(lv);
    let mut out = vec![];
    if boss {
        for _ in 0..3 {
            out.push((mat_id(FAMILIES[rng.gen_range(0..FAMILIES.len())].0, t), rng.gen_range(3..=6)));
        }
        if rng.gen::<f32>() < 0.3 {
            out.push((GEMS[rng.gen_range(0..GEMS.len())].0.into(), 1));
        }
    } else if rng.gen::<f32>() < 0.35 {
        out.push((mat_id(FAMILIES[rng.gen_range(0..FAMILIES.len())].0, t), 1));
    }
    out
}

/// Cộng chỉ số Bảo Thạch (giá trị × phẩm đồ).
pub fn add_gem(st: &mut St, gem: &str, tier: u32) {
    let Some(&(_, _, stat, v)) = GEMS.iter().find(|g| g.0 == gem) else { return };
    let x = v * tier.max(1) as f32;
    match stat {
        "atk" => st.atk += x,
        "def" => st.def += x,
        "hp" => st.hp += x,
        "mp" => st.mp += x,
        _ => st.crit += x,
    }
}

/// Số hành đang mặc mà hành sinh ra nó cũng đang mặc (0..5).
pub fn wuxing_links(els: &[u8]) -> u32 {
    let has = |e: u8| els.contains(&e);
    (1..=5u8).filter(|&e| has(e) && has(MOTHER[e as usize])).count() as u32
}

/// Đồ chế mới ra lò: phẩm chất Trắng, hành ngẫu nhiên.
pub fn new_gear(rng: &mut impl Rng, id: &str) -> Stack {
    let mut s = Stack::new(id, 1);
    s.el = rng.gen_range(1..=5);
    s
}

/// Đồ có từ trước hệ chế tạo: độ hiếm theo cấp cũ (Thường / Hiếm / Sử thi / Huyền thoại) → phẩm chất
/// (Trắng / Xanh / Cam / Hoàn Mỹ) + cấp phẩm + dòng phụ + hành, để người chơi cũ không mất vòng sáng.
pub fn migrate_old_gear(s: &mut crate::player::PlayerSave, data: &Data) {
    let mut rng = rand::thread_rng();
    let mut fix = |st: &mut Stack| {
        let Some(def) = data.items.get(&st.item) else { return };
        if !def.is_gear() || def.tier == 0 || st.has_ext() {
            return;
        }
        let q = rarity_of(def.lv).min(3) as u8;
        st.el = rng.gen_range(1..=5);
        if q > 0 {
            st.q = q;
            st.g = roll_grade(&mut rng, q);
            st.aff = roll_affixes(&mut rng, q, st.g, def.tier);
        }
    };
    for st in s.bag.iter_mut().chain(s.storage.iter_mut()).flatten() {
        fix(st);
    }
    for st in s.equip.values_mut() {
        fix(st);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn mats_and_recipes() {
        let d = Data::new();
        assert_eq!(mat_id("sat", 1), "quang_sat");
        assert_eq!(mat_of("huyen_thiet"), Some(("sat", 3)));
        assert_eq!(mat_of("nl_vai_6"), Some(("vai", 6)));
        for (f, _, _) in FAMILIES {
            for t in 1..=MAX_TIER {
                assert!(d.items.contains_key(&mat_id(f, t)), "{f} {t}");
            }
        }
        // mọi đồ sinh tự động có công thức, nguyên liệu đúng phẩm, bậc ≥ II cần nguyên liệu cao cấp
        for (lv, id) in &d.gear_list {
            let r = d.recipes.iter().find(|r| &r.out == id).unwrap_or_else(|| panic!("{id}"));
            assert!(r.need.iter().all(|(i, _)| d.items.contains_key(i)), "{id}");
            assert_eq!(mat_of(&r.need[0].0).unwrap().1, pham_of(*lv), "{id}");
            assert_eq!(r.need.len() == 3, rarity_of(*lv) > 0, "{id}");
        }
        // không cửa hàng nào bán đồ, không quái nào rơi đồ
        for (sid, list) in &d.shops {
            assert!(list.iter().all(|i| !d.items[i].is_gear()), "{sid}");
        }
        for m in d.monsters.values() {
            assert!(m.drops.iter().all(|x| !d.items[&x.item].is_gear()), "{}", m.id);
        }
    }

    #[test]
    fn wuxing_gems_migration_npcs() {
        // Mộc(2)→Hỏa(4)→Thổ(5): Hỏa có Mộc, Thổ có Hỏa → 2 cặp
        assert_eq!(wuxing_links(&[2, 4, 5]), 2);
        assert_eq!(wuxing_links(&[1, 2, 3, 4, 5]), 5);
        assert_eq!(wuxing_links(&[1, 1, 2]), 0);
        let mut st = St::default();
        add_gem(&mut st, "bt_hong", 3);
        assert_eq!(st.atk, 24.0);
        let d = Data::new();
        let mut ps = crate::player::PlayerSave::default();
        ps.bag = vec![Some(Stack::new("eq_armor_chien_50", 1)), Some(Stack::new("eq_armor_chien_30", 1)), Some(Stack::new("quang_sat", 3))];
        migrate_old_gear(&mut ps, &d);
        let b = |i: usize| ps.bag[i].clone().unwrap();
        assert_eq!((b(0).q, b(0).aff.len()), (2, 2), "cấp 50 = Sử thi cũ → Cam 2 dòng");
        assert_eq!((b(1).q, b(1).aff.len()), (0, 0), "cấp 30 = Thường → Trắng");
        assert!(b(1).el >= 1 && b(2).el == 0);
        // Phú Ông đứng chỗ trống, cách NPC khác
        for n in d.npcs.iter().filter(|n| n.id.starts_with("phu_ong")) {
            let m = &d.maps[d.map_idx(&n.map).unwrap()];
            assert!(!m.blocked(n.x, n.y, 40.0), "{} bị vướng", n.id);
            for o in d.npcs.iter().filter(|o| o.map == n.map && o.id != n.id) {
                assert!(crate::world::dist(n.x, n.y, o.x, o.y) >= 100.0, "{} sát {}", n.id, o.id);
            }
        }
    }

    /// `DUMP_DEFS=/path cargo test dump_defs -- --ignored`: ghi defs thật ra file (chụp giao diện lò rèn ngoài server).
    #[test]
    #[ignore]
    fn dump_defs() {
        let d = Data::new();
        std::fs::write(std::env::var("DUMP_DEFS").unwrap(), d.defs_json.to_string()).unwrap();
    }

    #[test]
    fn affix_roll() {
        let mut rng = rand::thread_rng();
        for _ in 0..200 {
            let g = roll_grade(&mut rng, 3);
            assert!((1..=4).contains(&g));
            let a = roll_affixes(&mut rng, 3, g, 6);
            assert_eq!(a.len(), 3);
            let a1 = roll_affixes(&mut rng, 1, 1, 1);
            assert!(a1.iter().all(|(c, _)| c != "skill"));
        }
    }
}
