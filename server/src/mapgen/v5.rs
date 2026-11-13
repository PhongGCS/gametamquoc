//! Vùng 5 — Quan Độ, Hà Bắc (200), cấp 90–120 (docs/KICH_BAN_NHIEM_VU.md).
//!
//! ```text
//!                     [o_sao]                 106–114
//!                        │ (N)
//!  [thanh_nghiep] ─(W)─ [doanh_trai_quan_do] ─(E)─ [bach_ma]   90–98
//!   114–120, boss        │ (S)   hub
//!                     [ben_dien_tan]          98–106
//! ```

use super::v2::NpcSpot;
use super::*;

pub const HUB_ID: &str = "doanh_trai_quan_do";
const CAMP: Rect = super::v2::CAMP;

pub const NPCS: &[NpcSpot] = &[
    NpcSpot { id: "quan_vu_qd", name: "Quan Vũ", title: "Hán Thọ Đình Hầu", map: HUB_ID, x: 2600.0, y: 1560.0, sprite: "quan_vu", services: &["quest"], color: "#2E8B57",
        line: "Ta hàng Hán, không hàng Tào. Khi biết tin đại ca, ta sẽ đi ngay." },
    NpcSpot { id: "tao_thao_qd", name: "Tào Tháo", title: "Thừa tướng", map: HUB_ID, x: 2200.0, y: 1560.0, sprite: "tao_thao", services: &[], color: "#2B2A30",
        line: "Viên Bản Sơ quân đông mà không có chủ kiến. Ta không sợ." },
    NpcSpot { id: "truong_lieu", name: "Trương Liêu", title: "Nhiệm vụ", map: HUB_ID, x: 2060.0, y: 1650.0, sprite: "", services: &["quest"], color: "#4A5A78",
        line: "Vân Trường là bạn ta. Người hắn tin, ta cũng tin." },
    NpcSpot { id: "tuan_du", name: "Tuân Du", title: "Mưu sĩ", map: HUB_ID, x: 2740.0, y: 1650.0, sprite: "", services: &["quest"], color: "#1F4E5F",
        line: "Đánh Viên Thiệu không cần đông, cần đúng chỗ." },
    NpcSpot { id: "hua_du", name: "Hứa Du", title: "Hàng tướng", map: HUB_ID, x: 1820.0, y: 1460.0, sprite: "", services: &[], color: "#B9A27E",
        line: "Lương thảo mười vạn quân Viên đều chứa ở Ô Sào. Đốt Ô Sào, quân Viên tự tan." },
    NpcSpot { id: "tho_ren_qd", name: "Thợ rèn quân Tào", title: "Đúc đồ", map: HUB_ID, x: 1750.0, y: 2160.0, sprite: "tho_ren", services: &["forge", "shop"], color: "#1F4E5F",
        line: "Binh khí quân Tào, nặng mà bền." },
    NpcSpot { id: "quan_nhu_qd", name: "Quân nhu", title: "Thuốc men", map: HUB_ID, x: 2750.0, y: 2160.0, sprite: "quan_y", services: &["shop"], color: "#2E8B57",
        line: "Thuốc thang đủ cả, chỉ thiếu lương." },
    NpcSpot { id: "thu_kho_qd", name: "Thủ kho Quan Độ", title: "Kho đồ", map: HUB_ID, x: 3050.0, y: 2160.0, sprite: "thu_kho", services: &["storage"], color: "#1F4E5F",
        line: "Đồ gửi ở đâu, đến đây cũng lấy được." },
    NpcSpot { id: "tram_dich_qd", name: "Dịch thừa", title: "Trạm dịch", map: HUB_ID, x: 3050.0, y: 1450.0, sprite: "tram_dich", services: &["travel"], color: "#D4A537",
        line: "Ngựa trạm sẵn sàng. Khách quan muốn đi đâu?" },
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

// ====================================================================== Doanh trại Quan Độ (hub)

fn doanh_trai_quan_do() -> MapDef {
    let mut s = Spec::new(HUB_ID, "Doanh trại Quan Độ", 200_0501, (1, 1));
    s.region = 5;
    s.spawn = (2400.0, 1880.0);
    s.safe = CAMP;
    let nw = blob(650.0, 550.0, 600.0, 400.0, 501, 0.22);
    s.zones = vec![
        zone_rect("Đồng Quan Độ", "baima", [0.0, 0.0, W, H]),
        zone_blob("Rừng Thưa", "forest", nw.clone()),
        zone_rect("Doanh trại Quan Độ", "guandu", CAMP),
    ];
    let mut walls = camp_walls();
    walls.extend([([800.0, 1500.0, 110.0, 90.0], "rock"), ([4000.0, 1900.0, 120.0, 80.0], "rock")]);
    s.walls = walls;
    s.roads = vec![
        main_road(&[(2400.0, 0.0), (2420.0, 600.0), (2400.0, 1100.0), (2400.0, 2500.0), (2380.0, 3000.0), (2400.0, 3600.0)]),
        main_road(&[(0.0, 1800.0), (700.0, 1830.0), (1500.0, 1800.0), (3300.0, 1800.0), (4100.0, 1770.0), (4800.0, 1800.0)]),
    ];
    s.portals = vec![
        portal(Edge::North, "o_sao", "Ô Sào"),
        portal(Edge::South, "ben_dien_tan", "Bến Diên Tân"),
        portal(Edge::East, "bach_ma", "Bạch Mã"),
        portal(Edge::West, "thanh_nghiep", "Thành Nghiệp"),
    ];
    s.spawns = vec![sp("ha_bac_kich_binh", 4100.0, 650.0, 250.0, 5), sp("ha_bac_kich_binh", 4100.0, 3000.0, 250.0, 5)];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 8, None), ("cay", bbox(&nw), 3, Some(nw.clone())), ("quang_sat", all, 4, None)];
    s.scatter = vec![
        ("pine", bbox(&nw), 14, 100.0, Some(nw.clone())),
        ("tree", bbox(&nw), 8, 100.0, Some(nw)),
        ("baima_dry_grass", all, 40, 40.0, None),
        ("baima_rocks", all, 10, 120.0, None),
        ("pine", all, 15, 100.0, None),
        ("rock", all, 20, 40.0, None),
    ];
    for (k, x, y) in [
        ("guandu_command_tent", 1900.0, 1380.0),
        ("guandu_tent", 2650.0, 1380.0),
        ("tram_dich", 3050.0, 1370.0),
        ("guandu_tent", 1750.0, 2080.0),
        ("guandu_weapon_rack", 2750.0, 2090.0),
        ("guandu_supply_cart", 3050.0, 2080.0),
        ("guandu_catapult", 2100.0, 2380.0),
        ("guandu_catapult", 2700.0, 2380.0),
        ("guandu_banner", 2220.0, 1150.0),
        ("guandu_banner", 2580.0, 1150.0),
        ("guandu_banner", 2220.0, 2500.0),
        ("guandu_banner", 2580.0, 2500.0),
        ("fire", 2100.0, 2000.0),
        ("fire", 2700.0, 2000.0),
    ] {
        s.furniture.push((k.into(), x, y));
    }
    let mut m = s.finish();
    // lũy đất ngoài trại (Quan Độ thủ thành)
    for x in [900.0, 1300.0, 3500.0, 3900.0] {
        m.deco.push(("guandu_rampart".into(), x, 950.0));
        m.deco.push(("guandu_rampart".into(), x, 2750.0));
    }
    m.build_nav(&npc_points(HUB_ID));
    fix_reach(&mut m, &npc_points(HUB_ID));
    m
}

// ====================================================================== Bạch Mã (E, cổng W → hub)

fn bach_ma() -> MapDef {
    let mut s = Spec::new("bach_ma", "Bạch Mã", 200_0502, (2, 1));
    s.region = 5;
    s.spawn = arrival(Edge::West);
    s.zones = vec![zone_rect("Bạch Mã", "baima", [0.0, 0.0, W, H])];
    s.roads = vec![
        main_road(&[(0.0, 1800.0), (800.0, 1770.0), (1700.0, 1830.0), (2600.0, 1800.0), (3400.0, 1780.0), (4200.0, 1800.0)]),
        trail(&[(1700.0, 1830.0), (1650.0, 1100.0), (2200.0, 800.0), (3200.0, 800.0), (3800.0, 1000.0)]),
        trail(&[(1700.0, 1830.0), (1650.0, 2500.0), (2200.0, 2850.0), (3200.0, 2850.0), (3800.0, 2600.0)]),
    ];
    s.walls = vec![([1200.0, 600.0, 120.0, 80.0], "rock"), ([3600.0, 3000.0, 110.0, 90.0], "rock")];
    s.portals = vec![portal(Edge::West, HUB_ID, "Doanh trại Quan Độ")];
    s.spawns = vec![
        sp("ha_bac_kich_binh", 1100.0, 900.0, 300.0, 8),
        sp("ha_bac_kich_binh", 1100.0, 2700.0, 300.0, 8),
        sp("ha_bac_kich_binh", 2300.0, 1300.0, 260.0, 7),
        sp("tien_dang_no_thu", 2300.0, 2300.0, 260.0, 7),
        sp("tien_dang_no_thu", 3300.0, 1100.0, 300.0, 8),
        sp("tien_dang_no_thu", 3300.0, 2500.0, 300.0, 8),
        sp("nhan_luong", 4250.0, 1800.0, 0.0, 1),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 12, None), ("quang_sat", all, 8, None), ("cay", all, 4, None)];
    s.scatter = vec![
        ("baima_chariot_wreck", all, 10, 180.0, None),
        ("baima_torn_banner", all, 14, 80.0, None),
        ("baima_spears", all, 30, 50.0, None),
        ("baima_rocks", all, 25, 120.0, None),
        ("baima_dry_grass", all, 80, 30.0, None),
        ("tree_burnt", all, 15, 100.0, None),
    ];
    s.finish()
}

// ====================================================================== Bến Diên Tân (S, cổng N → hub)

fn ben_dien_tan() -> MapDef {
    let mut s = Spec::new("ben_dien_tan", "Bến Diên Tân", 200_0503, (1, 2));
    s.region = 5;
    s.spawn = arrival(Edge::North);
    s.zones = vec![zone_rect("Bến Diên Tân", "yanjin", [0.0, 0.0, W, H])];
    // Hoàng Hà chảy ngang phía Nam bến
    s.water = vec![road("river", 360.0, &[(0.0, 2900.0), (900.0, 2850.0), (1800.0, 2950.0), (2700.0, 2880.0), (3600.0, 2960.0), (4800.0, 2900.0)])];
    let main = [(2400.0, 0.0), (2380.0, 600.0), (2450.0, 1300.0), (2400.0, 2000.0), (2350.0, 2500.0)];
    s.roads = vec![
        main_road(&main),
        branch(&[(2450.0, 1300.0), (1700.0, 1100.0), (900.0, 900.0)]),
        branch(&[(2450.0, 1300.0), (3200.0, 1100.0), (3900.0, 900.0)]),
        trail(&[(2400.0, 2000.0), (1600.0, 2150.0), (800.0, 2200.0)]),
        trail(&[(2400.0, 2000.0), (3200.0, 2150.0), (4000.0, 2200.0)]),
    ];
    s.walls = vec![([1000.0, 500.0, 110.0, 90.0], "rock"), ([3800.0, 450.0, 120.0, 80.0], "rock")];
    s.portals = vec![portal(Edge::North, HUB_ID, "Doanh trại Quan Độ")];
    s.spawns = vec![
        sp("dai_kich_si", 900.0, 900.0, 300.0, 8),
        sp("dai_kich_si", 3900.0, 900.0, 300.0, 8),
        sp("o_hoan_ky", 800.0, 2150.0, 300.0, 7),
        sp("o_hoan_ky", 4000.0, 2150.0, 300.0, 7),
        sp("dai_kich_si", 1700.0, 1700.0, 260.0, 6),
        sp("o_hoan_ky", 3100.0, 1700.0, 260.0, 6),
        sp("van_su", 2400.0, 2450.0, 0.0, 1),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", [150.0, 150.0, 4500.0, 2400.0], 12, None), ("cay", [150.0, 150.0, 4500.0, 2400.0], 6, None), ("quang_dong", [150.0, 150.0, 4500.0, 2400.0], 6, None)];
    s.scatter = vec![
        ("yanjin_cargo", [200.0, 1800.0, 4400.0, 700.0], 12, 120.0, None),
        ("yanjin_hut", [200.0, 300.0, 4400.0, 2200.0], 8, 140.0, None),
        ("baima_dry_grass", all, 50, 30.0, None),
        ("reeds", [0.0, 2500.0, W, 300.0], 40, 30.0, None),
        ("pine", [0.0, 0.0, W, 2400.0], 25, 100.0, None),
        ("rock", all, 25, 40.0, None),
    ];
    let mut m = s.finish();
    // bến đò trên bờ Bắc sông
    for x in [700.0, 1800.0, 3000.0, 4100.0] {
        let y = 2700.0;
        m.deco.push(("yanjin_pier".into(), x, y + 30.0));
        m.deco.push(("yanjin_ferry".into(), x + 60.0, y + 140.0));
        m.deco.push(("yanjin_mooring_post".into(), x - 200.0, y));
    }
    m.build_nav(&[]);
    fix_reach(&mut m, &[]);
    m
}

// ====================================================================== Ô Sào (N, cổng S → hub)

fn o_sao() -> MapDef {
    let mut s = Spec::new("o_sao", "Ô Sào", 200_0504, (1, 0));
    s.region = 5;
    s.spawn = arrival(Edge::South);
    let edge = blob(2400.0, 3330.0, 1400.0, 480.0, 541, 0.18);
    s.zones = vec![zone_rect("Kho lương Ô Sào", "wuchao", [0.0, 0.0, W, H]), zone_blob("Bìa Rừng", "baima", edge.clone())];
    let main = [(2400.0, 3600.0), (2380.0, 3000.0), (2450.0, 2350.0), (2400.0, 1700.0), (2350.0, 1100.0), (2400.0, 600.0)];
    s.roads = vec![
        main_road(&main),
        road("street", W_BRANCH, &[(600.0, 1700.0), (4200.0, 1700.0)]),
        road("street", W_BRANCH, &[(600.0, 900.0), (4200.0, 900.0)]),
        trail(&[(2380.0, 3000.0), (1600.0, 2700.0), (900.0, 2600.0)]),
        trail(&[(2380.0, 3000.0), (3200.0, 2700.0), (3900.0, 2600.0)]),
    ];
    s.walls = vec![([700.0, 3200.0, 120.0, 90.0], "rock"), ([4000.0, 3100.0, 120.0, 90.0], "rock")];
    s.roads.push(trail(&[(4200.0, 1700.0), (4800.0, 1800.0)]));
    s.portals = vec![portal(Edge::South, HUB_ID, "Doanh trại Quan Độ"), sk_portal(Edge::East, "ngu_quan", "Đường Năm Cửa Ải", 100)];
    s.spawns = vec![
        sp("hoa_cong_o_sao", 900.0, 2600.0, 300.0, 8),
        sp("hoa_cong_o_sao", 3900.0, 2600.0, 300.0, 8),
        sp("hoa_cong_o_sao", 1300.0, 1300.0, 280.0, 7),
        sp("hoa_cong_o_sao", 3500.0, 1300.0, 280.0, 7),
        sp("muu_si_vien_gia", 1300.0, 600.0, 260.0, 5),
        sp("muu_si_vien_gia", 3500.0, 600.0, 260.0, 5),
        sp("muu_si_vien_gia", 2400.0, 2050.0, 240.0, 5),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 10, None), ("cay", bbox(&edge), 6, Some(edge.clone())), ("quang_sat", all, 6, None)];
    s.scatter = vec![
        ("wuchao_grain_stack", all, 20, 140.0, None),
        ("wuchao_grain_stack_burning", all, 12, 140.0, None),
        ("wuchao_grain_stack_burnt", all, 10, 140.0, None),
        ("wuchao_sacks", all, 30, 60.0, None),
        ("wuchao_smoke", all, 10, 60.0, None),
        ("pine", bbox(&edge), 16, 100.0, Some(edge.clone())),
        ("bush", bbox(&edge), 20, 40.0, Some(edge)),
    ];
    for (k, x, y) in [
        ("wuchao_granary", 1300.0, 1550.0),
        ("wuchao_granary", 3500.0, 1550.0),
        ("wuchao_granary", 1300.0, 780.0),
        ("wuchao_granary", 3500.0, 780.0),
        ("wuchao_shelter", 1900.0, 2300.0),
        ("wuchao_shelter", 2900.0, 2300.0),
        ("wuchao_fence", 1700.0, 2550.0),
        ("wuchao_fence", 3100.0, 2550.0),
    ] {
        s.furniture.push((k.into(), x, y));
    }
    s.finish()
}

// ====================================================================== Thành Nghiệp (W, cổng E → hub)

const CITY: Rect = [500.0, 800.0, 2300.0, 2000.0];

fn thanh_nghiep() -> MapDef {
    let mut s = Spec::new("thanh_nghiep", "Thành Nghiệp", 200_0505, (0, 1));
    s.region = 5;
    s.wall_skin = "ye";
    s.spawn = arrival(Edge::East);
    let (tx, ty, tw, th) = (CITY[0], CITY[1], CITY[2], CITY[3]);
    let t = 40.0;
    let cx = tx + tw / 2.0;
    let door = GATE_DOOR / 2.0;
    s.zones = vec![zone_rect("Ngoại thành Nghiệp", "ye_snow", [0.0, 0.0, W, H]), zone_rect("Thành Nghiệp", "ye_snow", CITY)];
    let mut walls: Vec<(Rect, &'static str)> = vec![
        ([tx, ty, tw, t], "town_wall"),
        ([tx, ty + th - t, cx - door - tx, t], "town_wall"),
        ([cx + door, ty + th - t, tx + tw - cx - door, t], "town_wall"),
        ([tx + t / 2.0 - TV / 2.0, ty + t, TV, th - t], "town_wall"),
        ([tx + tw - t / 2.0 - TV / 2.0, ty + t, TV, th - t], "town_wall"),
    ];
    for (x, y) in [(tx + t / 2.0, ty + t), (tx + tw - t / 2.0, ty + t), (tx + t / 2.0, ty + th), (tx + tw - t / 2.0, ty + th)] {
        walls.push((building("wall_corner", x, y + 1.0), "wall_corner"));
    }
    walls.extend([([3600.0, 500.0, 120.0, 90.0], "rock"), ([4300.0, 3000.0, 120.0, 80.0], "rock")]);
    s.walls = walls;
    s.roads = vec![
        main_road(&[(4800.0, 1800.0), (4100.0, 1830.0), (3500.0, 1800.0), (3300.0, 2400.0), (3100.0, 3100.0), (2300.0, 3150.0), (cx, 3100.0), (cx, ty + th)]),
        road("street", W_BRANCH, &[(cx, ty + th), (cx, 1300.0)]),
        branch(&[(3500.0, 1800.0), (3600.0, 1100.0), (3900.0, 700.0)]),
    ];
    s.roads.push(trail(&[(1650.0, 2950.0), (300.0, 3050.0), (300.0, 1800.0), (0.0, 1800.0)]));
    s.portals = vec![portal(Edge::East, HUB_ID, "Doanh trại Quan Độ"), sk_portal(Edge::West, "bach_lang_son", "Bạch Lang Sơn", 115)];
    s.spawns = vec![
        sp("gau_tuyet", 3900.0, 700.0, 300.0, 6),
        sp("gau_tuyet", 4200.0, 2700.0, 300.0, 6),
        sp("gau_tuyet", 3400.0, 3250.0, 260.0, 5),
        sp("dai_kich_si", 1000.0, 1300.0, 260.0, 6),
        sp("dai_kich_si", 2300.0, 1300.0, 260.0, 6),
        sp("muu_si_vien_gia", 1000.0, 2300.0, 240.0, 4),
        sp("muu_si_vien_gia", 2300.0, 2300.0, 240.0, 4),
        sp("vien_thieu", cx, 1400.0, 0.0, 1),
    ];
    s.nodes = vec![
        ("quang_sat", [3000.0, 150.0, 1650.0, 3300.0], 8, None),
        ("huyen_thiet", [tx + 150.0, ty + 150.0, tw - 300.0, th - 300.0], 3, None),
        ("cay", [3000.0, 150.0, 1650.0, 3300.0], 6, None),
    ];
    let inside = [tx + 120.0, ty + 120.0, tw - 240.0, th - 240.0];
    s.scatter = vec![
        ("ye_pine", [2900.0, 0.0, 1900.0, H], 40, 100.0, None),
        ("ye_snow_rock", [0.0, 0.0, W, H], 40, 50.0, None),
        ("ye_firewood", [2900.0, 0.0, 1900.0, H], 8, 100.0, None),
        ("ye_house", inside, 10, 160.0, None),
        ("ye_banner_vien_frozen", inside, 6, 60.0, None),
        ("ye_firewood", inside, 6, 100.0, None),
    ];
    s.furniture = vec![("gate".into(), cx, ty + th + 1.0)];
    let mut m = s.finish();
    m.deco.retain(|d| !(d.0 != "gate" && in_r(&CITY, d.1, d.2, 60.0) && !in_r(&CITY, d.1, d.2, -100.0)));
    m.build_nav(&[]);
    fix_reach(&mut m, &[]);
    m
}

pub fn maps() -> Vec<MapDef> {
    vec![doanh_trai_quan_do(), bach_ma(), ben_dien_tan(), o_sao(), thanh_nghiep()]
}
