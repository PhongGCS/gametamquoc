//! Map Sử Ký đợt 1 (193–208): gắn vào mép trống của map lá có sẵn, đi bộ tới được (cấp tối thiểu ở cổng phía map cũ).
//!
//! ```text
//!  Vùng 4:  [boc_duong] ─(W của)─ [nui_mang_dang]        Thành Bộc Dương (biến thể @chay: góc đông bắc cháy)
//!           [ben_song_hoai] ─(S)─ [giang_dong]            Giang Đông: sông, ruộng, miếu, trại Ngô
//!           [hua_xuong] ─(W của)─ [tho_xuan]              Kinh đô Hứa Xương (@thien_vi: đài nhường ngôi phía bắc)
//!  Vùng 5:  [o_sao] ─(E)─ [ngu_quan]                      Đường năm cửa ải (@co_thanh: Cổ Thành đổ nát cuối đường)
//!           [bach_lang_son] ─(W của)─ [thanh_nghiep]      Bạch Lang Sơn, thảo nguyên tuyết
//!  Vùng 6:  [long_trung] ─(W của)─ [giang_lang]           Long Trung, rừng trúc, thảo lư (@tuyet: đồi tuyết đông bắc)
//!           [doc_truong_ban] ─(E)─ [tuong_phan]           Tương Dương – Phàn Thành hai bờ sông (@lut: Phàn Thành ngập)
//!           [xich_bich] ─(N)─ [sai_tang]                  Thủy trại Sài Tang
//! ```
//! Biến thể `map@x`: đồ vật trong server/content/su_ky/placements.tsv (dòng `prop`). NPC Sử Ký tự vào khu phố (district.rs).

use super::v8::{city, clear_wall_band, fenced, put};
use super::*;

pub(super) fn done(s: Spec, city_rect: Option<Rect>, keep: &[&str]) -> MapDef {
    let mut m = s.finish();
    if let Some(c) = city_rect {
        clear_wall_band(&mut m, &c, keep);
    }
    m.build_nav(&[]);
    fix_reach(&mut m, &[]);
    m
}

// ====================================================================== Bộc Dương (W của Núi Mang Đãng)

const BD_CITY: Rect = [600.0, 700.0, 2600.0, 2000.0];

fn boc_duong() -> MapDef {
    let mut s = Spec::new("boc_duong", "Thành Bộc Dương", 194_0901, (0, 0));
    s.region = 4;
    s.wall_skin = "uyen"; // cổng không có chữ (xuzhou có "徐州")
    s.spawn = arrival(Edge::East);
    let (cx, cy) = (BD_CITY[0] + BD_CITY[2] / 2.0, BD_CITY[1] + BD_CITY[3] / 2.0);
    s.zones = vec![zone_rect("Ngoại thành Bộc Dương", "xuzhou", [0.0, 0.0, W, H]), zone_rect("Thành Bộc Dương", "town", BD_CITY)];
    let (mut walls, gates) = city(BD_CITY, false, true, false, true);
    walls.extend([([4200.0, 600.0, 120.0, 90.0], "rock"), ([3900.0, 3100.0, 120.0, 80.0], "rock")]);
    s.walls = walls;
    s.roads = vec![
        main_road(&[(4800.0, 1800.0), (4100.0, 1780.0), (BD_CITY[0] + BD_CITY[2], cy)]),
        road("street", W_MAIN, &[(BD_CITY[0] + BD_CITY[2], cy), (BD_CITY[0], cy)]),
        road("street", W_BRANCH, &[(cx, BD_CITY[1] + BD_CITY[3]), (cx, 1000.0)]),
        branch(&[(4100.0, 1780.0), (3800.0, 3000.0), (cx, 3050.0), (cx, BD_CITY[1] + BD_CITY[3])]),
        trail(&[(4100.0, 1780.0), (4200.0, 800.0)]),
    ];
    s.portals = vec![portal(Edge::East, "nui_mang_dang", "Núi Mang Đãng")];
    s.spawns = vec![
        sp("tinh_chau_lang_ky", 4200.0, 800.0, 260.0, 7),
        sp("tinh_chau_lang_ky", 3900.0, 2800.0, 260.0, 7),
        sp("dao_tac_mang_dang", 1200.0, 3150.0, 260.0, 7),
        sp("dao_tac_mang_dang", 2700.0, 3200.0, 240.0, 6),
        sp("tinh_chau_lang_ky", 1200.0, 1200.0, 240.0, 6),
    ];
    let all = [0.0, 0.0, W, H];
    let inside = [BD_CITY[0] + 120.0, BD_CITY[1] + 120.0, BD_CITY[2] - 240.0, BD_CITY[3] - 240.0];
    s.nodes = vec![("quang_sat", [3400.0, 150.0, 1300.0, 3300.0], 6, None), ("thao_duoc", all, 8, None)];
    s.scatter = vec![
        ("tree", [3300.0, 0.0, 1500.0, H], 20, 100.0, None),
        ("rock", all, 25, 40.0, None),
        ("bush", all, 25, 40.0, None),
        ("xuzhou_house", inside, 8, 180.0, None),
        ("xuzhou_well", inside, 2, 120.0, None),
    ];
    put(
        &mut s,
        &[
            ("hanzhong_yamen", cx, 1150.0),
            ("flag", cx - 220.0, 1250.0),
            ("flag", cx + 220.0, 1250.0),
            ("xuzhou_stall_blue", 1300.0, 2200.0),
            ("xuzhou_stall_brown", 1500.0, 2200.0),
            ("war_drum", 3500.0, 1650.0),
        ],
    );
    for g in gates {
        s.furniture.push(g);
    }
    done(s, Some(BD_CITY), &["gate", "gate_side"])
}

// ====================================================================== Giang Đông (S của Bến Sông Hoài)

fn giang_dong() -> MapDef {
    let mut s = Spec::new("giang_dong", "Giang Đông", 195_0902, (2, 2));
    s.region = 4;
    s.spawn = arrival(Edge::North);
    let fields = blob(1300.0, 1500.0, 900.0, 600.0, 911, 0.15);
    let camp = [3000.0, 900.0, 1200.0, 1000.0];
    s.safe = camp;
    s.zones = vec![
        zone_rect("Giang Đông", "huai_bank", [0.0, 0.0, W, H]),
        zone_blob("Ruộng lúa", "rice_field", fields.clone()),
        zone_rect("Doanh trại Ngô", "allied_camp", camp),
    ];
    let mut walls = fenced(camp);
    walls.extend([([600.0, 600.0, 120.0, 90.0], "rock")]);
    s.walls = walls;
    s.water = vec![road("river", 300.0, &[(0.0, 2900.0), (1200.0, 2800.0), (2400.0, 2950.0), (3600.0, 2850.0), (4800.0, 2950.0)])];
    s.bridges.push([2250.0, 2700.0, 300.0, 420.0]);
    s.roads = vec![
        main_road(&[(2400.0, 0.0), (2400.0, 1400.0), (3000.0, 1400.0), (4400.0, 1400.0)]),
        branch(&[(2400.0, 1400.0), (2400.0, 3400.0)]),
        trail(&[(2400.0, 1400.0), (1300.0, 1500.0), (600.0, 1900.0)]),
        trail(&[(2400.0, 3300.0), (1000.0, 3300.0)]),
        trail(&[(2400.0, 3300.0), (3900.0, 3300.0)]),
    ];
    s.roads.push(trail(&[(600.0, 1900.0), (0.0, 1800.0)]));
    s.roads.push(trail(&[(4400.0, 1400.0), (4800.0, 1800.0)]));
    s.roads.push(branch(&[(2400.0, 3400.0), (2400.0, 3600.0)]));
    s.portals = vec![
        portal(Edge::North, "ben_song_hoai", "Bến Sông Hoài"),
        sk_portal(Edge::West, "hop_phi", "Hợp Phì", 140),
        sk_portal(Edge::East, "kinh_khau", "Kinh Khẩu", 140),
        sk_portal(Edge::South, "nhu_tu", "Nhu Tu", 148),
    ];
    s.spawns = vec![
        sp("son_viet", 900.0, 3300.0, 260.0, 7),
        sp("son_viet", 3900.0, 3300.0, 260.0, 7),
        sp("ngo_thuy_quan", 1200.0, 2450.0, 240.0, 6),
        sp("ngo_thuy_quan", 3600.0, 2450.0, 240.0, 6),
        sp("ngo_dao_binh", 700.0, 600.0, 250.0, 6),
        sp("ngo_dao_binh", 4300.0, 2250.0, 240.0, 6),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 10, None), ("cay", [0.0, 3050.0, W, 550.0], 6, None)];
    s.scatter = vec![
        ("changban_willow", all, 18, 110.0, None),
        ("huai_reeds", [0.0, 2500.0, W, 800.0], 40, 30.0, None),
        ("rice_bund", bbox(&fields), 18, 60.0, Some(fields.clone())),
        ("scarecrow", bbox(&fields), 5, 80.0, Some(fields)),
        ("tree", [0.0, 3050.0, W, 550.0], 25, 100.0, None),
        ("bush", all, 20, 40.0, None),
    ];
    put(
        &mut s,
        &[
            ("allied_command_tent", 3700.0, 1150.0),
            ("allied_tent_red", 3300.0, 1750.0),
            ("allied_tent_red", 3950.0, 1750.0),
            ("banner_ton", 3450.0, 1000.0),
            ("banner_ton", 3950.0, 1000.0),
            ("huai_jetty", 1800.0, 2700.0),
            ("huai_boat", 1700.0, 2850.0),
            ("jiangling_boat", 3200.0, 2900.0),
            ("shouchun_censer", 1000.0, 900.0),
            ("stele", 1150.0, 880.0),
            ("huai_hut", 800.0, 2000.0),
            ("water_wheel", 2000.0, 2650.0),
        ],
    );
    done(s, None, &[])
}

// ====================================================================== Hứa Xương (W của Thọ Xuân)

const HX_CITY: Rect = [500.0, 500.0, 3300.0, 2600.0];

fn hua_xuong() -> MapDef {
    let mut s = Spec::new("hua_xuong", "Kinh đô Hứa Xương", 196_0903, (-1, 1));
    s.region = 4;
    s.wall_skin = "truong_an";
    s.spawn = arrival(Edge::East);
    let (cx, cy) = (HX_CITY[0] + HX_CITY[2] / 2.0, HX_CITY[1] + HX_CITY[3] / 2.0);
    let bottom = HX_CITY[1] + HX_CITY[3];
    s.zones = vec![zone_rect("Ngoại thành Hứa Xương", "grass", [0.0, 0.0, W, H]), zone_rect("Kinh đô Hứa Xương", "truong_an", HX_CITY)];
    let (mut walls, gates) = city(HX_CITY, false, true, false, true);
    walls.extend([([4400.0, 3100.0, 120.0, 80.0], "rock")]);
    s.walls = walls;
    s.roads = vec![
        main_road(&[(4800.0, 1800.0), (4300.0, 1800.0), (HX_CITY[0] + HX_CITY[2], cy)]),
        road("street", W_MAIN, &[(HX_CITY[0] + HX_CITY[2], cy), (HX_CITY[0] + 300.0, cy)]),
        road("street", W_MAIN, &[(cx, bottom), (cx, 1200.0)]),
        branch(&[(4300.0, 1800.0), (4300.0, 3200.0), (cx, 3250.0), (cx, bottom)]),
        trail(&[(4300.0, 1800.0), (4350.0, 700.0)]),
    ];
    s.portals = vec![portal(Edge::East, "tho_xuan", "Thọ Xuân")];
    s.spawns = vec![
        sp("dao_tac_mang_dang", 4350.0, 700.0, 260.0, 7),
        sp("lon_rung", 1300.0, 3250.0, 260.0, 6),
        sp("dao_tac_mang_dang", 3300.0, 3300.0, 240.0, 6),
    ];
    let all = [0.0, 0.0, W, H];
    let inside = [HX_CITY[0] + 120.0, HX_CITY[1] + 120.0, HX_CITY[2] - 240.0, HX_CITY[3] - 240.0];
    s.nodes = vec![("thao_duoc", [3850.0, 0.0, 950.0, H], 6, None), ("cay", [3850.0, 0.0, 950.0, H], 4, None)];
    s.scatter = vec![
        ("tree", [3850.0, 0.0, 950.0, H], 18, 100.0, None),
        ("tree", [0.0, bottom + 100.0, W, H - bottom - 100.0], 12, 100.0, None),
        ("truong_an_willow", inside, 12, 120.0, None),
        ("rock", all, 15, 40.0, None),
    ];
    let mut f: Vec<(&str, f32, f32)> = vec![
        ("truong_an_palace_hall", cx, 950.0),
        ("truong_an_stone_lions", cx - 170.0, 1150.0),
        ("truong_an_stone_lions", cx + 170.0, 1150.0),
        ("hanzhong_yamen", 1300.0, 1500.0),
        ("banner_tao", 1120.0, 1560.0),
        ("banner_tao", 1480.0, 1560.0),
        ("truong_an_market_stall", 2800.0, 2300.0),
        ("truong_an_market_stall", 3100.0, 2300.0),
        ("truong_an_market_stall", 3400.0, 2300.0),
        ("truong_an_lotus_pond", 1300.0, 2500.0),
        ("watchtower_truong_an", HX_CITY[0] + 250.0, 800.0),
        ("watchtower_truong_an", HX_CITY[0] + HX_CITY[2] - 250.0, 800.0),
    ];
    for x in [cx - 700.0, cx + 700.0] {
        f.push(("truong_an_palace_wall", x, 1180.0));
    }
    put(&mut s, &f);
    for g in gates {
        s.furniture.push(g);
    }
    done(s, Some(HX_CITY), &["gate", "gate_side", "watchtower_truong_an"])
}

// ====================================================================== Ngũ Quan (E của Ô Sào)

fn ngu_quan() -> MapDef {
    let mut s = Spec::new("ngu_quan", "Đường Năm Cửa Ải", 200_0904, (2, 0));
    s.region = 5;
    s.spawn = arrival(Edge::West);
    s.zones = vec![zone_rect("Đường Năm Cửa Ải", "hulao", [0.0, 0.0, W, H])];
    // đường dài uốn từ Tây sang Đông, 5 dải vách núi Bắc–Nam chỉ chừa khe ở cửa ải
    let road_pts = [(0.0, 1800.0), (700.0, 1800.0), (1400.0, 1500.0), (2200.0, 2000.0), (3000.0, 1600.0), (3800.0, 1900.0), (4300.0, 1700.0)];
    s.roads = vec![main_road(&road_pts), trail(&[(1400.0, 1500.0), (1500.0, 700.0)]), trail(&[(3000.0, 1600.0), (3100.0, 2900.0)])];
    let mut walls: Vec<(Rect, &'static str)> = vec![];
    let mut f: Vec<(String, f32, f32)> = vec![];
    for (i, gx) in [1000.0f32, 1800.0, 2600.0, 3400.0, 4000.0].iter().enumerate() {
        let gy = line_y_at(&road_pts, *gx);
        // vách (cliff) chạy dọc: các đoạn ngang ngắn xếp chồng — dùng khối đá
        // vách đá: khối đá xếp dọc, chừa khe 400 ở cửa ải
        let mut y = 0.0;
        while y < H {
            if (y + 45.0 - gy).abs() > 200.0 {
                walls.push(([*gx - 60.0, y, 120.0, 90.0], "rock"));
            }
            y += 90.0;
        }
        f.push((if i % 2 == 0 { "jiameng_gate" } else { "hulao_gate" }.into(), *gx, gy + 60.0));
        f.push(("guandu_banner".into(), *gx - 150.0, gy - 160.0));
    }
    s.walls = walls;
    s.portals = vec![portal(Edge::West, "o_sao", "Ô Sào")];
    s.spawns = vec![
        sp("nguy_thuong_binh", 1400.0, 900.0, 240.0, 6),
        sp("nguy_no_thu", 1400.0, 2700.0, 240.0, 6),
        sp("nguy_thuong_binh", 2200.0, 2800.0, 240.0, 6),
        sp("nguy_no_thu", 3000.0, 900.0, 240.0, 6),
        sp("nguy_thuong_binh", 3100.0, 2900.0, 240.0, 6),
        sp("nguy_no_thu", 3700.0, 2900.0, 220.0, 5),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("quang_sat", all, 10, None), ("huyen_thiet", all, 2, None)];
    s.scatter = vec![("dingjun_pine", all, 30, 100.0, None), ("dingjun_rock", all, 40, 50.0, None), ("boulders", all, 12, 120.0, None)];
    s.furniture = f;
    done(s, None, &[])
}

fn line_y_at(pts: &[(f32, f32)], x: f32) -> f32 {
    for w in pts.windows(2) {
        let ((x0, y0), (x1, y1)) = (w[0], w[1]);
        if x >= x0 && x <= x1 {
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0).max(1.0);
        }
    }
    pts.last().map(|p| p.1).unwrap_or(H / 2.0)
}

// ====================================================================== Bạch Lang Sơn (W của Thành Nghiệp)

fn bach_lang_son() -> MapDef {
    let mut s = Spec::new("bach_lang_son", "Bạch Lang Sơn", 207_0905, (-1, 1));
    s.region = 5;
    s.spawn = arrival(Edge::East);
    let peak = blob(1500.0, 800.0, 900.0, 500.0, 951, 0.2);
    s.zones = vec![zone_rect("Thảo nguyên tuyết", "ye_snow", [0.0, 0.0, W, H]), zone_blob("Bạch Lang Sơn", "hill", peak.clone())];
    s.walls = vec![([3600.0, 700.0, 120.0, 90.0], "rock"), ([800.0, 2900.0, 120.0, 80.0], "rock")];
    s.roads = vec![
        main_road(&[(4800.0, 1800.0), (3500.0, 1850.0), (2400.0, 1700.0), (1500.0, 1400.0)]),
        trail(&[(2400.0, 1700.0), (2200.0, 2900.0), (3600.0, 3000.0)]),
        trail(&[(3500.0, 1850.0), (3800.0, 800.0)]),
    ];
    s.portals = vec![portal(Edge::East, "thanh_nghiep", "Thành Nghiệp")];
    s.spawns = vec![
        sp("o_hoan_ky", 3800.0, 800.0, 280.0, 7),
        sp("o_hoan_thiet_ky", 2200.0, 2900.0, 280.0, 7),
        sp("soi_tuyet", 3600.0, 3000.0, 260.0, 7),
        sp("soi_tuyet", 800.0, 2300.0, 260.0, 6),
        sp("gau_tuyet", 700.0, 700.0, 240.0, 5),
        sp("o_hoan_thiet_ky", 1500.0, 1400.0, 240.0, 6),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 6, None), ("huyen_thiet", bbox(&peak), 3, Some(peak.clone()))];
    s.scatter = vec![
        ("ye_pine", all, 30, 110.0, None),
        ("ye_snow_rock", all, 40, 50.0, None),
        ("baima_dry_grass", all, 30, 30.0, None),
        ("dingjun_boulders", bbox(&peak), 8, 120.0, Some(peak)),
    ];
    put(
        &mut s,
        &[
            ("dingjun_peak", 1500.0, 700.0),
            ("luong_chau_yurt", 2700.0, 2550.0),
            ("luong_chau_yurt", 2000.0, 2500.0),
            ("luong_chau_saddles", 2400.0, 2560.0),
            ("ye_firewood", 3300.0, 2700.0),
            ("ye_banner_vien_frozen", 3000.0, 1600.0),
        ],
    );
    done(s, None, &[])
}

// ====================================================================== Long Trung (W của Giang Lăng)

fn long_trung() -> MapDef {
    let mut s = Spec::new("long_trung", "Long Trung", 207_0906, (0, -1));
    s.region = 6;
    s.spawn = arrival(Edge::East);
    let bamboo = blob(1700.0, 1500.0, 1200.0, 900.0, 961, 0.2);
    s.zones = vec![zone_rect("Núi Long Trung", "bashu", [0.0, 0.0, W, H]), zone_rect("Đồi tuyết", "ye_snow", [3300.0, 0.0, 1500.0, 1100.0])];
    s.walls = vec![([700.0, 3000.0, 120.0, 90.0], "rock")];
    s.water = vec![road("river", 140.0, &[(0.0, 2600.0), (1200.0, 2700.0), (2500.0, 2550.0), (3600.0, 2750.0), (4800.0, 2650.0)])];
    s.bridges.push([1920.0, 2480.0, 200.0, 260.0]);
    s.roads = vec![
        main_road(&[(4800.0, 1800.0), (3600.0, 1800.0), (2600.0, 1650.0), (1700.0, 1500.0)]),
        trail(&[(3600.0, 1800.0), (3900.0, 800.0)]),
        trail(&[(2600.0, 1650.0), (2000.0, 2600.0), (1500.0, 3200.0)]),
    ];
    s.portals = vec![portal(Edge::East, "giang_lang", "Giang Lăng")];
    // Long Trung yên tĩnh: bãi quái dồn về các góc xa thảo lư (đủ số Farm nên không bị thêm bãi giữa map)
    s.spawns = vec![
        sp("thanh_chau_binh", 3900.0, 3100.0, 300.0, 13),
        sp("thanh_chau_binh", 700.0, 3200.0, 280.0, 12),
        sp("soi_tuyet", 4100.0, 600.0, 280.0, 12),
        sp("thanh_chau_binh", 600.0, 500.0, 260.0, 13),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("cay", all, 10, None), ("thao_duoc", all, 10, None), ("linh_chi", bbox(&bamboo), 2, Some(bamboo.clone()))];
    s.scatter = vec![
        ("bashu_bamboo", bbox(&bamboo), 40, 70.0, Some(bamboo.clone())),
        ("bashu_fern", all, 40, 30.0, None),
        ("bashu_ancient_tree", all, 12, 120.0, None),
        ("ye_pine", [3300.0, 0.0, 1500.0, 1100.0], 10, 100.0, None),
    ];
    // thảo lư Gia Cát: nhà tranh giữa rừng trúc, giếng, ruộng nhỏ
    put(&mut s, &[("yanjin_hut", 1700.0, 1380.0), ("well", 1950.0, 1480.0), ("rice_bund", 1400.0, 1650.0), ("log", 1500.0, 1450.0)]);
    done(s, None, &[])
}

// ====================================================================== Tương Dương – Phàn Thành (E của Dốc Trường Bản)

const TD_CITY: Rect = [1300.0, 2250.0, 2500.0, 1100.0];
const PT_CITY: Rect = [1500.0, 300.0, 2100.0, 950.0];

fn tuong_phan() -> MapDef {
    let mut s = Spec::new("tuong_phan", "Tương Dương – Phàn Thành", 208_0907, (2, 2));
    s.region = 6;
    s.wall_skin = "truong_sa"; // cổng không có chữ (xinye có "新野")
    s.spawn = arrival(Edge::West);
    s.zones = vec![
        zone_rect("Hán Thủy", "jiangling", [0.0, 0.0, W, H]),
        zone_rect("Tương Dương", "xinye", TD_CITY),
        zone_rect("Phàn Thành", "xinye", PT_CITY),
    ];
    let (mut walls, g1) = city(TD_CITY, true, false, false, false);
    let (w2, g2) = city(PT_CITY, false, true, false, false);
    walls.extend(w2);
    s.walls = walls;
    // Hán Thủy chảy giữa hai thành, một cầu phao
    s.water = vec![road("river", 260.0, &[(0.0, 1450.0), (1600.0, 1400.0), (3200.0, 1500.0), (4800.0, 1420.0)])];
    s.bridges.push([2380.0, 1220.0, 340.0, 440.0]);
    let (tx, px) = (TD_CITY[0] + TD_CITY[2] / 2.0, PT_CITY[0] + PT_CITY[2] / 2.0);
    s.roads = vec![
        main_road(&[(0.0, 1800.0), (300.0, 2050.0), (tx, 2050.0), (tx, TD_CITY[1])]),
        road("street", W_BRANCH, &[(tx, TD_CITY[1]), (tx, 2900.0)]),
        branch(&[(tx, 2050.0), (2550.0, 2050.0), (2550.0, 1150.0), (px, 1150.0), (px, PT_CITY[1] + PT_CITY[3])]),
        road("street", W_BRANCH, &[(px, PT_CITY[1] + PT_CITY[3]), (px, 700.0)]),
        trail(&[(2550.0, 1150.0), (4200.0, 1050.0)]),
        trail(&[(tx, 2050.0), (4300.0, 2100.0)]),
    ];
    s.portals = vec![portal(Edge::West, "doc_truong_ban", "Dốc Trường Bản")];
    s.spawns = vec![
        sp("thanh_chau_binh", 4300.0, 2500.0, 300.0, 13),
        sp("ho_bao_ky", 4200.0, 800.0, 300.0, 12),
        sp("thanh_chau_binh", 600.0, 800.0, 260.0, 12),
        sp("ho_bao_ky", 700.0, 3000.0, 280.0, 13),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 8, None), ("cay", all, 6, None), ("quang_sat", all, 4, None)];
    let in1 = [TD_CITY[0] + 120.0, TD_CITY[1] + 120.0, TD_CITY[2] - 240.0, TD_CITY[3] - 240.0];
    let in2 = [PT_CITY[0] + 120.0, PT_CITY[1] + 120.0, PT_CITY[2] - 240.0, PT_CITY[3] - 240.0];
    s.scatter = vec![
        ("changban_willow", all, 16, 110.0, None),
        ("jiangling_stakes", [0.0, 1150.0, W, 650.0], 10, 60.0, None),
        ("xinye_house", in1, 6, 180.0, None),
        ("xinye_house", in2, 4, 180.0, None),
        ("rock", all, 15, 40.0, None),
    ];
    put(
        &mut s,
        &[
            ("hanzhong_yamen", tx, 2620.0),
            ("hanzhong_granary", px, 700.0),
            ("jiangling_tower", 3500.0, 1950.0),
            ("jiangling_boat", 3900.0, 1480.0),
        ],
    );
    for g in g1.into_iter().chain(g2) {
        s.furniture.push(g);
    }
    let mut m = s.finish();
    clear_wall_band(&mut m, &TD_CITY, &["gate"]);
    clear_wall_band(&mut m, &PT_CITY, &["gate"]);
    m.build_nav(&[]);
    fix_reach(&mut m, &[]);
    m
}

// ====================================================================== Thủy trại Sài Tang (N của Xích Bích)

fn sai_tang() -> MapDef {
    let mut s = Spec::new("sai_tang", "Thủy trại Sài Tang", 208_0908, (0, 0));
    s.region = 6;
    s.spawn = arrival(Edge::South);
    let camp = [1300.0, 1500.0, 2200.0, 1100.0];
    s.safe = camp;
    s.zones = vec![zone_rect("Bờ Sài Tang", "jiangling", [0.0, 0.0, W, H]), zone_rect("Thủy trại", "allied_camp", camp)];
    s.walls = fenced(camp);
    s.water = vec![road("river", 600.0, &[(0.0, 650.0), (1600.0, 700.0), (3200.0, 620.0), (4800.0, 700.0)])];
    s.roads = vec![
        main_road(&[(2400.0, 3600.0), (2400.0, 2600.0), (2400.0, 1500.0), (2400.0, 1150.0)]),
        branch(&[(2400.0, 2900.0), (800.0, 2900.0)]),
        branch(&[(2400.0, 2900.0), (4000.0, 2900.0)]),
    ];
    s.portals = vec![portal(Edge::South, "xich_bich", "Xích Bích")];
    s.spawns = vec![
        sp("cung_thu_chien_thuyen", 800.0, 2900.0, 250.0, 6),
        sp("thuy_quan_kinh_chau", 4000.0, 2900.0, 250.0, 6),
        sp("cung_thu_chien_thuyen", 700.0, 1400.0, 240.0, 5),
        sp("thuy_quan_kinh_chau", 4100.0, 1400.0, 240.0, 5),
    ];
    s.nodes = vec![("cay", [0.0, 1100.0, W, 2500.0], 8, None), ("thao_duoc", [0.0, 1100.0, W, 2500.0], 6, None)];
    s.scatter = vec![("huai_reeds", [0.0, 950.0, W, 400.0], 40, 30.0, None), ("changban_willow", [0.0, 1200.0, W, 2400.0], 14, 110.0, None), ("bush", [0.0, 1100.0, W, 2500.0], 20, 40.0, None)];
    put(
        &mut s,
        &[
            ("jiangling_watergate", 2400.0, 1080.0),
            ("jiangling_warship", 1300.0, 750.0),
            ("jiangling_warship", 3500.0, 700.0),
            ("jiangling_boat", 2000.0, 800.0),
            ("jiangling_boat", 2900.0, 760.0),
            ("jiangling_tower", 1500.0, 1300.0),
            ("jiangling_tower", 3300.0, 1300.0),
            ("allied_command_tent", 2400.0, 1900.0),
            ("allied_tent_red", 1700.0, 2400.0),
            ("allied_tent_red", 3100.0, 2400.0),
            ("banner_ton", 2150.0, 1750.0),
            ("banner_ton", 2650.0, 1750.0),
            ("jiangling_store", 1700.0, 1900.0),
        ],
    );
    done(s, None, &[])
}

pub fn maps() -> Vec<MapDef> {
    vec![boc_duong(), giang_dong(), hua_xuong(), ngu_quan(), bach_lang_son(), long_trung(), tuong_phan(), sai_tang()]
}
