//! Map Sử Ký đợt 3 (221–235). Cổng thành dùng bộ ảnh không chữ.
//!
//! ```text
//!  Vùng 4:  [kinh_khau] ─(E)─ [kien_nghiep]            kinh đô Ngô (@vu_xuong: thành Vũ Xương phía đông)
//!  Vùng 7:  [di_lang] ─(N)─ [ngu_phuc_pho]             bãi đá Bát Trận Đồ, sương
//!           [thanh_do] ─(W)─ [rung_nam_man] ─(S)─ [lu_thuy] ─(W)─ [dong_man_vuong] ─(S)─ [coc_ban_xa]
//!           [han_trung] ─(N)─ [ky_son] ─(W)─ [thien_thuy]   (@dap_trung: ruộng Đạp Trung; @tay_thanh: Tây Thành)
//! ```

use super::v8::{city, put};
use super::v9::done;
use super::*;

fn gates(s: &mut Spec, g: Vec<(String, f32, f32)>) {
    for x in g {
        s.furniture.push(x);
    }
}

fn rock_column(walls: &mut Vec<(Rect, &'static str)>, x: f32, y0: f32, y1: f32, gap_y: f32) {
    let mut y = y0;
    while y < y1 {
        if (y + 45.0 - gap_y).abs() > 200.0 {
            walls.push(([x - 60.0, y, 120.0, 90.0], "rock"));
        }
        y += 90.0;
    }
}

// ====================================================================== Kiến Nghiệp (E của Kinh Khẩu)

const KN_CITY: Rect = [900.0, 900.0, 3000.0, 2100.0];

fn kien_nghiep() -> MapDef {
    let mut s = Spec::new("kien_nghiep", "Kinh đô Kiến Nghiệp", 229_1101, (4, 2));
    s.region = 4;
    s.wall_skin = "truong_sa";
    s.spawn = arrival(Edge::West);
    let (cx, cy) = (KN_CITY[0] + KN_CITY[2] / 2.0, KN_CITY[1] + KN_CITY[3] / 2.0);
    s.zones = vec![zone_rect("Bờ Trường Giang", "huai_bank", [0.0, 0.0, W, H]), zone_rect("Kiến Nghiệp", "town", KN_CITY)];
    let (walls, g) = city(KN_CITY, false, true, true, true);
    s.walls = walls;
    s.water = vec![road("river", 400.0, &[(0.0, 380.0), (2400.0, 420.0), (4800.0, 360.0)])];
    s.roads = vec![
        main_road(&[(0.0, 1800.0), (KN_CITY[0], cy)]),
        road("street", W_MAIN, &[(KN_CITY[0], cy), (KN_CITY[0] + KN_CITY[2], cy)]),
        road("street", W_MAIN, &[(cx, KN_CITY[1] + KN_CITY[3]), (cx, 1300.0)]),
        branch(&[(KN_CITY[0] + KN_CITY[2], cy), (4400.0, cy), (4400.0, 800.0)]),
        branch(&[(cx, KN_CITY[1] + KN_CITY[3]), (cx, 3300.0), (700.0, 3300.0)]),
    ];
    s.portals = vec![portal(Edge::West, "kinh_khau", "Kinh Khẩu")];
    s.spawns = vec![
        sp("ngo_dao_binh", 4400.0, 800.0, 240.0, 9),
        sp("son_viet", 700.0, 3300.0, 240.0, 9),
        sp("ngo_cung_thu", 3600.0, 3300.0, 240.0, 9),
        sp("thuy_tac_hoai_ha", 400.0, 800.0, 220.0, 8),
        sp("son_viet", 4400.0, 2800.0, 240.0, 8),
        sp("ngo_thuong_binh", 2000.0, 3350.0, 220.0, 8),
    ];
    let land = [0.0, 700.0, W, H - 700.0];
    let inside = [KN_CITY[0] + 120.0, KN_CITY[1] + 120.0, KN_CITY[2] - 240.0, KN_CITY[3] - 240.0];
    s.nodes = vec![("cay", land, 8, None), ("thao_duoc", land, 8, None)];
    s.scatter = vec![
        ("changban_willow", land, 18, 110.0, None),
        ("truong_sa_house", inside, 12, 180.0, None),
        ("truong_an_willow", inside, 8, 120.0, None),
        ("bush", land, 20, 40.0, None),
    ];
    put(
        &mut s,
        &[
            ("truong_an_palace_hall", cx, 1400.0),
            ("banner_ton", cx - 260.0, 1480.0),
            ("banner_ton", cx + 260.0, 1480.0),
            ("truong_an_market_stall", 1500.0, 2500.0),
            ("truong_an_market_stall", 1800.0, 2500.0),
            ("truong_an_market_stall", 2100.0, 2500.0),
            ("jiangling_warship", 2400.0, 450.0),
            ("watchtower_truong_sa", KN_CITY[0] + 250.0, 1150.0),
            ("watchtower_truong_sa", KN_CITY[0] + KN_CITY[2] - 250.0, 1150.0),
        ],
    );
    gates(&mut s, g);
    done(s, Some(KN_CITY), &["gate", "gate_side", "watchtower_truong_sa"])
}

// ====================================================================== Ngư Phúc Phố – Bát Trận Đồ (N của Di Lăng)

fn ngu_phuc_pho() -> MapDef {
    let mut s = Spec::new("ngu_phuc_pho", "Ngư Phúc Phố", 222_1102, (3, 2));
    s.region = 7;
    s.spawn = arrival(Edge::South);
    s.zones = vec![zone_rect("Bãi đá Ngư Phúc", "hulao", [0.0, 0.0, W, H])];
    s.water = vec![road("river", 320.0, &[(0.0, 500.0), (2400.0, 560.0), (4800.0, 480.0)])];
    // Bát Trận Đồ: 8 cụm đá xếp vòng quanh tâm, lối đi xoắn giữa các cụm
    let (cx, cy) = (2400.0, 1700.0);
    let mut walls: Vec<(Rect, &'static str)> = vec![];
    for i in 0..8 {
        let a = i as f32 * TAU / 8.0;
        for r in [550.0f32, 900.0] {
            let (x, y) = (cx + a.cos() * r * 1.3, cy + a.sin() * r * 0.8);
            walls.push(([x - 60.0, y - 45.0, 120.0, 90.0], "rock"));
        }
    }
    s.walls = walls;
    s.roads = vec![
        main_road(&[(2400.0, 3600.0), (2400.0, 2900.0), (3300.0, 2300.0), (cx, cy)]),
        trail(&[(2400.0, 2900.0), (900.0, 2800.0)]),
        trail(&[(3300.0, 2300.0), (4200.0, 1300.0)]),
    ];
    s.portals = vec![portal(Edge::South, "di_lang", "Di Lăng")];
    s.spawns = vec![
        sp("ngo_dao_binh", 900.0, 2800.0, 240.0, 9),
        sp("ngo_cung_thu", 4200.0, 1300.0, 240.0, 9),
        sp("ngo_thuong_binh", 700.0, 1200.0, 240.0, 9),
        sp("ngo_dao_binh", 4200.0, 2900.0, 240.0, 9),
        sp("ngo_cung_thu", 3800.0, 900.0, 220.0, 7),
        sp("ngo_thuong_binh", 1300.0, 900.0, 220.0, 7),
    ];
    let land = [0.0, 800.0, W, H - 800.0];
    s.nodes = vec![("quang_sat", land, 10, None), ("huyen_thiet", land, 2, None)];
    s.scatter = vec![("bashu_mist", land, 20, 60.0, None), ("boulders", land, 14, 120.0, None), ("bashu_fern", land, 20, 30.0, None)];
    put(&mut s, &[("stele", cx, cy + 40.0), ("rune_pillar", cx - 200.0, cy - 60.0), ("rune_pillar", cx + 200.0, cy - 60.0)]);
    done(s, None, &[])
}

// ====================================================================== Rừng Nam Man (W của Thành Đô)

fn rung_nam_man() -> MapDef {
    let mut s = Spec::new("rung_nam_man", "Rừng Nam Man", 223_1103, (0, 3));
    s.region = 7;
    s.spawn = arrival(Edge::East);
    s.zones = vec![zone_rect("Rừng Nam Man", "bashu", [0.0, 0.0, W, H])];
    s.walls = vec![([900.0, 600.0, 120.0, 90.0], "rock"), ([3500.0, 3000.0, 120.0, 80.0], "rock")];
    s.roads = vec![
        main_road(&[(4800.0, 1800.0), (3300.0, 1900.0), (2400.0, 1700.0), (2400.0, 3600.0)]),
        trail(&[(3300.0, 1900.0), (3600.0, 800.0)]),
        trail(&[(2400.0, 1700.0), (1000.0, 1500.0)]),
        trail(&[(2400.0, 2700.0), (1000.0, 2900.0)]),
    ];
    s.portals = vec![portal(Edge::East, "thanh_do", "Thành Đô"), sk_portal(Edge::South, "lu_thuy", "Sông Lô", 198)];
    s.spawns = vec![
        sp("man_binh", 1000.0, 1500.0, 260.0, 9),
        sp("man_cung_doc", 3600.0, 800.0, 260.0, 9),
        sp("ran_doc_nam_trung", 1000.0, 2900.0, 260.0, 9),
        sp("man_binh", 3700.0, 2800.0, 240.0, 8),
        sp("bao_hoa", 1200.0, 500.0, 220.0, 8),
        sp("man_cung_doc", 3600.0, 2100.0, 220.0, 7),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("cay", all, 12, None), ("thao_duoc", all, 10, None), ("linh_chi", all, 3, None)];
    s.scatter = vec![
        ("bashu_ancient_tree", all, 25, 120.0, None),
        ("bashu_bamboo", all, 35, 80.0, None),
        ("bashu_vines", all, 20, 80.0, None),
        ("bashu_fern", all, 50, 30.0, None),
        ("bashu_mist", all, 10, 60.0, None),
    ];
    put(&mut s, &[("huai_hut", 1300.0, 1300.0), ("huai_hut", 3900.0, 2600.0), ("fire", 1150.0, 1450.0), ("luong_chau_yurt", 3400.0, 650.0)]);
    done(s, None, &[])
}

// ====================================================================== Sông Lô (S của Rừng Nam Man)

fn lu_thuy() -> MapDef {
    let mut s = Spec::new("lu_thuy", "Sông Lô", 225_1104, (0, 4));
    s.region = 7;
    s.spawn = arrival(Edge::North);
    s.zones = vec![zone_rect("Sông Lô", "swamp", [0.0, 0.0, W, H])];
    s.water = vec![road("river", 360.0, &[(0.0, 2500.0), (1600.0, 2050.0), (3200.0, 1850.0), (4800.0, 1950.0)])];
    s.bridges.push([2230.0, 1700.0, 340.0, 440.0]);
    s.roads = vec![
        main_road(&[(2400.0, 0.0), (2400.0, 2900.0), (600.0, 2900.0)]),
        trail(&[(900.0, 900.0), (300.0, 1800.0), (0.0, 1800.0)]),
        trail(&[(2400.0, 900.0), (900.0, 900.0)]),
        trail(&[(2400.0, 900.0), (4000.0, 1000.0)]),
        trail(&[(2400.0, 2900.0), (4000.0, 3000.0)]),
    ];
    s.portals = vec![portal(Edge::North, "rung_nam_man", "Rừng Nam Man"), sk_portal(Edge::West, "dong_man_vuong", "Động Man Vương", 203)];
    s.spawns = vec![
        sp("ca_sau_lu_thuy", 900.0, 1500.0, 260.0, 9),
        sp("ca_sau_lu_thuy", 3800.0, 2400.0, 260.0, 9),
        sp("ran_doc_nam_trung", 900.0, 900.0, 240.0, 9),
        sp("man_binh", 4000.0, 1000.0, 240.0, 8),
        sp("ran_doc_nam_trung", 4000.0, 3000.0, 240.0, 8),
        sp("man_cung_doc", 1500.0, 3200.0, 220.0, 7),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 12, None), ("cay", all, 6, None)];
    s.scatter = vec![("reeds", all, 80, 40.0, None), ("dead_tree_swamp", all, 25, 100.0, None), ("bashu_mist", all, 18, 60.0, None), ("bashu_fern", all, 30, 30.0, None)];
    done(s, None, &[])
}

// ====================================================================== Động Man Vương (W của Sông Lô)

fn dong_man_vuong() -> MapDef {
    let mut s = Spec::new("dong_man_vuong", "Động Man Vương", 225_1105, (-1, 4));
    s.region = 7;
    s.spawn = arrival(Edge::East);
    let village = [1300.0, 1100.0, 2200.0, 1400.0];
    s.zones = vec![zone_rect("Bản Man", "bashu", [0.0, 0.0, W, H]), zone_rect("Bản làng", "camp", village)];
    s.walls = vec![([300.0, 2900.0, 120.0, 80.0], "rock")];
    s.roads = vec![
        main_road(&[(4800.0, 1800.0), (2400.0, 1800.0), (2400.0, 3600.0)]),
        road("street", W_BRANCH, &[(1400.0, 1800.0), (2400.0, 1800.0)]),
        trail(&[(2400.0, 1800.0), (2400.0, 600.0)]),
        trail(&[(2400.0, 2700.0), (900.0, 2900.0)]),
    ];
    s.portals = vec![portal(Edge::East, "lu_thuy", "Sông Lô"), sk_portal(Edge::South, "coc_ban_xa", "Cốc Bàn Xà", 210)];
    s.spawns = vec![
        sp("ho_bao_man_vuong", 900.0, 2900.0, 260.0, 9),
        sp("man_binh", 3800.0, 2800.0, 260.0, 9),
        sp("bao_hoa", 3900.0, 800.0, 240.0, 8),
        sp("man_cung_doc", 900.0, 700.0, 240.0, 8),
        sp("ho_bao_man_vuong", 3700.0, 1300.0, 220.0, 8),
        sp("man_binh", 1400.0, 3300.0, 220.0, 8),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("cay", all, 10, None), ("thao_duoc", all, 8, None)];
    s.scatter = vec![("bashu_ancient_tree", all, 20, 120.0, None), ("bashu_bamboo", all, 25, 80.0, None), ("bashu_fern", all, 40, 30.0, None)];
    // bản làng nhà sàn quanh sân, hang đá (động) của Man Vương phía bắc
    put(
        &mut s,
        &[
            ("mangdang_cave", 2400.0, 520.0),
            ("huai_hut", 1600.0, 1350.0),
            ("huai_hut", 2000.0, 1350.0),
            ("huai_hut", 2800.0, 1350.0),
            ("huai_hut", 3200.0, 1350.0),
            ("huai_hut", 1700.0, 2400.0),
            ("huai_hut", 3100.0, 2400.0),
            ("fire", 2400.0, 2050.0),
            ("war_drum", 2700.0, 2100.0),
            ("huai_fish_rack", 2100.0, 2150.0),
        ],
    );
    done(s, None, &[])
}

// ====================================================================== Cốc Bàn Xà (S của Động Man Vương)

fn coc_ban_xa() -> MapDef {
    let mut s = Spec::new("coc_ban_xa", "Cốc Bàn Xà", 225_1106, (-1, 5));
    s.region = 7;
    s.spawn = arrival(Edge::North);
    s.zones = vec![zone_rect("Cốc Bàn Xà", "bowang", [0.0, 0.0, W, H])];
    // hẻm núi uốn rắn: hai vách đá chạy dọc, lối giữa
    let mut walls: Vec<(Rect, &'static str)> = vec![];
    rock_column(&mut walls, 1700.0, 800.0, 3400.0, -9999.0);
    rock_column(&mut walls, 3100.0, 800.0, 3400.0, -9999.0);
    s.walls = walls;
    s.roads = vec![main_road(&[(2400.0, 0.0), (2400.0, 800.0), (2200.0, 1700.0), (2600.0, 2500.0), (2400.0, 3300.0)]), trail(&[(2400.0, 700.0), (900.0, 700.0)]), trail(&[(2400.0, 700.0), (3900.0, 700.0)])];
    s.portals = vec![portal(Edge::North, "dong_man_vuong", "Động Man Vương")];
    s.spawns = vec![
        sp("dang_giap_binh", 2400.0, 1300.0, 220.0, 9),
        sp("dang_giap_binh", 2400.0, 2200.0, 220.0, 9),
        sp("ngot_dot_cot", 2400.0, 3100.0, 0.0, 1),
        sp("man_binh", 900.0, 700.0, 240.0, 9),
        sp("man_cung_doc", 3900.0, 700.0, 240.0, 9),
        sp("dang_giap_binh", 900.0, 2400.0, 240.0, 8),
        sp("dang_giap_binh", 3900.0, 2400.0, 240.0, 8),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("quang_sat", all, 8, None), ("thao_duoc", all, 6, None)];
    s.scatter = vec![("bowang_tree_burnt", all, 20, 100.0, None), ("bowang_rocks", all, 25, 80.0, None), ("baima_dry_grass", all, 30, 30.0, None)];
    // bẫy lửa: xe cỏ khô, lửa dọc hẻm
    put(&mut s, &[("burnt_cart", 2300.0, 1500.0), ("blaze", 2550.0, 1900.0), ("blaze_big", 2300.0, 2700.0), ("smoke", 2500.0, 2300.0), ("xinye_haystack", 2650.0, 1200.0)]);
    done(s, None, &[])
}

// ====================================================================== Kỳ Sơn (N của Hán Trung)

fn ky_son() -> MapDef {
    let mut s = Spec::new("ky_son", "Kỳ Sơn – Lũng Thượng", 228_1107, (0, 0));
    s.region = 7;
    s.spawn = arrival(Edge::South);
    let wheat = blob(3500.0, 2500.0, 900.0, 550.0, 1171, 0.15);
    s.zones = vec![zone_rect("Kỳ Sơn", "dingjun", [0.0, 0.0, W, H]), zone_blob("Ruộng lúa mạch", "rice_field", wheat.clone())];
    let main = [(2400.0, 3600.0), (2400.0, 2600.0), (2300.0, 1600.0), (2400.0, 800.0)];
    let mut walls = cliff_band("cliff", 150.0, 4650.0, 1300.0, 30.0, 1.1, &[(line_x_at(&main, 1300.0), 340.0)]);
    walls.push(([1000.0, 2800.0, 120.0, 90.0], "rock"));
    s.walls = walls;
    s.roads = vec![
        main_road(&main),
        road("main", W_MAIN, &[(2400.0, 1800.0), (0.0, 1800.0)]),
        branch(&[(2400.0, 2600.0), (3500.0, 2500.0)]),
        trail(&[(2300.0, 1600.0), (3900.0, 1700.0)]),
        trail(&[(2400.0, 800.0), (1200.0, 700.0)]),
    ];
    s.portals = vec![portal(Edge::South, "han_trung", "Hán Trung"), sk_portal(Edge::West, "thien_thuy", "Thiên Thủy", 218), sk_portal(Edge::North, "nhai_dinh", "Nhai Đình", 217)];
    s.roads.push(trail(&[(2400.0, 800.0), (2400.0, 0.0)]));
    s.spawns = vec![
        sp("nguy_thuong_binh", 1200.0, 700.0, 260.0, 9),
        sp("nguy_trong_ky", 3900.0, 1700.0, 260.0, 9),
        sp("vuon_nui", 3800.0, 600.0, 240.0, 8),
        sp("chim_ung_thao_nguyen", 900.0, 2600.0, 260.0, 8),
        sp("nguy_no_thu", 3700.0, 3200.0, 220.0, 8),
        sp("khuong_ky", 1200.0, 3300.0, 220.0, 8),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("quang_sat", all, 8, None), ("thao_duoc", bbox(&wheat), 6, Some(wheat.clone())), ("huyen_thiet", [150.0, 150.0, 4500.0, 1000.0], 2, None)];
    s.scatter = vec![
        ("dingjun_pine", all, 40, 100.0, None),
        ("dingjun_rock", all, 40, 50.0, None),
        ("rice_bund", bbox(&wheat), 14, 60.0, Some(wheat.clone())),
        ("xinye_haystack", bbox(&wheat), 6, 90.0, Some(wheat)),
    ];
    put(&mut s, &[("dingjun_rampart", 2000.0, 1000.0), ("dingjun_rampart", 2800.0, 1000.0), ("banner_luu", 2150.0, 1150.0), ("dingjun_tent", 1700.0, 2300.0), ("dingjun_tent", 3000.0, 2100.0)]);
    done(s, None, &[])
}

// ====================================================================== Thiên Thủy (W của Kỳ Sơn)

const TT_CITY: Rect = [700.0, 800.0, 2500.0, 1900.0];

fn thien_thuy() -> MapDef {
    let mut s = Spec::new("thien_thuy", "Thành Thiên Thủy", 228_1108, (-1, 0));
    s.region = 7;
    s.wall_skin = "dich_kinh";
    s.spawn = arrival(Edge::East);
    let (cx, cy) = (TT_CITY[0] + TT_CITY[2] / 2.0, TT_CITY[1] + TT_CITY[3] / 2.0);
    s.zones = vec![zone_rect("Lũng Hữu", "dingjun", [0.0, 0.0, W, H]), zone_rect("Thiên Thủy", "town", TT_CITY)];
    let (walls, g) = city(TT_CITY, false, true, false, true);
    s.walls = walls;
    s.roads = vec![
        main_road(&[(4800.0, 1800.0), (TT_CITY[0] + TT_CITY[2], cy)]),
        road("street", W_MAIN, &[(TT_CITY[0] + TT_CITY[2], cy), (TT_CITY[0] + 300.0, cy)]),
        road("street", W_BRANCH, &[(cx, TT_CITY[1] + TT_CITY[3]), (cx, 1200.0)]),
        branch(&[(3900.0, 1800.0), (3900.0, 3100.0), (cx, 3100.0), (cx, TT_CITY[1] + TT_CITY[3])]),
        trail(&[(3900.0, 1800.0), (4000.0, 700.0)]),
    ];
    s.portals = vec![portal(Edge::East, "ky_son", "Kỳ Sơn")];
    s.spawns = vec![
        sp("nguy_thuong_binh", 4000.0, 700.0, 260.0, 9),
        sp("thuc_dao_binh", 4100.0, 3000.0, 260.0, 9),
        sp("nguy_trong_ky", 1200.0, 3200.0, 240.0, 9),
        sp("thuc_lien_no", 3000.0, 3300.0, 220.0, 8),
        sp("nguy_thuong_binh", 400.0, 400.0, 220.0, 8),
        sp("khuong_ky", 3300.0, 400.0, 220.0, 7),
    ];
    let all = [0.0, 0.0, W, H];
    let inside = [TT_CITY[0] + 120.0, TT_CITY[1] + 120.0, TT_CITY[2] - 240.0, TT_CITY[3] - 240.0];
    s.nodes = vec![("quang_sat", all, 8, None), ("thao_duoc", all, 6, None)];
    s.scatter = vec![("dingjun_pine", [3300.0, 0.0, 1500.0, H], 20, 100.0, None), ("dingjun_rock", all, 30, 50.0, None), ("ye_house", inside, 8, 180.0, None)];
    put(&mut s, &[("hanzhong_yamen", cx, 1250.0), ("banner_tao", cx - 200.0, 1350.0), ("banner_tao", cx + 200.0, 1350.0), ("dich_kinh_granary", 1200.0, 2200.0)]);
    gates(&mut s, g);
    done(s, Some(TT_CITY), &["gate", "gate_side"])
}

pub fn maps() -> Vec<MapDef> {
    vec![kien_nghiep(), ngu_phuc_pho(), rung_nam_man(), lu_thuy(), dong_man_vuong(), coc_ban_xa(), ky_son(), thien_thuy()]
}
