//! Vùng 3 — Lạc Dương, Hổ Lao (190), cấp 30–60 (docs/KICH_BAN_NHIEM_VU.md).
//!
//! ```text
//!                     [hoang_cung]            46–54
//!                          │ (N)
//!  [ho_lao_quan] ─(W)─ [doanh_trai_toan_tao] ─(E)─ [duong_ti_thuy]   30–38
//!   54–60, Lữ Bố           │ (S)   hub
//!                     [lac_duong_chay]        38–46
//! ```

use super::v2::NpcSpot;
use super::*;

pub const HUB_ID: &str = "doanh_trai_toan_tao";
const CAMP: Rect = super::v2::CAMP;
const HUB_SPAWN: (f32, f32) = (2400.0, 1880.0);

pub const NPCS: &[NpcSpot] = &[
    NpcSpot { id: "tao_thao", name: "Tào Tháo", title: "Phát hịch", map: HUB_ID, x: 2200.0, y: 1560.0, sprite: "", services: &["quest"], color: "#2B2A30",
        line: "Đổng Trác chuyên quyền, ta phát hịch gọi chư hầu. Kẻ có chí thì theo ta." },
    NpcSpot { id: "luu_bi_tt", name: "Lưu Bị", title: "Nhiệm vụ", map: HUB_ID, x: 2600.0, y: 1560.0, sprite: "luu_bi", services: &["quest"], color: "#2E8B57",
        line: "Liên quân mười tám lộ, mỗi người một bụng. Ta chỉ mong cứu được dân." },
    NpcSpot { id: "quan_vu_tt", name: "Quan Vũ", title: "Nhiệm vụ", map: HUB_ID, x: 2060.0, y: 1650.0, sprite: "quan_vu", services: &["quest"], color: "#2E8B57",
        line: "Hoa Hùng ở Tị Thủy chém liền mấy tướng. Để ta ra." },
    NpcSpot { id: "truong_phi_tt", name: "Trương Phi", title: "Nhiệm vụ", map: HUB_ID, x: 2740.0, y: 1650.0, sprite: "truong_phi", services: &["quest"], color: "#1F4E5F",
        line: "Ngồi trong trại mãi chán quá! Đi đánh thôi!" },
    NpcSpot { id: "vien_thieu", name: "Viên Thiệu", title: "Minh chủ", map: HUB_ID, x: 1820.0, y: 1460.0, sprite: "", services: &[], color: "#C9873A",
        line: "Nhà ta bốn đời làm tam công. Liên quân này, ta làm minh chủ." },
    NpcSpot { id: "cong_ton_toan", name: "Công Tôn Toản", title: "Bạch Mã tướng quân", map: HUB_ID, x: 2050.0, y: 2160.0, sprite: "", services: &["quest"], color: "#E8E4D8",
        line: "Huyền Đức là bạn đồng môn của ta. Người của hắn cũng là người của ta." },
    NpcSpot { id: "tho_ren_tt", name: "Thợ rèn liên quân", title: "Đúc đồ", map: HUB_ID, x: 1750.0, y: 2160.0, sprite: "tho_ren", services: &["forge", "shop"], color: "#1F4E5F",
        line: "Binh khí của mười tám lộ chư hầu đều qua tay ta." },
    NpcSpot { id: "quan_nhu_tt", name: "Quân nhu", title: "Thuốc men", map: HUB_ID, x: 2750.0, y: 2160.0, sprite: "quan_y", services: &["shop"], color: "#2E8B57",
        line: "Thuốc thang, lương khô — có đủ cả." },
    NpcSpot { id: "thu_kho_tt", name: "Thủ kho liên quân", title: "Kho đồ", map: HUB_ID, x: 3050.0, y: 2160.0, sprite: "thu_kho", services: &["storage"], color: "#1F4E5F",
        line: "Đồ gửi ở trại nào cũng lấy được ở đây." },
    NpcSpot { id: "tram_dich_tt", name: "Dịch thừa", title: "Trạm dịch", map: HUB_ID, x: 3050.0, y: 1450.0, sprite: "tram_dich", services: &["travel"], color: "#D4A537",
        line: "Ngựa trạm sẵn sàng. Khách quan muốn đi đâu?" },
    // trên map dã ngoại
    NpcSpot { id: "ton_kien", name: "Tôn Kiên", title: "Trường Sa thái thú", map: "hoang_cung", x: 3480.0, y: 830.0, sprite: "", services: &[], color: "#B8322A",
        line: "Ngươi đứng đây làm gì? Đi chỗ khác." },
];

fn camp_walls() -> Vec<(Rect, &'static str)> {
    let (x, y, w, h) = (CAMP[0], CAMP[1], CAMP[2], CAMP[3]);
    let t = 30.0;
    let gap = 150.0;
    let (cx, cy) = (x + w / 2.0, y + h / 2.0);
    vec![
        ([x, y, cx - gap - x, t], "fence"),
        ([cx + gap, y, x + w - cx - gap, t], "fence"),
        ([x, y + h - t, cx - gap - x, t], "fence"),
        ([cx + gap, y + h - t, x + w - cx - gap, t], "fence"),
        ([x, y, t, cy - gap - y], "fence"),
        ([x, cy + gap, t, y + h - cy - gap], "fence"),
        ([x + w - t, y, t, cy - gap - y], "fence"),
        ([x + w - t, cy + gap, t, y + h - cy - gap], "fence"),
    ]
}

// ====================================================================== Doanh trại Liên quân Toan Táo (hub)

fn doanh_trai_toan_tao() -> MapDef {
    let mut s = Spec::new(HUB_ID, "Doanh trại Liên quân Toan Táo", 190_0301, (1, 1));
    s.region = 3;
    s.spawn = HUB_SPAWN;
    s.safe = CAMP;
    let nw = blob(650.0, 550.0, 600.0, 400.0, 301, 0.22);
    let se = blob(4100.0, 3000.0, 650.0, 450.0, 302, 0.22);
    s.zones = vec![
        zone_rect("Đồng Toan Táo", "sishui_road", [0.0, 0.0, W, H]),
        zone_blob("Rừng Thưa", "forest", nw.clone()),
        zone_blob("Rừng Thưa", "forest", se.clone()),
        zone_rect("Doanh trại Liên quân", "allied_camp", CAMP),
    ];
    let mut walls = camp_walls();
    walls.extend([([800.0, 1500.0, 110.0, 90.0], "rock"), ([4000.0, 1900.0, 120.0, 80.0], "rock")]);
    s.walls = walls;
    s.roads = vec![
        main_road(&[(2400.0, 0.0), (2420.0, 600.0), (2400.0, 1100.0), (2400.0, 2500.0), (2380.0, 3000.0), (2400.0, 3600.0)]),
        main_road(&[(0.0, 1800.0), (700.0, 1830.0), (1500.0, 1800.0), (3300.0, 1800.0), (4100.0, 1770.0), (4800.0, 1800.0)]),
    ];
    s.portals = vec![
        portal(Edge::North, "hoang_cung", "Hoàng Cung Đổ Nát"),
        portal(Edge::South, "lac_duong_chay", "Lạc Dương Cháy"),
        portal(Edge::East, "duong_ti_thuy", "Đường Tị Thủy"),
        portal(Edge::West, "ho_lao_quan", "Hổ Lao Quan"),
    ];
    s.spawns = vec![
        sp("cho_san", 4100.0, 650.0, 250.0, 5),
        sp("cho_san", 700.0, 3000.0, 250.0, 5),
        sp("cho_san", 4100.0, 3000.0, 250.0, 5),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 8, None), ("cay", bbox(&nw), 3, Some(nw.clone())), ("quang_sat", all, 4, None)];
    s.scatter = vec![
        ("tree", bbox(&nw), 10, 100.0, Some(nw.clone())),
        ("pine", bbox(&nw), 12, 100.0, Some(nw)),
        ("tree", bbox(&se), 10, 100.0, Some(se.clone())),
        ("pine", bbox(&se), 12, 100.0, Some(se)),
        ("boulders", all, 10, 120.0, None),
        ("sishui_reeds", all, 20, 40.0, None),
        ("pine", all, 15, 100.0, None),
        ("rock", all, 20, 40.0, None),
        ("bush", all, 40, 40.0, None),
    ];
    for (k, x, y) in [
        ("allied_command_tent", 1820.0, 1380.0),
        ("allied_tent_red", 2700.0, 1380.0),
        ("tram_dich", 3050.0, 1370.0),
        ("allied_tent_blue", 1750.0, 2080.0),
        ("allied_tent_white", 2060.0, 2080.0),
        ("allied_weapon_rack", 2750.0, 2090.0),
        ("supply_stack", 3050.0, 2090.0),
        ("war_drum", 2200.0, 2330.0),
        ("war_drum", 2600.0, 2330.0),
        ("banner_vien", 2220.0, 1150.0),
        ("banner_tao", 2580.0, 1150.0),
        ("banner_ton", 2220.0, 2500.0),
        ("banner_cong_ton", 2580.0, 2500.0),
        ("banner_luu", 3200.0, 1650.0),
        ("fire", 2100.0, 2000.0),
        ("fire", 2700.0, 2000.0),
    ] {
        s.furniture.push((k.into(), x, y));
    }
    s.finish()
}

// ====================================================================== Đường Tị Thủy (E, cổng W → hub)

fn duong_ti_thuy() -> MapDef {
    let mut s = Spec::new("duong_ti_thuy", "Đường Tị Thủy", 190_0302, (2, 1));
    s.region = 3;
    s.spawn = arrival(Edge::West);
    let bank = blob(500.0, 1800.0, 650.0, 1300.0, 311, 0.18);
    s.zones = vec![zone_rect("Đường Tị Thủy", "sishui_road", [0.0, 0.0, W, H]), zone_blob("Bãi Cỏ", "grass", bank.clone())];
    s.water = vec![road("river", 190.0, &[(2700.0, 0.0), (2650.0, 700.0), (2750.0, 1300.0), (2680.0, 1800.0), (2750.0, 2500.0), (2660.0, 3100.0), (2720.0, 3600.0)])];
    s.bridge(0, 700.0, 200.0);
    s.bridge(0, 1800.0, 290.0);
    s.bridge(0, 2900.0, 200.0);
    let main = [(0.0, 1800.0), (700.0, 1770.0), (1500.0, 1830.0), (2680.0, 1800.0), (3400.0, 1780.0), (4200.0, 1800.0)];
    s.roads = vec![
        main_road(&main),
        trail(&[(1500.0, 1830.0), (1450.0, 1100.0), (1800.0, 760.0), (2655.0, 700.0), (3300.0, 760.0), (3800.0, 900.0)]),
        trail(&[(1500.0, 1830.0), (1450.0, 2500.0), (1800.0, 2850.0), (2690.0, 2900.0), (3300.0, 2850.0), (3800.0, 2700.0)]),
    ];
    // đèo: hai dải vách đá ở mép Bắc / Nam phía bờ Đông
    let mut walls = cliff_band("cliff", 3000.0, 4650.0, 450.0, 25.0, 0.5, &[]);
    walls.extend(cliff_band("cliff", 3000.0, 4650.0, 3150.0, 25.0, 1.9, &[]));
    walls.extend([([1200.0, 600.0, 120.0, 80.0], "rock"), ([1100.0, 3000.0, 110.0, 90.0], "rock")]);
    s.walls = walls;
    s.portals = vec![portal(Edge::West, HUB_ID, "Doanh trại Liên quân")];
    s.spawns = vec![
        sp("cho_san", 1150.0, 950.0, 300.0, 8),
        sp("cho_san", 1150.0, 2650.0, 300.0, 8),
        sp("cho_san", 2000.0, 1300.0, 260.0, 6),
        sp("tay_luong_binh", 2000.0, 2350.0, 260.0, 7),
        sp("tay_luong_binh", 3300.0, 1150.0, 300.0, 8),
        sp("tay_luong_binh", 3300.0, 2450.0, 300.0, 8),
        sp("tay_luong_binh", 3950.0, 700.0, 260.0, 7),
        sp("tay_luong_binh", 3950.0, 2900.0, 260.0, 7),
        sp("hoa_hung", 4250.0, 1800.0, 0.0, 1),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 12, None), ("quang_sat", [3000.0, 600.0, 1650.0, 2400.0], 8, None), ("cay", bbox(&bank), 4, Some(bank.clone()))];
    s.scatter = vec![
        ("boulders", all, 25, 120.0, None),
        ("cart_wreck", all, 8, 120.0, None),
        ("sishui_reeds", [2300.0, 0.0, 800.0, H], 60, 30.0, None),
        ("rock", all, 40, 40.0, None),
        ("pine", all, 25, 100.0, None),
        ("tree", bbox(&bank), 10, 100.0, Some(bank)),
        ("bush", all, 40, 40.0, None),
    ];
    s.furniture = vec![("stele".into(), 3300.0, 1600.0)];
    s.finish()
}

// ====================================================================== Lạc Dương Cháy (S, cổng N → hub)

fn lac_duong_chay() -> MapDef {
    let mut s = Spec::new("lac_duong_chay", "Lạc Dương Cháy", 190_0303, (1, 2));
    s.region = 3;
    s.spawn = arrival(Edge::North);
    let outskirts = blob(2400.0, 300.0, 1400.0, 450.0, 321, 0.18);
    s.zones = vec![zone_rect("Lạc Dương Cháy", "luoyang_burning", [0.0, 0.0, W, H]), zone_blob("Ngoại Ô", "sishui_road", outskirts.clone())];
    let main = [(2400.0, 0.0), (2380.0, 600.0), (2450.0, 1300.0), (2400.0, 2050.0), (2350.0, 2700.0), (2400.0, 3300.0), (2400.0, 3600.0)];
    s.roads = vec![
        main_road(&main),
        road("street", W_BRANCH, &[(600.0, 1300.0), (2450.0, 1300.0), (4200.0, 1300.0)]),
        road("street", W_BRANCH, &[(600.0, 2400.0), (2380.0, 2400.0), (4200.0, 2400.0)]),
        trail(&[(2350.0, 2700.0), (2000.0, 3250.0), (1300.0, 3350.0)]),
        trail(&[(2350.0, 2700.0), (2800.0, 3250.0), (3500.0, 3350.0)]),
    ];
    s.walls = vec![([1000.0, 500.0, 110.0, 90.0], "rock"), ([3800.0, 450.0, 120.0, 80.0], "rock")];
    s.roads.push(trail(&[(4200.0, 1300.0), (4800.0, 1800.0)]));
    s.portals = vec![
        portal(Edge::North, HUB_ID, "Doanh trại Liên quân"),
        sk_portal(Edge::South, "truong_sa", "Trường Sa", 28),
        sk_portal(Edge::East, "lac_duong_nguy", "Lạc Dương (Ngụy)", 175),
    ];
    s.spawns = vec![
        sp("no_thu_ho_lao", 900.0, 900.0, 280.0, 8),
        sp("no_thu_ho_lao", 3900.0, 900.0, 280.0, 8),
        sp("no_thu_ho_lao", 1500.0, 1800.0, 260.0, 7),
        sp("tay_luong_ky", 3300.0, 1800.0, 300.0, 7),
        sp("tay_luong_ky", 900.0, 2800.0, 300.0, 7),
        sp("thich_khach", 3900.0, 2800.0, 280.0, 7),
        sp("thich_khach", 1300.0, 3300.0, 260.0, 6),
        sp("thich_khach", 3500.0, 3300.0, 260.0, 6),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("quang_dong", all, 10, None), ("quang_sat", all, 6, None), ("thao_duoc", bbox(&outskirts), 6, Some(outskirts.clone()))];
    s.scatter = vec![
        ("burnt_house_1", [300.0, 700.0, 4200.0, 2600.0], 14, 160.0, None),
        ("burnt_house_2", [300.0, 700.0, 4200.0, 2600.0], 14, 160.0, None),
        ("rubble", all, 30, 90.0, None),
        ("burnt_cart", all, 10, 110.0, None),
        ("blaze", all, 40, 50.0, None),
        ("smoke", all, 14, 60.0, None),
        ("tree_burnt", all, 30, 100.0, None),
        ("pine", bbox(&outskirts), 10, 100.0, Some(outskirts)),
    ];
    let mut m = s.finish();
    // lửa lớn trước mặt mỗi nhà cháy thứ hai, khói sau mái
    let houses: Vec<(f32, f32)> = m.deco.iter().filter(|d| d.0.starts_with("burnt_house")).map(|d| (d.1, d.2)).collect();
    for (i, (x, y)) in houses.iter().enumerate() {
        if i % 2 == 0 {
            m.deco.push(("blaze_big".into(), x + 40.0, y + 6.0));
            m.deco.push(("smoke".into(), x - 30.0, y - 60.0));
        }
    }
    m
}

// ====================================================================== Hoàng Cung Đổ Nát (N, cổng S → hub)

fn hoang_cung() -> MapDef {
    let mut s = Spec::new("hoang_cung", "Hoàng Cung Đổ Nát", 190_0304, (1, 0));
    s.region = 3;
    s.spawn = arrival(Edge::South);
    let garden = blob(2400.0, 3330.0, 1400.0, 480.0, 331, 0.18);
    s.zones = vec![zone_rect("Hoàng Cung Đổ Nát", "ruined_palace", [0.0, 0.0, W, H]), zone_blob("Ngự Uyển", "grass", garden.clone())];
    let main = [(2400.0, 3600.0), (2400.0, 3000.0), (2400.0, 2350.0), (2400.0, 1700.0), (2400.0, 1150.0), (2400.0, 800.0)];
    s.roads = vec![
        road("street", W_MAIN, &main),
        road("street", W_BRANCH, &[(700.0, 2350.0), (4100.0, 2350.0)]),
        road("street", W_BRANCH, &[(700.0, 1150.0), (4100.0, 1150.0)]),
        trail(&[(2400.0, 1150.0), (3000.0, 900.0), (3480.0, 900.0)]),
    ];
    s.walls = vec![([700.0, 600.0, 120.0, 90.0], "rock"), ([4000.0, 3000.0, 120.0, 90.0], "rock")];
    s.portals = vec![portal(Edge::South, HUB_ID, "Doanh trại Liên quân")];
    s.spawns = vec![
        sp("hoan_quan", 1100.0, 2900.0, 280.0, 7),
        sp("hoan_quan", 3700.0, 2900.0, 280.0, 7),
        sp("hoan_quan", 1100.0, 2000.0, 280.0, 7),
        sp("hoan_quan", 3700.0, 2000.0, 280.0, 7),
        sp("thiet_ve_dong_gia", 1200.0, 1400.0, 280.0, 7),
        sp("thiet_ve_dong_gia", 3600.0, 1400.0, 280.0, 7),
        sp("thiet_ve_dong_gia", 1300.0, 650.0, 260.0, 6),
        sp("ly_giac", 2400.0, 560.0, 0.0, 1),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![
        ("quang_dong", all, 8, None),
        ("mach_ngoc", [300.0, 300.0, 4200.0, 1200.0], 3, None),
        ("thao_duoc", bbox(&garden), 8, Some(garden.clone())),
    ];
    s.scatter = vec![
        ("pillar_broken", all, 40, 120.0, None),
        ("pillar_fallen", all, 20, 140.0, None),
        ("bronze_ding", all, 12, 100.0, None),
        ("rubble", all, 15, 90.0, None),
        ("tree", bbox(&garden), 14, 100.0, Some(garden.clone())),
        ("bush", bbox(&garden), 25, 40.0, Some(garden)),
    ];
    s.furniture = vec![("palace_well".into(), 3600.0, 760.0)];
    s.finish()
}

// ====================================================================== Hổ Lao Quan (W, cổng E → hub)

/// Tường ải chạy ngang hết map ở y = PASS_Y (chân tường), cổng ở giữa; Lữ Bố giữ sân ải phía Bắc.
const PASS_Y: f32 = 1300.0;
const GATE_X: f32 = 2400.0;
/// Nửa bề rộng lối qua cổng (cửa ~120 px trong ảnh prop_hulao_gate, vẽ 1:1).
const GATE_HALF: f32 = 60.0;

fn ho_lao_quan() -> MapDef {
    let mut s = Spec::new("ho_lao_quan", "Hổ Lao Quan", 190_0305, (0, 1));
    s.region = 3;
    s.spawn = arrival(Edge::East);
    let yard = blob(2400.0, 650.0, 1500.0, 450.0, 341, 0.12);
    s.zones = vec![zone_rect("Hổ Lao Quan", "hulao", [0.0, 0.0, W, H]), zone_blob("Sân Ải", "hulao", yard.clone())];
    s.roads = vec![
        main_road(&[(4800.0, 1800.0), (4100.0, 1830.0), (3300.0, 1800.0), (2700.0, 1900.0), (GATE_X, 1700.0), (GATE_X, PASS_Y)]),
        road("street", W_BRANCH, &[(GATE_X, PASS_Y), (GATE_X, 700.0)]),
        branch(&[(3300.0, 1800.0), (3300.0, 2600.0), (2400.0, 3000.0), (1300.0, 2700.0)]),
        trail(&[(2700.0, 1900.0), (1500.0, 2000.0), (800.0, 1800.0), (0.0, 1800.0)]),
    ];
    // va chạm của tường ải (hình là prop hulao_wall / hulao_gate đặt sau finish)
    let mut walls: Vec<(Rect, &'static str)> = vec![
        ([0.0, PASS_Y - 40.0, GATE_X - GATE_HALF, 40.0], "hidden"),
        ([GATE_X + GATE_HALF, PASS_Y - 40.0, W - GATE_X - GATE_HALF, 40.0], "hidden"),
    ];
    walls.extend([([1000.0, 2600.0, 120.0, 90.0], "rock"), ([3900.0, 2900.0, 120.0, 80.0], "rock"), ([600.0, 3200.0, 110.0, 90.0], "rock")]);
    s.walls = walls;
    s.portals = vec![portal(Edge::East, HUB_ID, "Doanh trại Liên quân"), sk_portal(Edge::West, "truong_an", "Trường An", 50)];
    s.spawns = vec![
        sp("thiet_ve_dong_gia", 1300.0, 2700.0, 300.0, 8),
        sp("thiet_ve_dong_gia", 3300.0, 2600.0, 280.0, 7),
        sp("tay_luong_ky", 900.0, 2250.0, 280.0, 7),
        sp("tay_luong_ky", 2400.0, 3000.0, 300.0, 7),
        sp("thiet_ve_dong_gia", 1200.0, 650.0, 280.0, 6),
        sp("thiet_ve_dong_gia", 3600.0, 650.0, 280.0, 6),
        sp("lu_bo", GATE_X, 650.0, 0.0, 1),
    ];
    let south = [150.0, PASS_Y + 200.0, 4500.0, H - PASS_Y - 350.0];
    s.nodes = vec![("quang_sat", south, 10, None), ("huyen_thiet", [300.0, 200.0, 4200.0, 800.0], 3, None)];
    s.scatter = vec![
        ("hulao_cliff", [100.0, PASS_Y + 500.0, 4600.0, 1800.0], 8, 200.0, None),
        ("boulders", south, 18, 120.0, None),
        ("rock", [0.0, 0.0, W, H], 50, 40.0, None),
        ("pine", south, 30, 100.0, None),
        ("tree_burnt", south, 10, 100.0, None),
        ("bush", south, 30, 40.0, None),
    ];
    let mut m = s.finish();
    // hình tường ải: cổng giữa, đoạn tường 384 nối hai bên (pivot cổng.x ± (250 + 192), bước 384), pháo đài ở hai đầu
    m.deco.retain(|d| (d.2 - PASS_Y).abs() > 120.0 || d.2 > PASS_Y + 120.0);
    m.deco.push(("hulao_gate".into(), GATE_X, PASS_Y));
    let mut x = GATE_X - 442.0;
    while x > 100.0 {
        m.deco.push(("hulao_wall".into(), x, PASS_Y));
        x -= 384.0;
    }
    m.deco.push(("hulao_wall_corner".into(), (x + 384.0 - 280.0).max(100.0), PASS_Y + 2.0));
    let mut x = GATE_X + 442.0;
    while x < W - 100.0 {
        m.deco.push(("hulao_wall".into(), x, PASS_Y));
        x += 384.0;
    }
    m.deco.push(("hulao_wall_corner".into(), (x - 384.0 + 280.0).min(W - 100.0), PASS_Y + 2.0));
    for (k, x, y) in [("banner_luu", 4300.0, 1650.0), ("fire", 3600.0, 2000.0)] {
        m.deco.push((k.into(), x, y));
    }
    m.build_nav(&[]);
    fix_reach(&mut m, &[]);
    m
}

pub fn maps() -> Vec<MapDef> {
    vec![doanh_trai_toan_tao(), duong_ti_thuy(), lac_duong_chay(), hoang_cung(), ho_lao_quan()]
}
