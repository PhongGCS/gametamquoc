//! Map Sử Ký đợt 5 (252–280). Cổng thành dùng bộ ảnh không chữ.
//!
//! ```text
//!  Vùng 4:  [nhu_tu] ─(S)─ [dong_hung]                         đê, hồ Sào đóng băng, tuyết
//!  Vùng 7:  [rung_ba_thuc] ─(W)─ [kiem_cac]                    đèo hiểm, vách đá
//!           [am_binh] ─(S)─ [mien_truc]                        thành nhỏ, đồng bằng Thục
//!           [di_lang] ─(E)─ [tay_lang] ─(E)─ [xich_sat_giang]   thành bên sông; xích sắt, lâu thuyền
//! ```

use super::v8::{city, put};
use super::v9::done;
use super::*;

fn gates(s: &mut Spec, g: Vec<(String, f32, f32)>) {
    for x in g {
        s.furniture.push(x);
    }
}

// ====================================================================== Đông Hưng (S của Nhu Tu)

fn dong_hung() -> MapDef {
    let mut s = Spec::new("dong_hung", "Đông Hưng", 252_1301, (2, 4));
    s.region = 4;
    s.spawn = arrival(Edge::North);
    // hồ Sào đóng băng phía tây; đê Đông Hưng chắn ngang, hai thành nhỏ hai đầu đê; núi Thất Bảo phía đông
    let hill = blob(4100.0, 900.0, 600.0, 500.0, 1311, 0.15);
    s.zones = vec![zone_rect("Đông Hưng", "ye_snow", [0.0, 0.0, W, H]), zone_blob("Núi Thất Bảo", "hill", hill.clone())];
    s.water = vec![road("river", 800.0, &[(500.0, 0.0), (550.0, 1800.0), (500.0, 3600.0)])];
    s.walls = vec![([1500.0, 2250.0, 700.0, 60.0], "cliff"), ([2600.0, 2250.0, 1000.0, 60.0], "cliff"), ([1700.0, 900.0, 120.0, 90.0], "rock")];
    s.roads = vec![
        main_road(&[(2400.0, 0.0), (2400.0, 2500.0)]),
        branch(&[(2400.0, 2500.0), (1300.0, 2500.0)]),
        branch(&[(2400.0, 2500.0), (3900.0, 2500.0)]),
        trail(&[(2400.0, 1200.0), (4000.0, 1300.0)]),
        trail(&[(2400.0, 1200.0), (1500.0, 1500.0)]),
    ];
    s.portals = vec![portal(Edge::North, "nhu_tu", "Nhu Tu")];
    s.spawns = vec![
        sp("nguy_thuong_binh", 1500.0, 1500.0, 260.0, 9),
        sp("nguy_trong_ky", 4000.0, 1700.0, 260.0, 9),
        sp("soi_tuyet", 1500.0, 3100.0, 240.0, 9),
        sp("nguy_thuong_binh", 4200.0, 2500.0, 240.0, 8),
        sp("soi_tuyet", 3900.0, 600.0, 240.0, 8),
        sp("han_tong", 3300.0, 2450.0, 0.0, 1),
    ];
    let all = [0.0, 0.0, W, H];
    let land = [1000.0, 0.0, W - 1000.0, H];
    s.nodes = vec![("quang_sat", land, 8, None), ("cay", land, 8, None)];
    s.scatter = vec![("ye_pine", land, 30, 110.0, None), ("ye_snow_rock", land, 35, 50.0, None), ("dingjun_boulders", bbox(&hill), 6, 120.0, Some(hill)), ("reeds", [700.0, 0.0, 500.0, H], 20, 40.0, None)];
    put(
        &mut s,
        &[
            ("watchtower_truong_sa", 1300.0, 2350.0),
            ("watchtower_truong_sa", 3900.0, 2350.0),
            ("banner_ton", 1450.0, 2400.0),
            ("banner_tao", 3700.0, 2400.0),
            ("huai_jetty", 1000.0, 1800.0),
            ("dich_kinh_tent", 2000.0, 1000.0),
            ("dich_kinh_campfire", 2150.0, 1100.0),
        ],
    );
    done(s, None, &[])
}

// ====================================================================== Kiếm Các (W của Rừng Ba Thục)

fn kiem_cac() -> MapDef {
    let mut s = Spec::new("kiem_cac", "Kiếm Các", 263_1302, (0, 2));
    s.region = 7;
    s.spawn = arrival(Edge::East);
    s.zones = vec![zone_rect("Kiếm Các", "hulao", [0.0, 0.0, W, H])];
    // hai dãy vách đá dựng như kiếm, cửa ải ở khe giữa; sạn đạo chạy phía tây
    let main = [(4800.0, 1800.0), (3300.0, 1800.0), (2400.0, 1800.0), (1200.0, 1700.0), (900.0, 700.0)];
    let mut walls = vec![];
    let mut y: f32 = 150.0;
    while y < 3450.0 {
        if (y + 45.0 - 1800.0).abs() > 220.0 {
            walls.push(([2340.0, y, 120.0, 90.0], "cliff"));
        }
        y += 90.0;
    }
    s.walls = walls;
    s.roads = vec![
        main_road(&main),
        trail(&[(3300.0, 1800.0), (3800.0, 700.0)]),
        trail(&[(3300.0, 1800.0), (3900.0, 3000.0)]),
        trail(&[(1200.0, 1700.0), (1000.0, 3000.0)]),
    ];
    s.portals = vec![portal(Edge::East, "rung_ba_thuc", "Rừng Ba Thục")];
    s.spawns = vec![
        sp("nguy_no_thu", 1000.0, 3000.0, 260.0, 9),
        sp("xe_ban_da", 900.0, 700.0, 240.0, 8),
        sp("vuon_nui", 3800.0, 700.0, 240.0, 9),
        sp("vuon_nui", 3900.0, 3000.0, 240.0, 9),
        sp("nguy_trong_ky", 1500.0, 2600.0, 220.0, 7),
        sp("xe_ban_da", 1600.0, 900.0, 220.0, 7),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("quang_sat", all, 10, None), ("cay", all, 8, None), ("huyen_thiet", [150.0, 150.0, 2000.0, 800.0], 2, None)];
    s.scatter = vec![("hulao_cliff", all, 16, 140.0, None), ("dingjun_pine", all, 30, 100.0, None), ("dingjun_rock", all, 35, 50.0, None)];
    put(&mut s, &[("watchtower_truong_sa", 2650.0, 1550.0), ("banner_luu", 2600.0, 2050.0), ("banner_luu", 2600.0, 1550.0), ("guandu_catapult", 1500.0, 1400.0), ("banner_tao", 1300.0, 1450.0)]);
    done(s, None, &[])
}

// ====================================================================== Miên Trúc (S của Âm Bình)

const MT_CITY: Rect = [1600.0, 1700.0, 1600.0, 1200.0];

fn mien_truc() -> MapDef {
    let mut s = Spec::new("mien_truc", "Thành Miên Trúc", 263_1303, (-1, 2));
    s.region = 7;
    s.wall_skin = "truong_sa";
    s.spawn = arrival(Edge::North);
    let (cx, _cy) = (MT_CITY[0] + MT_CITY[2] / 2.0, MT_CITY[1] + MT_CITY[3] / 2.0);
    let rice = blob(900.0, 1100.0, 600.0, 400.0, 1303, 0.15);
    s.zones = vec![zone_rect("Đồng bằng Thục", "bashu", [0.0, 0.0, W, H]), zone_rect("Miên Trúc", "town", MT_CITY), zone_blob("Ruộng", "rice_field", rice.clone())];
    let (walls, g) = city(MT_CITY, true, false, false, false);
    s.walls = walls;
    s.roads = vec![
        main_road(&[(2400.0, 0.0), (2400.0, MT_CITY[1])]),
        road("street", W_BRANCH, &[(cx, MT_CITY[1]), (cx, 2600.0)]),
        branch(&[(2400.0, 900.0), (4000.0, 900.0), (4000.0, 3100.0)]),
        trail(&[(2400.0, 900.0), (900.0, 1100.0), (800.0, 3100.0)]),
    ];
    s.portals = vec![portal(Edge::North, "am_binh", "Âm Bình")];
    s.spawns = vec![
        sp("nguy_trong_ky", 4000.0, 3100.0, 260.0, 9),
        sp("ho_ve_quan", 800.0, 3100.0, 260.0, 9),
        sp("nguy_thuong_binh", 4100.0, 1700.0, 240.0, 8),
        sp("dang_trung", 3600.0, 3300.0, 0.0, 1),
        sp("su_toan", 1300.0, 3300.0, 0.0, 1),
    ];
    let all = [0.0, 0.0, W, H];
    let inside = [MT_CITY[0] + 120.0, MT_CITY[1] + 120.0, MT_CITY[2] - 240.0, MT_CITY[3] - 240.0];
    s.nodes = vec![("cay", all, 8, None), ("thao_duoc", bbox(&rice), 6, Some(rice.clone()))];
    s.scatter = vec![
        ("bashu_bamboo", all, 30, 80.0, None),
        ("bashu_fern", all, 30, 30.0, None),
        ("rice_bund", bbox(&rice), 10, 60.0, Some(rice)),
        ("truong_sa_house", inside, 6, 180.0, None),
    ];
    put(&mut s, &[("hanzhong_yamen", cx, 2400.0), ("banner_luu", cx - 200.0, 2500.0), ("banner_luu", cx + 200.0, 2500.0), ("banner_tao", 2400.0, 650.0), ("dingjun_tent", 2700.0, 600.0)]);
    gates(&mut s, g);
    done(s, Some(MT_CITY), &["gate", "gate_side"])
}

// ====================================================================== Tây Lăng (E của Di Lăng)

const TL_CITY: Rect = [1500.0, 900.0, 2000.0, 1500.0];

fn tay_lang() -> MapDef {
    let mut s = Spec::new("tay_lang", "Thành Tây Lăng", 272_1304, (4, 3));
    s.region = 7;
    s.wall_skin = "uyen";
    s.spawn = arrival(Edge::West);
    let (cx, cy) = (TL_CITY[0] + TL_CITY[2] / 2.0, TL_CITY[1] + TL_CITY[3] / 2.0);
    s.zones = vec![zone_rect("Bờ Trường Giang", "huai_bank", [0.0, 0.0, W, H]), zone_rect("Tây Lăng", "town", TL_CITY)];
    let (mut walls, g) = city(TL_CITY, false, true, true, true);
    // lũy vây (vòng trong) của Lục Kháng quanh thành, chừa lối
    walls.push(([900.0, 2850.0, cx - 260.0 - 900.0, 30.0], "fence"));
    walls.push(([cx + 260.0, 2850.0, 4200.0 - cx - 260.0, 30.0], "fence"));
    s.walls = walls;
    s.water = vec![road("river", 380.0, &[(0.0, 3350.0), (2400.0, 3300.0), (4800.0, 3380.0)])];
    s.roads = vec![
        main_road(&[(0.0, 1800.0), (TL_CITY[0], cy)]),
        road("street", W_MAIN, &[(TL_CITY[0], cy), (TL_CITY[0] + TL_CITY[2], cy)]),
        main_road(&[(TL_CITY[0] + TL_CITY[2], cy), (4800.0, 1800.0)]),
        branch(&[(cx, TL_CITY[1] + TL_CITY[3]), (cx, 3100.0)]),
        trail(&[(4100.0, 1800.0), (4100.0, 600.0)]),
        trail(&[(700.0, 1800.0), (700.0, 600.0)]),
        trail(&[(cx, 2700.0), (4300.0, 2700.0)]),
    ];
    s.portals = vec![portal(Edge::West, "di_lang", "Di Lăng"), sk_portal(Edge::East, "xich_sat_giang", "Xích Sắt Trường Giang", 293)];
    s.spawns = vec![
        sp("tan_bo_binh", 700.0, 600.0, 260.0, 9),
        sp("tan_ky_binh", 4100.0, 600.0, 260.0, 9),
        sp("tan_bo_binh", 4300.0, 2500.0, 220.0, 8),
        sp("ngo_cung_thu", 600.0, 2600.0, 220.0, 8),
        sp("duong_trieu", 3600.0, 400.0, 0.0, 1),
    ];
    let all = [0.0, 0.0, W, H];
    let inside = [TL_CITY[0] + 120.0, TL_CITY[1] + 120.0, TL_CITY[2] - 240.0, TL_CITY[3] - 240.0];
    s.nodes = vec![("cay", [0.0, 0.0, W, 2700.0], 8, None), ("thao_duoc", [0.0, 0.0, W, 2700.0], 8, None)];
    s.scatter = vec![
        ("changban_willow", all, 16, 110.0, None),
        ("bashu_bamboo", [0.0, 0.0, 1300.0, 2700.0], 12, 80.0, None),
        ("truong_sa_house", inside, 8, 180.0, None),
        ("bush", all, 25, 40.0, None),
    ];
    put(&mut s, &[("hanzhong_yamen", cx, 1250.0), ("banner_ton", cx - 220.0, 1350.0), ("banner_ton", cx + 220.0, 1350.0), ("huai_jetty", cx + 500.0, 3080.0), ("jiangling_warship", 3600.0, 3350.0)]);
    gates(&mut s, g);
    done(s, Some(TL_CITY), &["gate", "gate_side"])
}

// ====================================================================== Xích sắt Trường Giang – Thạch Đầu (E của Tây Lăng)

fn xich_sat_giang() -> MapDef {
    let mut s = Spec::new("xich_sat_giang", "Xích Sắt Trường Giang", 279_1305, (5, 3));
    s.region = 7;
    s.spawn = arrival(Edge::West);
    s.zones = vec![zone_rect("Trường Giang", "huai_bank", [0.0, 0.0, W, H])];
    // sông lớn phía nam; bờ bắc trại Tấn, bờ nam trại Ngô (Thạch Đầu); cầu phao nối ngang
    s.water = vec![road("river", 700.0, &[(0.0, 2400.0), (2400.0, 2350.0), (4800.0, 2450.0)])];
    s.bridges.push([2200.0, 1900.0, 400.0, 900.0]);
    s.roads = vec![
        main_road(&[(0.0, 1800.0), (2400.0, 1700.0), (2400.0, 3100.0), (4000.0, 3150.0)]),
        trail(&[(2400.0, 1700.0), (2400.0, 700.0), (4000.0, 700.0)]),
        trail(&[(2400.0, 1700.0), (4000.0, 1700.0)]),
        trail(&[(2400.0, 3100.0), (900.0, 3200.0)]),
        trail(&[(2400.0, 700.0), (900.0, 600.0)]),
    ];
    s.portals = vec![portal(Edge::West, "tay_lang", "Tây Lăng")];
    s.spawns = vec![
        sp("chuy_sat_ngam", 1200.0, 1850.0, 240.0, 9),
        sp("chuy_sat_ngam", 3600.0, 1850.0, 240.0, 9),
        sp("ngo_thuy_quan", 900.0, 3200.0, 260.0, 10),
        sp("ngo_thuy_quan", 4000.0, 3150.0, 260.0, 10),
        sp("lau_thuyen", 3500.0, 2950.0, 240.0, 6),
        sp("ngo_cung_thu", 4000.0, 700.0, 240.0, 8),
        sp("tan_bo_binh", 900.0, 600.0, 240.0, 8),
    ];
    let north = [0.0, 0.0, W, 1900.0];
    let south = [0.0, 2850.0, W, 750.0];
    s.nodes = vec![("cay", north, 6, None), ("thao_duoc", south, 6, None)];
    s.scatter = vec![("reeds", [0.0, 1800.0, W, 1300.0], 40, 40.0, None), ("changban_willow", north, 12, 110.0, None), ("bush", south, 16, 40.0, None)];
    put(
        &mut s,
        &[
            ("banner_tao", 2200.0, 1500.0),
            ("supply_cart", 2700.0, 1500.0),
            ("command_tent", 1700.0, 1100.0),
            ("jiangling_warship", 1200.0, 2400.0),
            ("jiangling_warship", 3700.0, 2450.0),
            ("banner_ton", 2150.0, 3000.0),
            ("blaze", 1600.0, 2300.0),
        ],
    );
    done(s, None, &[])
}

pub fn maps() -> Vec<MapDef> {
    vec![dong_hung(), kiem_cac(), mien_truc(), tay_lang(), xich_sat_giang()]
}
