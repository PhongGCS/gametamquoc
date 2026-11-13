//! Map Sử Ký đợt 2 (209–221). Cổng thành dùng bộ ảnh không chữ (uyen, truong_sa, dich_kinh, truong_an).
//!
//! ```text
//!  Vùng 4:  [giang_dong] ─(W)─ [hop_phi]      Hợp Phì + bến Tiêu Dao (@tan_thanh: Tân thành tây bắc)
//!           [giang_dong] ─(E)─ [kinh_khau]    Kinh Khẩu, kinh đô Ngô bên sông
//!           [giang_dong] ─(S)─ [nhu_tu]       Nhu Tu khẩu
//!  Vùng 3:  [truong_an] ─(W)─ [dong_quan]     ải Đồng Quan, sông Vị
//!           [lac_duong_chay] ─(E)─ [lac_duong_nguy]   Lạc Dương thời Ngụy (@cao_binh_lang: lăng mộ đông nam)
//!  Vùng 7:  [rung_ba_thuc] ─(S)─ [thanh_do] ─(E)─ [bach_de_thanh] ─(E)─ [di_lang]
//!           Thành Đô (@han_de: đàn lên ngôi bắc thành; @xuong_thuyen: xưởng thuyền bờ sông nam)
//! ```

use super::v8::{city, fenced, put};
use super::v9::done;
use super::*;

fn gates(s: &mut Spec, g: Vec<(String, f32, f32)>) {
    for x in g {
        s.furniture.push(x);
    }
}

// ====================================================================== Hợp Phì (W của Giang Đông)

const HP_CITY: Rect = [700.0, 900.0, 2000.0, 1700.0];

fn hop_phi() -> MapDef {
    let mut s = Spec::new("hop_phi", "Hợp Phì", 209_1001, (1, 3));
    s.region = 4;
    s.wall_skin = "dich_kinh";
    s.spawn = arrival(Edge::East);
    let (cx, cy) = (HP_CITY[0] + HP_CITY[2] / 2.0, HP_CITY[1] + HP_CITY[3] / 2.0);
    s.zones = vec![zone_rect("Đất Hợp Phì", "guandu", [0.0, 0.0, W, H]), zone_rect("Thành Hợp Phì", "town", HP_CITY)];
    let (walls, g) = city(HP_CITY, false, false, false, true);
    s.walls = walls;
    s.water = vec![road("river", 220.0, &[(3500.0, 0.0), (3450.0, 1200.0), (3550.0, 2400.0), (3500.0, 3600.0)])];
    s.bridges.push([3330.0, 1700.0, 340.0, 220.0]);
    s.roads = vec![
        main_road(&[(4800.0, 1800.0), (3500.0, 1810.0), (HP_CITY[0] + HP_CITY[2], cy)]),
        road("street", W_MAIN, &[(HP_CITY[0] + HP_CITY[2], cy), (HP_CITY[0] + 300.0, cy)]),
        trail(&[(3000.0, 1810.0), (3000.0, 3100.0), (1500.0, 3100.0)]),
        trail(&[(3000.0, 1810.0), (2900.0, 500.0), (1200.0, 450.0)]),
        trail(&[(4100.0, 1800.0), (4100.0, 600.0)]),
    ];
    s.roads.push(trail(&[(1500.0, 3100.0), (350.0, 3100.0), (350.0, 1800.0), (0.0, 1800.0)]));
    s.portals = vec![portal(Edge::East, "giang_dong", "Giang Đông"), sk_portal(Edge::West, "thach_dinh", "Thạch Đình", 219)];
    s.spawns = vec![
        sp("nguy_thuong_binh", 1500.0, 3100.0, 260.0, 9),
        sp("nguy_trong_ky", 2700.0, 3200.0, 260.0, 8),
        sp("ngo_thuong_binh", 4100.0, 600.0, 260.0, 9),
        sp("ngo_dao_binh", 4200.0, 3000.0, 260.0, 8),
        sp("nguy_thuong_binh", 2400.0, 450.0, 240.0, 8),
        sp("ngo_thuong_binh", 4300.0, 2300.0, 240.0, 8),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("quang_sat", all, 8, None), ("thao_duoc", all, 8, None)];
    let inside = [HP_CITY[0] + 120.0, HP_CITY[1] + 120.0, HP_CITY[2] - 240.0, HP_CITY[3] - 240.0];
    s.scatter = vec![
        ("tree", all, 20, 100.0, None),
        ("rock", all, 20, 40.0, None),
        ("huai_reeds", [3000.0, 0.0, 1000.0, H], 20, 30.0, None),
        ("guandu_tent", inside, 5, 200.0, None),
    ];
    put(
        &mut s,
        &[
            ("hanzhong_yamen", cx, 1250.0),
            ("banner_tao", cx - 200.0, 1350.0),
            ("banner_tao", cx + 200.0, 1350.0),
            ("guandu_weapon_rack", 1100.0, 2300.0),
            ("changban_bridge_broken", 3500.0, 2950.0),
            ("watchtower", 3000.0, 1400.0),
        ],
    );
    gates(&mut s, g);
    done(s, Some(HP_CITY), &["gate", "gate_side"])
}

// ====================================================================== Kinh Khẩu (E của Giang Đông)

const KK_CITY: Rect = [1500.0, 1400.0, 2400.0, 1700.0];

fn kinh_khau() -> MapDef {
    let mut s = Spec::new("kinh_khau", "Kinh Khẩu", 209_1002, (3, 2));
    s.region = 4;
    s.wall_skin = "truong_sa";
    s.spawn = arrival(Edge::West);
    let (cx, cy) = (KK_CITY[0] + KK_CITY[2] / 2.0, KK_CITY[1] + KK_CITY[3] / 2.0);
    s.zones = vec![zone_rect("Bờ Trường Giang", "huai_bank", [0.0, 0.0, W, H]), zone_rect("Thành Kinh Khẩu", "town", KK_CITY)];
    let (walls, g) = city(KK_CITY, true, false, true, false);
    s.walls = walls;
    s.water = vec![road("river", 500.0, &[(0.0, 450.0), (1600.0, 500.0), (3200.0, 420.0), (4800.0, 480.0)])];
    s.roads = vec![
        main_road(&[(0.0, 1800.0), (900.0, 1800.0), (KK_CITY[0], cy)]),
        road("street", W_MAIN, &[(KK_CITY[0], cy), (KK_CITY[0] + KK_CITY[2] - 300.0, cy)]),
        road("street", W_BRANCH, &[(cx, KK_CITY[1]), (cx, 2600.0)]),
        branch(&[(900.0, 1800.0), (900.0, 1000.0), (cx, 1000.0), (cx, KK_CITY[1])]),
        trail(&[(cx, 1000.0), (4300.0, 1000.0), (4300.0, 3200.0)]),
        trail(&[(900.0, 1800.0), (900.0, 3200.0), (3000.0, 3300.0)]),
    ];
    s.roads.push(trail(&[(4300.0, 1800.0), (4800.0, 1800.0)]));
    s.portals = vec![portal(Edge::West, "giang_dong", "Giang Đông"), sk_portal(Edge::East, "kien_nghiep", "Kiến Nghiệp", 183)];
    s.spawns = vec![
        sp("ngo_thuong_binh", 4300.0, 2000.0, 260.0, 9),
        sp("ngo_cung_thu", 4300.0, 3200.0, 260.0, 9),
        sp("ngo_dao_binh", 900.0, 3200.0, 260.0, 8),
        sp("son_viet", 3000.0, 3300.0, 240.0, 8),
        sp("ngo_cung_thu", 600.0, 1000.0, 240.0, 8),
        sp("ngo_thuong_binh", 3600.0, 1000.0, 240.0, 8),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("cay", [0.0, 800.0, W, 2800.0], 8, None), ("thao_duoc", [0.0, 800.0, W, 2800.0], 8, None)];
    let inside = [KK_CITY[0] + 120.0, KK_CITY[1] + 120.0, KK_CITY[2] - 240.0, KK_CITY[3] - 240.0];
    s.scatter = vec![
        ("changban_willow", all, 20, 110.0, None),
        ("huai_reeds", [0.0, 700.0, W, 300.0], 30, 30.0, None),
        ("truong_sa_house", inside, 8, 180.0, None),
        ("bush", all, 20, 40.0, None),
    ];
    put(
        &mut s,
        &[
            ("truong_sa_phu_thai_thu", cx, 2250.0),
            ("banner_ton", cx - 260.0, 2330.0),
            ("banner_ton", cx + 260.0, 2330.0),
            ("jiangling_warship", 1400.0, 520.0),
            ("jiangling_warship", 3300.0, 480.0),
            ("huai_jetty", cx, 780.0),
            ("jiangling_store", 2700.0, 900.0),
        ],
    );
    gates(&mut s, g);
    done(s, Some(KK_CITY), &["gate", "gate_side"])
}

// ====================================================================== Nhu Tu (S của Giang Đông)

fn nhu_tu() -> MapDef {
    let mut s = Spec::new("nhu_tu", "Nhu Tu Khẩu", 212_1003, (2, 3));
    s.region = 4;
    s.spawn = arrival(Edge::North);
    let fort = [700.0, 2300.0, 1500.0, 900.0];
    s.zones = vec![zone_rect("Nhu Tu", "huai_bank", [0.0, 0.0, W, H]), zone_rect("Ổ Nhu Tu", "allied_camp", fort)];
    s.safe = fort;
    s.walls = fenced(fort);
    s.water = vec![road("river", 360.0, &[(0.0, 1850.0), (1600.0, 1800.0), (3000.0, 1900.0), (4800.0, 1820.0)])];
    s.bridges.push([2230.0, 1600.0, 340.0, 480.0]);
    s.roads = vec![
        main_road(&[(2400.0, 0.0), (2400.0, 2750.0), (2200.0, 2750.0)]),
        trail(&[(2400.0, 900.0), (1000.0, 900.0)]),
        trail(&[(2400.0, 900.0), (4000.0, 900.0)]),
        trail(&[(2400.0, 2750.0), (4000.0, 2900.0)]),
    ];
    s.roads.push(trail(&[(4000.0, 2900.0), (4000.0, 3300.0), (2400.0, 3300.0), (2400.0, 3600.0)]));
    s.portals = vec![portal(Edge::North, "giang_dong", "Giang Đông"), sk_portal(Edge::South, "dong_hung", "Đông Hưng", 259)];
    s.spawns = vec![
        sp("nguy_thuong_binh", 1000.0, 900.0, 260.0, 9),
        sp("nguy_no_thu", 4000.0, 900.0, 260.0, 9),
        sp("nguy_trong_ky", 3300.0, 1300.0, 240.0, 8),
        sp("thuy_tac_hoai_ha", 4000.0, 2900.0, 260.0, 8),
        sp("nguy_no_thu", 3200.0, 3200.0, 240.0, 8),
        sp("thuy_tac_hoai_ha", 600.0, 1400.0, 240.0, 8),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 8, None), ("cay", all, 6, None)];
    s.scatter = vec![("huai_reeds", [0.0, 1500.0, W, 700.0], 40, 30.0, None), ("tree", all, 18, 100.0, None), ("rock", all, 15, 40.0, None)];
    put(
        &mut s,
        &[
            ("allied_command_tent", 1450.0, 2650.0),
            ("allied_tent_red", 1000.0, 3000.0),
            ("allied_tent_red", 1900.0, 3000.0),
            ("banner_ton", 1250.0, 2500.0),
            ("jiangling_watergate", 1500.0, 2150.0),
            ("jiangling_boat", 1100.0, 1880.0),
            ("guandu_command_tent", 2400.0, 500.0),
            ("banner_tao", 2150.0, 600.0),
            ("banner_tao", 2650.0, 600.0),
        ],
    );
    done(s, None, &[])
}

// ====================================================================== Đồng Quan (W của Trường An)

fn dong_quan() -> MapDef {
    let mut s = Spec::new("dong_quan", "Ải Đồng Quan", 211_1004, (-2, 1));
    s.region = 3;
    s.spawn = arrival(Edge::East);
    s.zones = vec![zone_rect("Đồng Quan", "hulao", [0.0, 0.0, W, H])];
    // ải: dãy đá chắn Bắc–Nam ở x = 2400, cửa ải giữa; sông Vị phía nam
    let mut walls: Vec<(Rect, &'static str)> = vec![];
    let mut y: f32 = 0.0;
    while y < 2700.0 {
        if (y + 45.0 - 1800.0).abs() > 200.0 {
            walls.push(([2340.0, y, 120.0, 90.0], "rock"));
        }
        y += 90.0;
    }
    s.walls = walls;
    s.water = vec![road("river", 260.0, &[(0.0, 3000.0), (1600.0, 3050.0), (3200.0, 2950.0), (4800.0, 3020.0)])];
    s.roads = vec![
        main_road(&[(4800.0, 1800.0), (2400.0, 1800.0), (600.0, 1800.0)]),
        trail(&[(3500.0, 1800.0), (3600.0, 700.0)]),
        trail(&[(1200.0, 1800.0), (1100.0, 700.0)]),
        trail(&[(1200.0, 1800.0), (1200.0, 2600.0)]),
    ];
    s.portals = vec![portal(Edge::East, "truong_an", "Trường An")];
    s.spawns = vec![
        sp("tay_luong_thiet_ky", 1100.0, 700.0, 260.0, 9),
        sp("tay_luong_thiet_ky", 1200.0, 2550.0, 260.0, 9),
        sp("nguy_thuong_binh", 3600.0, 700.0, 260.0, 9),
        sp("ho_bao_ky", 3700.0, 2500.0, 260.0, 8),
        sp("khuong_cung_ky", 500.0, 1500.0, 240.0, 7),
        sp("nguy_thuong_binh", 3000.0, 1300.0, 240.0, 8),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("quang_sat", [0.0, 0.0, W, 2800.0], 10, None), ("huyen_thiet", [0.0, 0.0, W, 2800.0], 2, None)];
    s.scatter = vec![("hulao_cliff", [0.0, 0.0, W, 500.0], 8, 200.0, None), ("dingjun_rock", all, 30, 50.0, None), ("dingjun_pine", all, 20, 100.0, None), ("reeds", [0.0, 2800.0, W, 500.0], 25, 30.0, None)];
    put(&mut s, &[("hulao_gate", 2400.0, 1860.0), ("banner_tao", 2600.0, 1650.0), ("guandu_banner", 2200.0, 1650.0), ("tent", 3500.0, 1500.0), ("tent", 1300.0, 1500.0)]);
    done(s, None, &[])
}

// ====================================================================== Thành Đô (S của Rừng Ba Thục)

const TD_CITY: Rect = [700.0, 700.0, 3400.0, 2000.0];

fn thanh_do() -> MapDef {
    let mut s = Spec::new("thanh_do", "Thành Đô", 212_1005, (1, 3));
    s.region = 7;
    s.wall_skin = "truong_an";
    s.spawn = arrival(Edge::North);
    let (cx, cy) = (TD_CITY[0] + TD_CITY[2] / 2.0, TD_CITY[1] + TD_CITY[3] / 2.0);
    let bottom = TD_CITY[1] + TD_CITY[3];
    s.zones = vec![zone_rect("Đất Thục", "bashu", [0.0, 0.0, W, H]), zone_rect("Thành Đô", "town", TD_CITY)];
    let (walls, g) = city(TD_CITY, true, true, false, true);
    s.walls = walls;
    s.water = vec![road("river", 240.0, &[(0.0, 3250.0), (1600.0, 3300.0), (3200.0, 3200.0), (4800.0, 3280.0)])];
    s.roads = vec![
        main_road(&[(2400.0, 0.0), (2400.0, TD_CITY[1])]),
        road("street", W_MAIN, &[(cx, TD_CITY[1]), (cx, bottom)]),
        road("street", W_MAIN, &[(TD_CITY[0] + 300.0, cy), (TD_CITY[0] + TD_CITY[2], cy)]),
        main_road(&[(TD_CITY[0] + TD_CITY[2], cy), (4800.0, 1800.0)]),
        branch(&[(cx, bottom), (cx, 3050.0), (1000.0, 3050.0)]),
        trail(&[(cx, 3050.0), (3800.0, 3050.0)]),
    ];
    s.roads.push(trail(&[(1000.0, 3050.0), (300.0, 3050.0), (300.0, 1800.0), (0.0, 1800.0)]));
    s.portals = vec![
        portal(Edge::North, "rung_ba_thuc", "Rừng Ba Thục"),
        sk_portal(Edge::East, "bach_de_thanh", "Bạch Đế Thành", 180),
        sk_portal(Edge::West, "rung_nam_man", "Rừng Nam Man", 192),
    ];
    s.spawns = vec![
        sp("ich_chau_binh", 1000.0, 3050.0, 240.0, 8),
        sp("no_thu_lac_thanh", 3800.0, 3050.0, 240.0, 8),
        sp("ho_ve_quan", 4400.0, 700.0, 260.0, 8),
        sp("ich_chau_binh", 4400.0, 2500.0, 240.0, 8),
        sp("ich_chau_binh", 400.0, 400.0, 220.0, 7),
        sp("no_thu_lac_thanh", 3300.0, 300.0, 220.0, 7),
    ];
    let all = [0.0, 0.0, W, H];
    let inside = [TD_CITY[0] + 120.0, TD_CITY[1] + 120.0, TD_CITY[2] - 240.0, TD_CITY[3] - 240.0];
    s.nodes = vec![("cay", [0.0, 0.0, W, 3000.0], 8, None), ("thao_duoc", [0.0, 0.0, W, 3000.0], 8, None), ("linh_chi", [0.0, 0.0, W, 3000.0], 2, None)];
    s.scatter = vec![
        ("bashu_bamboo", all, 30, 80.0, None),
        ("bashu_fern", all, 30, 30.0, None),
        ("xinye_house", inside, 10, 180.0, None),
        ("truong_an_willow", inside, 8, 120.0, None),
    ];
    put(
        &mut s,
        &[
            ("truong_an_palace_hall", cx, 1200.0),
            ("banner_luu", cx - 250.0, 1300.0),
            ("banner_luu", cx + 250.0, 1300.0),
            ("truong_an_market_stall", 1400.0, 2300.0),
            ("truong_an_market_stall", 1700.0, 2300.0),
            ("hanzhong_granary", 3500.0, 1100.0),
        ],
    );
    gates(&mut s, g);
    done(s, Some(TD_CITY), &["gate", "gate_side"])
}

// ====================================================================== Lạc Dương thời Ngụy (E của Lạc Dương Cháy)

const LD_CITY: Rect = [900.0, 500.0, 3300.0, 2400.0];

fn lac_duong_nguy() -> MapDef {
    let mut s = Spec::new("lac_duong_nguy", "Lạc Dương (Ngụy)", 220_1006, (2, 2));
    s.region = 3;
    s.wall_skin = "truong_an";
    s.spawn = arrival(Edge::West);
    let (cx, cy) = (LD_CITY[0] + LD_CITY[2] / 2.0, LD_CITY[1] + LD_CITY[3] / 2.0);
    let bottom = LD_CITY[1] + LD_CITY[3];
    s.zones = vec![zone_rect("Ngoại thành Lạc Dương", "sishui_road", [0.0, 0.0, W, H]), zone_rect("Lạc Dương", "truong_an", LD_CITY)];
    let (walls, g) = city(LD_CITY, false, true, true, false);
    s.walls = walls;
    s.roads = vec![
        main_road(&[(0.0, 1800.0), (LD_CITY[0], cy)]),
        road("street", W_MAIN, &[(LD_CITY[0], cy), (LD_CITY[0] + LD_CITY[2] - 300.0, cy)]),
        road("street", W_MAIN, &[(cx, bottom), (cx, 1100.0)]),
        branch(&[(cx, bottom), (cx, 3200.0), (4300.0, 3200.0), (4400.0, 800.0)]),
        trail(&[(cx, 3200.0), (900.0, 3200.0)]),
    ];
    s.portals = vec![portal(Edge::West, "lac_duong_chay", "Lạc Dương Cháy")];
    s.spawns = vec![
        sp("nguy_trong_ky", 4400.0, 800.0, 260.0, 9),
        sp("giai_phiem_quan", 4400.0, 2300.0, 260.0, 9),
        sp("ho_ve_quan", 900.0, 3200.0, 240.0, 8),
        sp("nguy_trong_ky", 3000.0, 3300.0, 240.0, 8),
        sp("giai_phiem_quan", 400.0, 600.0, 220.0, 8),
        sp("ho_ve_quan", 400.0, 2900.0, 220.0, 8),
    ];
    let all = [0.0, 0.0, W, H];
    let inside = [LD_CITY[0] + 120.0, LD_CITY[1] + 120.0, LD_CITY[2] - 240.0, LD_CITY[3] - 240.0];
    s.nodes = vec![("quang_dong", all, 6, None), ("thao_duoc", all, 6, None)];
    s.scatter = vec![("truong_an_willow", inside, 14, 120.0, None), ("tree", [4200.0, 0.0, 600.0, H], 12, 100.0, None), ("rock", all, 15, 40.0, None)];
    let mut f: Vec<(&str, f32, f32)> = vec![
        ("truong_an_palace_hall", cx, 950.0),
        ("truong_an_stone_lions", cx - 170.0, 1150.0),
        ("truong_an_stone_lions", cx + 170.0, 1150.0),
        ("truong_an_ding", cx - 450.0, 1100.0),
        ("truong_an_ding", cx + 450.0, 1100.0),
        ("truong_an_market_stall", 1500.0, 2300.0),
        ("truong_an_market_stall", 1800.0, 2300.0),
        ("truong_an_pavilion", 3500.0, 2400.0),
        ("truong_an_lotus_pond", 3200.0, 2600.0),
        ("watchtower_truong_an", LD_CITY[0] + 250.0, 800.0),
        ("watchtower_truong_an", LD_CITY[0] + LD_CITY[2] - 250.0, 800.0),
    ];
    for x in [cx - 700.0, cx + 700.0] {
        f.push(("truong_an_palace_wall", x, 1250.0));
    }
    put(&mut s, &f);
    gates(&mut s, g);
    done(s, Some(LD_CITY), &["gate", "gate_side", "watchtower_truong_an"])
}

// ====================================================================== Bạch Đế Thành (E của Thành Đô)

const BDT_CITY: Rect = [1500.0, 500.0, 1800.0, 1300.0];

fn bach_de_thanh() -> MapDef {
    let mut s = Spec::new("bach_de_thanh", "Bạch Đế Thành", 221_1007, (2, 3));
    s.region = 7;
    s.wall_skin = "uyen";
    s.spawn = arrival(Edge::West);
    let cx = BDT_CITY[0] + BDT_CITY[2] / 2.0;
    s.zones = vec![zone_rect("Cù Đường hiệp", "bashu", [0.0, 0.0, W, H]), zone_rect("Bạch Đế Thành", "town", BDT_CITY)];
    let (mut walls, g) = city(BDT_CITY, false, true, false, false);
    walls.extend(cliff_band("cliff", 0.0, W, 2650.0, 30.0, 0.7, &[(cx, 340.0), (4000.0, 340.0)]));
    s.walls = walls;
    s.water = vec![road("river", 380.0, &[(0.0, 3150.0), (1600.0, 3200.0), (3200.0, 3100.0), (4800.0, 3180.0)])];
    s.roads = vec![
        main_road(&[(0.0, 1800.0), (cx, 2100.0), (4800.0, 1800.0)]),
        road("street", W_BRANCH, &[(cx, BDT_CITY[1] + BDT_CITY[3]), (cx, 2100.0)]),
        road("street", W_BRANCH, &[(cx, BDT_CITY[1] + BDT_CITY[3]), (cx, 900.0)]),
        trail(&[(cx, 2100.0), (cx, 2900.0), (1000.0, 2900.0)]),
        trail(&[(3600.0, 1950.0), (4000.0, 2900.0)]),
    ];
    s.portals = vec![portal(Edge::West, "thanh_do", "Thành Đô"), sk_portal(Edge::East, "di_lang", "Di Lăng", 182)];
    s.spawns = vec![
        sp("thuc_dao_binh", 900.0, 900.0, 240.0, 8),
        sp("thuc_lien_no", 4000.0, 900.0, 240.0, 8),
        sp("ngo_cung_thu", 1000.0, 2900.0, 240.0, 8),
        sp("ngo_dao_binh", 4000.0, 2900.0, 240.0, 8),
        sp("thuc_dao_binh", 3600.0, 2300.0, 220.0, 8),
        sp("ngo_cung_thu", 600.0, 2300.0, 220.0, 8),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("cay", [0.0, 0.0, W, 2900.0], 8, None), ("thao_duoc", [0.0, 0.0, W, 2900.0], 8, None)];
    s.scatter = vec![("bashu_ancient_tree", all, 14, 120.0, None), ("bashu_bamboo", all, 24, 80.0, None), ("bashu_boulders", all, 10, 120.0, None)];
    put(&mut s, &[("hanzhong_yamen", cx, 1000.0), ("banner_luu", cx - 200.0, 1100.0), ("banner_luu", cx + 200.0, 1100.0), ("jiangling_boat", 2600.0, 3200.0)]);
    gates(&mut s, g);
    done(s, Some(BDT_CITY), &["gate"])
}

// ====================================================================== Di Lăng (E của Bạch Đế Thành)

fn di_lang() -> MapDef {
    let mut s = Spec::new("di_lang", "Di Lăng", 221_1008, (3, 3));
    s.region = 7;
    s.spawn = arrival(Edge::West);
    let woods = blob(2600.0, 1100.0, 1700.0, 650.0, 1081, 0.18);
    s.zones = vec![zone_rect("Di Lăng", "bowang", [0.0, 0.0, W, H]), zone_blob("Rừng Di Lăng", "forest", woods.clone())];
    s.walls = vec![([800.0, 600.0, 120.0, 90.0], "rock")];
    s.water = vec![road("river", 340.0, &[(0.0, 3050.0), (1600.0, 3000.0), (3200.0, 3100.0), (4800.0, 3020.0)])];
    s.roads = vec![
        main_road(&[(0.0, 1800.0), (1600.0, 2000.0), (3200.0, 2100.0), (4500.0, 2000.0)]),
        trail(&[(1600.0, 2000.0), (1300.0, 2700.0)]),
        trail(&[(3200.0, 2100.0), (3500.0, 2700.0)]),
        trail(&[(3200.0, 2100.0), (3000.0, 1100.0)]),
    ];
    s.roads.push(trail(&[(2400.0, 2050.0), (2400.0, 0.0)]));
    s.portals = vec![portal(Edge::West, "bach_de_thanh", "Bạch Đế Thành"), sk_portal(Edge::North, "ngu_phuc_pho", "Ngư Phúc Phố", 186), sk_portal(Edge::East, "tay_lang", "Tây Lăng", 281)];
    s.roads.push(trail(&[(4500.0, 2000.0), (4800.0, 1800.0)]));
    s.spawns = vec![
        sp("thuc_dao_binh", 1300.0, 2700.0, 260.0, 9),
        sp("thuc_lien_no", 3500.0, 2700.0, 260.0, 9),
        sp("ngo_cung_thu", 3000.0, 1100.0, 260.0, 9),
        sp("ngo_thuong_binh", 4400.0, 1400.0, 240.0, 8),
        sp("bach_nhi_binh", 1200.0, 900.0, 240.0, 8),
        sp("ngo_cung_thu", 4300.0, 2700.0, 240.0, 8),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("cay", bbox(&woods), 10, Some(woods.clone())), ("thao_duoc", [0.0, 0.0, W, 2800.0], 8, None)];
    // doanh trại Thục nối dài 700 dặm trong rừng — lều cháy, khói (hỏa thiêu liên doanh)
    s.scatter = vec![
        ("tree", bbox(&woods), 30, 100.0, Some(woods.clone())),
        ("bowang_tree_burnt", all, 18, 100.0, None),
        ("tent", bbox(&woods), 8, 220.0, Some(woods)),
        ("bowang_reeds", [0.0, 2800.0, W, 500.0], 25, 30.0, None),
    ];
    put(
        &mut s,
        &[
            ("blaze_big", 2200.0, 1500.0),
            ("blaze", 2500.0, 1600.0),
            ("smoke", 2350.0, 1400.0),
            ("burnt_cart", 2700.0, 1700.0),
            ("blaze", 3600.0, 1500.0),
            ("banner_luu", 1900.0, 1700.0),
            ("banner_ton", 4100.0, 1750.0),
            ("allied_tent_red", 4200.0, 2400.0),
        ],
    );
    done(s, None, &[])
}

pub fn maps() -> Vec<MapDef> {
    vec![hop_phi(), kinh_khau(), nhu_tu(), dong_quan(), thanh_do(), lac_duong_nguy(), bach_de_thanh(), di_lang()]
}
