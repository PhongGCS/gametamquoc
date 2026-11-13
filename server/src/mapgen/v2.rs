//! Vùng 2 — Quảng Tông, Ký Châu (184), cấp 12–30 (docs/KICH_BAN_NHIEM_VU.md).
//!
//! ```text
//!                       [rung_phu_chu]          24–28
//!                            │ (N)
//!  [thanh_quang_tong] ─(W)─ [doanh_trai_lu_thuc] ─(E)─ [dong_lua_hoang]   12–18
//!   28–30, boss             │ (S)   hub (an toàn)
//!                       [dam_lay_cu_loc]        18–24
//! ```
//! Same cross as Trác Quận; the hub is reached from Trác Quận through the Trạm dịch (NPC service "travel").

use super::*;

pub const HUB_ID: &str = "doanh_trai_lu_thuc";
/// Fenced camp of Lư Thực (safe zone).
pub const CAMP: Rect = [1500.0, 1100.0, 1800.0, 1400.0];
const HUB_SPAWN: (f32, f32) = (2400.0, 1880.0);

/// NPC placed on a map (read by data.rs → NpcDef, and by mapgen for collision / reach checks).
pub struct NpcSpot {
    pub id: &'static str,
    pub name: &'static str,
    pub title: &'static str,
    pub map: &'static str,
    pub x: f32,
    pub y: f32,
    /// `npc_<sprite>` (or `prop:<code>` for a prop drawn as the NPC, e.g. the prison cart).
    pub sprite: &'static str,
    pub services: &'static [&'static str],
    pub color: &'static str,
    pub line: &'static str,
}

pub const NPCS: &[NpcSpot] = &[
    NpcSpot { id: "lu_thuc", name: "Lư Thực", title: "Trung Lang Tướng", map: HUB_ID, x: 2200.0, y: 1560.0, sprite: "", services: &["quest"], color: "#1F4E5F",
        line: "Huyền Đức có người như ngươi, ta yên lòng. Trương Giác ở Quảng Tông, giặc đông gấp mười Trác Quận." },
    NpcSpot { id: "luu_bi_qt", name: "Lưu Bị", title: "Nhiệm vụ", map: HUB_ID, x: 2600.0, y: 1560.0, sprite: "luu_bi", services: &["quest"], color: "#2E8B57",
        line: "Dẹp xong Khăn Vàng, dân mới có ngày yên ổn." },
    NpcSpot { id: "truong_phi_qt", name: "Trương Phi", title: "Nhiệm vụ", map: HUB_ID, x: 2740.0, y: 1650.0, sprite: "truong_phi", services: &["quest"], color: "#1F4E5F",
        line: "Ở đây giặc nhiều, ta ngứa tay lắm rồi!" },
    NpcSpot { id: "quan_vu_qt", name: "Quan Vũ", title: "Nhiệm vụ", map: HUB_ID, x: 2060.0, y: 1650.0, sprite: "quan_vu", services: &["quest"], color: "#2E8B57",
        line: "Anh em Trương Giác dùng yêu thuật. Muốn phá phép, phải có cách." },
    NpcSpot { id: "quan_y", name: "Quân y", title: "Thuốc men", map: HUB_ID, x: 1750.0, y: 1450.0, sprite: "", services: &["shop", "quest"], color: "#2E8B57",
        line: "Thương binh nhiều quá… Có thuốc thì mua, có thảo dược thì đem tới." },
    NpcSpot { id: "tho_ren_qt", name: "Thợ rèn quân doanh", title: "Đúc đồ", map: HUB_ID, x: 1750.0, y: 2160.0, sprite: "tho_ren", services: &["forge", "shop"], color: "#1F4E5F",
        line: "Đao gãy thì rèn lại, giáp thủng thì vá. Đem quặng tới đây." },
    NpcSpot { id: "thu_kho_qt", name: "Thủ kho quân lương", title: "Kho đồ", map: HUB_ID, x: 3050.0, y: 2160.0, sprite: "thu_kho", services: &["storage"], color: "#1F4E5F",
        line: "Đồ gửi ở Trác Quận, ở đây cũng lấy được." },
    NpcSpot { id: "tram_dich_qt", name: "Dịch thừa", title: "Trạm dịch", map: HUB_ID, x: 3050.0, y: 1450.0, sprite: "tram_dich", services: &["travel"], color: "#D4A537",
        line: "Ngựa trạm sẵn sàng. Khách quan muốn đi đâu?" },
    // trên map dã ngoại
    NpcSpot { id: "xe_tu_lu_thuc", name: "Xe tù Lư Thực", title: "", map: "dong_lua_hoang", x: 1500.0, y: 1610.0, sprite: "prop:xe_tu", services: &[], color: "#6E6A62",
        line: "Đừng để Dực Đức làm liều… Trương Giác còn đó, các ngươi đánh thay ta." },
    NpcSpot { id: "dong_trac", name: "Đổng Trác", title: "Tướng triều đình", map: "dam_lay_cu_loc", x: 2650.0, y: 2050.0, sprite: "", services: &[], color: "#2B2A30",
        line: "Hừ. Áo vải mà cũng đòi đánh giặc?" },
];

fn camp_walls() -> Vec<(Rect, &'static str)> {
    let (x, y, w, h) = (CAMP[0], CAMP[1], CAMP[2], CAMP[3]);
    let t = 30.0;
    let gap = 150.0; // half opening for the roads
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

// ====================================================================== Doanh trại Lư Thực (hub)

fn doanh_trai_lu_thuc() -> MapDef {
    let mut s = Spec::new(HUB_ID, "Doanh trại Lư Thực", 184_0201, (1, 1));
    s.region = 2;
    s.spawn = HUB_SPAWN;
    s.safe = CAMP;
    let ne = blob(4100.0, 600.0, 650.0, 450.0, 201, 0.22);
    let sw = blob(700.0, 3000.0, 650.0, 450.0, 202, 0.22);
    let nw = blob(650.0, 550.0, 600.0, 400.0, 203, 0.22);
    let se = blob(4100.0, 3000.0, 650.0, 450.0, 204, 0.22);
    s.zones = vec![
        zone_rect("Đồng Quảng Tông", "grass", [0.0, 0.0, W, H]),
        zone_blob("Ruộng Bỏ Hoang", "rice_field", ne.clone()),
        zone_blob("Ruộng Bỏ Hoang", "rice_field", sw.clone()),
        zone_blob("Rừng Thưa", "forest", nw.clone()),
        zone_blob("Rừng Thưa", "forest", se.clone()),
        zone_rect("Doanh trại Lư Thực", "han_camp", CAMP),
    ];
    let mut walls = camp_walls();
    walls.extend([
        ([800.0, 1500.0, 110.0, 90.0], "rock"),
        ([4000.0, 1900.0, 120.0, 80.0], "rock"),
    ]);
    s.walls = walls;
    s.roads = vec![
        main_road(&[(2400.0, 0.0), (2420.0, 600.0), (2400.0, 1100.0), (2400.0, 2500.0), (2380.0, 3000.0), (2400.0, 3600.0)]),
        main_road(&[(0.0, 1800.0), (700.0, 1830.0), (1500.0, 1800.0), (3300.0, 1800.0), (4100.0, 1770.0), (4800.0, 1800.0)]),
    ];
    s.portals = vec![
        portal(Edge::North, "rung_phu_chu", "Rừng Phù Chú"),
        portal(Edge::South, "dam_lay_cu_loc", "Đầm Lầy Cự Lộc"),
        portal(Edge::East, "dong_lua_hoang", "Đồng Lúa Hoang"),
        portal(Edge::West, "thanh_quang_tong", "Thành Quảng Tông"),
    ];
    s.spawns = vec![
        sp("tin_do_thai_binh", 4100.0, 650.0, 250.0, 5),
        sp("tin_do_thai_binh", 700.0, 3000.0, 250.0, 5),
        sp("tin_do_thai_binh", 4100.0, 3000.0, 250.0, 5),
        sp("tin_do_thai_binh", 650.0, 600.0, 250.0, 5),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 8, None), ("cay", bbox(&nw), 3, Some(nw.clone())), ("cay", bbox(&se), 3, Some(se.clone()))];
    s.scatter = vec![
        ("tree", bbox(&nw), 12, 100.0, Some(nw.clone())),
        ("pine", bbox(&nw), 10, 100.0, Some(nw)),
        ("tree", bbox(&se), 12, 100.0, Some(se.clone())),
        ("pine", bbox(&se), 10, 100.0, Some(se)),
        ("scarecrow", bbox(&ne), 8, 60.0, Some(ne.clone())),
        ("rice_bund", bbox(&ne), 10, 80.0, Some(ne)),
        ("scarecrow", bbox(&sw), 8, 60.0, Some(sw.clone())),
        ("rice_bund", bbox(&sw), 10, 80.0, Some(sw)),
        ("pine", all, 18, 100.0, None),
        ("rock", all, 20, 40.0, None),
        ("bush", all, 40, 40.0, None),
    ];
    let f = &mut s.furniture;
    for (k, x, y) in [
        ("han_tent", 2180.0, 1470.0),
        ("han_tent", 2620.0, 1470.0),
        ("han_tent", 1750.0, 1370.0),
        ("tram_dich", 3050.0, 1370.0),
        ("han_tent", 1750.0, 2080.0),
        ("supply_cart", 3050.0, 2080.0),
        ("watchtower", 1640.0, 1260.0),
        ("watchtower", 3160.0, 1260.0),
        ("watchtower", 1640.0, 2440.0),
        ("watchtower", 3160.0, 2440.0),
        ("flag_han", 2220.0, 1150.0),
        ("flag_han", 2580.0, 1150.0),
        ("flag_han", 2220.0, 2500.0),
        ("flag_han", 2580.0, 2500.0),
        ("weapon_rack", 2050.0, 2330.0),
        ("weapon_rack", 2750.0, 2330.0),
        ("supply_cart", 2900.0, 2380.0),
        ("fire", 2100.0, 2000.0),
        ("fire", 2700.0, 2000.0),
    ] {
        f.push((k.into(), x, y));
    }
    s.finish()
}

// ====================================================================== Đồng Lúa Hoang (E, cổng W → hub)

fn dong_lua_hoang() -> MapDef {
    let mut s = Spec::new("dong_lua_hoang", "Đồng Lúa Hoang", 184_0202, (2, 1));
    s.region = 2;
    s.spawn = arrival(Edge::West);
    let dike = blob(500.0, 1800.0, 650.0, 1300.0, 211, 0.18);
    let grove = blob(3900.0, 600.0, 600.0, 380.0, 212, 0.22);
    let grove2 = blob(3900.0, 3050.0, 600.0, 380.0, 213, 0.22);
    s.zones = vec![
        zone_rect("Đồng Lúa Hoang", "rice_field", [0.0, 0.0, W, H]),
        zone_blob("Bờ Đê", "grass", dike.clone()),
        zone_blob("Lùm Tre", "forest", grove.clone()),
        zone_blob("Lùm Tre", "forest", grove2.clone()),
    ];
    s.water = vec![road("river", 170.0, &[(2600.0, 0.0), (2550.0, 700.0), (2650.0, 1300.0), (2580.0, 1800.0), (2650.0, 2500.0), (2560.0, 3100.0), (2620.0, 3600.0)])];
    s.bridge(0, 700.0, 200.0);
    s.bridge(0, 1800.0, 290.0);
    s.bridge(0, 2900.0, 200.0);
    s.roads = vec![
        main_road(&[(0.0, 1800.0), (700.0, 1770.0), (1500.0, 1830.0), (2580.0, 1800.0), (3300.0, 1780.0), (4100.0, 1820.0)]),
        trail(&[(1500.0, 1830.0), (1450.0, 1100.0), (1800.0, 760.0), (2555.0, 700.0), (3200.0, 760.0), (3700.0, 1000.0)]),
        trail(&[(1500.0, 1830.0), (1450.0, 2500.0), (1800.0, 2850.0), (2590.0, 2900.0), (3200.0, 2850.0), (3700.0, 2600.0)]),
    ];
    s.walls = vec![
        ([3500.0, 1350.0, 120.0, 80.0], "rock"),
        ([4400.0, 2300.0, 100.0, 100.0], "rock"),
    ];
    s.portals = vec![portal(Edge::West, HUB_ID, "Doanh trại Lư Thực")];
    s.spawns = vec![
        sp("tin_do_thai_binh", 1150.0, 950.0, 300.0, 8),
        sp("tin_do_thai_binh", 1150.0, 2650.0, 300.0, 8),
        sp("tin_do_thai_binh", 2000.0, 1300.0, 280.0, 8),
        sp("tin_do_thai_binh", 2000.0, 2350.0, 280.0, 8),
        sp("luc_si_khan_vang", 3300.0, 1150.0, 300.0, 7),
        sp("luc_si_khan_vang", 3300.0, 2450.0, 300.0, 7),
        sp("luc_si_khan_vang", 4200.0, 1800.0, 320.0, 8),
        sp("luc_si_khan_vang", 3900.0, 700.0, 280.0, 6),
        sp("luc_si_khan_vang", 3900.0, 2950.0, 280.0, 6),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![
        ("thao_duoc", all, 14, None),
        ("cay", bbox(&grove), 4, Some(grove.clone())),
        ("cay", bbox(&grove2), 4, Some(grove2.clone())),
        ("linh_chi", [3000.0, 150.0, 1650.0, 3300.0], 2, None),
    ];
    s.scatter = vec![
        ("scarecrow", all, 30, 60.0, None),
        ("rice_bund", all, 45, 80.0, None),
        ("hut_burnt", [800.0, 300.0, 3800.0, 3000.0], 8, 140.0, None),
        ("pine", bbox(&grove), 14, 100.0, Some(grove.clone())),
        ("tree", bbox(&grove), 6, 100.0, Some(grove)),
        ("pine", bbox(&grove2), 14, 100.0, Some(grove2.clone())),
        ("tree", bbox(&grove2), 6, 100.0, Some(grove2)),
        ("tree", bbox(&dike), 10, 100.0, Some(dike.clone())),
        ("bush", all, 50, 40.0, None),
        ("rock", all, 15, 40.0, None),
    ];
    for (x, y) in [(2820.0, 1150.0), (2380.0, 2300.0), (2840.0, 3250.0)] {
        s.furniture.push(("water_wheel".into(), x, y));
    }
    s.finish()
}

// ====================================================================== Đầm Lầy Cự Lộc (S, cổng N → hub)

fn dam_lay_cu_loc() -> MapDef {
    let mut s = Spec::new("dam_lay_cu_loc", "Đầm Lầy Cự Lộc", 184_0203, (1, 2));
    s.region = 2;
    s.spawn = arrival(Edge::North);
    let shore = blob(2400.0, 300.0, 1400.0, 450.0, 221, 0.18);
    let isle = blob(2400.0, 2050.0, 600.0, 380.0, 222, 0.22);
    s.zones = vec![
        zone_rect("Đầm Lầy Cự Lộc", "swamp", [0.0, 0.0, W, H]),
        zone_blob("Bờ Đầm", "grass", shore.clone()),
        zone_blob("Gò Đất", "grass", isle.clone()),
    ];
    // vũng nước đọng (chặn đi), đường vòng qua giữa
    s.water = vec![
        road("river", 280.0, &[(700.0, 1300.0), (1200.0, 1450.0), (1500.0, 1400.0)]),
        road("river", 280.0, &[(3300.0, 1350.0), (3700.0, 1500.0), (4200.0, 1400.0)]),
        road("river", 300.0, &[(800.0, 2700.0), (1300.0, 2900.0), (1800.0, 2850.0)]),
        road("river", 300.0, &[(3000.0, 2850.0), (3500.0, 2750.0), (4000.0, 2900.0)]),
    ];
    let main = [(2400.0, 0.0), (2380.0, 600.0), (2450.0, 1300.0), (2400.0, 2050.0), (2350.0, 2700.0), (2400.0, 3300.0)];
    s.roads = vec![
        main_road(&main),
        branch(&[(2450.0, 1300.0), (1700.0, 1100.0), (900.0, 900.0)]),
        branch(&[(2450.0, 1300.0), (3200.0, 1100.0), (3900.0, 900.0)]),
        trail(&[(2400.0, 2050.0), (1600.0, 2150.0), (800.0, 2100.0)]),
        trail(&[(2400.0, 2050.0), (3200.0, 2150.0), (4000.0, 2100.0)]),
        trail(&[(2350.0, 2700.0), (2000.0, 3250.0), (1300.0, 3350.0)]),
        trail(&[(2350.0, 2700.0), (2800.0, 3250.0), (3500.0, 3350.0)]),
    ];
    s.walls = vec![([1000.0, 500.0, 110.0, 90.0], "rock"), ([3800.0, 450.0, 120.0, 80.0], "rock")];
    s.portals = vec![portal(Edge::North, HUB_ID, "Doanh trại Lư Thực"), sk_portal(Edge::South, "uyen_thanh", "Uyển Thành", 24)];
    s.spawns = vec![
        sp("ran_dam_lay", 900.0, 900.0, 300.0, 8),
        sp("ran_dam_lay", 3900.0, 900.0, 300.0, 8),
        sp("ran_dam_lay", 1700.0, 1150.0, 260.0, 6),
        sp("ran_dam_lay", 3150.0, 1150.0, 260.0, 6),
        sp("cung_thu_khan_vang", 800.0, 2100.0, 300.0, 8),
        sp("cung_thu_khan_vang", 4000.0, 2100.0, 300.0, 8),
        sp("cung_thu_khan_vang", 1650.0, 1900.0, 260.0, 7),
        sp("cung_thu_khan_vang", 3200.0, 1900.0, 260.0, 7),
        sp("hac_ho", 1300.0, 3350.0, 300.0, 6),
        sp("hac_ho", 3500.0, 3350.0, 300.0, 6),
        sp("hac_ho", 2400.0, 2980.0, 220.0, 5),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![
        ("thao_duoc", all, 16, None),
        ("cay", all, 6, None),
        ("linh_chi", [150.0, 2400.0, 4500.0, 1050.0], 3, None),
    ];
    s.scatter = vec![
        ("reeds", all, 140, 40.0, None),
        ("dead_tree_swamp", all, 38, 100.0, None),
        ("stump_rotten", all, 40, 50.0, None),
        ("pine", bbox(&shore), 12, 100.0, Some(shore.clone())),
        ("bush", bbox(&shore), 20, 40.0, Some(shore)),
        ("bush", all, 25, 40.0, None),
        ("tree", bbox(&isle), 5, 100.0, Some(isle)),
    ];
    s.finish()
}

// ====================================================================== Rừng Phù Chú (N, cổng S → hub)

fn rung_phu_chu() -> MapDef {
    let mut s = Spec::new("rung_phu_chu", "Rừng Phù Chú", 184_0204, (1, 0));
    s.region = 2;
    s.spawn = arrival(Edge::South);
    let edge = blob(2400.0, 3330.0, 1400.0, 480.0, 231, 0.18);
    let shrine = blob(2400.0, 560.0, 700.0, 420.0, 232, 0.15);
    s.zones = vec![
        zone_rect("Rừng Phù Chú", "talisman_forest", [0.0, 0.0, W, H]),
        zone_blob("Bìa Rừng", "forest", edge.clone()),
        zone_blob("Đàn Phù", "talisman_forest", shrine.clone()),
    ];
    let main = [(2400.0, 3600.0), (2380.0, 3000.0), (2450.0, 2350.0), (2400.0, 1700.0), (2350.0, 1150.0), (2400.0, 900.0)];
    s.roads = vec![
        main_road(&main),
        branch(&[(2450.0, 2350.0), (1600.0, 2200.0), (900.0, 1900.0)]),
        branch(&[(2450.0, 2350.0), (3200.0, 2200.0), (3900.0, 1900.0)]),
        trail(&[(2350.0, 1150.0), (1800.0, 1000.0), (1300.0, 850.0)]),
        trail(&[(2350.0, 1150.0), (2900.0, 1000.0), (3500.0, 850.0)]),
        trail(&[(2380.0, 3000.0), (1800.0, 2950.0), (1200.0, 2900.0)]),
        trail(&[(2380.0, 3000.0), (2950.0, 2950.0), (3600.0, 2900.0)]),
    ];
    s.walls = vec![
        ([700.0, 1300.0, 120.0, 90.0], "rock"),
        ([4000.0, 1300.0, 120.0, 90.0], "rock"),
        ([1500.0, 2600.0, 100.0, 100.0], "rock"),
    ];
    s.portals = vec![portal(Edge::South, HUB_ID, "Doanh trại Lư Thực")];
    s.spawns = vec![
        sp("dao_si_hoang_can", 1200.0, 2900.0, 300.0, 7),
        sp("dao_si_hoang_can", 3600.0, 2900.0, 300.0, 7),
        sp("dao_si_hoang_can", 900.0, 1900.0, 300.0, 7),
        sp("dao_si_hoang_can", 3900.0, 1900.0, 300.0, 7),
        sp("quy_binh_phu_chu", 1300.0, 850.0, 300.0, 9),
        sp("quy_binh_phu_chu", 3500.0, 850.0, 300.0, 9),
        sp("quy_binh_phu_chu", 1700.0, 1600.0, 280.0, 8),
        sp("quy_binh_phu_chu", 3100.0, 1600.0, 280.0, 8),
        sp("truong_bao", 2400.0, 560.0, 0.0, 1),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![
        ("cay", all, 12, None),
        ("thao_duoc", all, 10, None),
        ("huyen_thiet", [150.0, 150.0, 4500.0, 1200.0], 3, None),
    ];
    s.scatter = vec![
        ("talisman_tree", all, 85, 100.0, None),
        ("pine", all, 30, 100.0, None),
        ("rune_pillar", all, 16, 120.0, None),
        ("wisp", all, 40, 30.0, None),
        ("bush", all, 60, 40.0, None),
        ("rock", all, 25, 40.0, None),
        ("tree", bbox(&edge), 10, 100.0, Some(edge)),
    ];
    // vòng cột bùa quanh chỗ Trương Bảo đứng
    for i in [0, 1, 3, 4, 5, 6, 7] {
        // i = 2 (phía Nam) bỏ: chỗ đó là đầu đường lớn
        let a = i as f32 * TAU / 8.0;
        s.furniture.push(("rune_pillar".into(), (2400.0 + a.cos() * 330.0).round(), (560.0 + a.sin() * 220.0).round()));
    }
    s.finish()
}

// ====================================================================== Thành Quảng Tông (W, cổng E → hub)

/// City walls (prop_wall_guangzong*): south gate only.
pub const CITY: Rect = [500.0, 800.0, 2300.0, 2000.0];

fn thanh_quang_tong() -> MapDef {
    let mut s = Spec::new("thanh_quang_tong", "Thành Quảng Tông", 184_0205, (0, 1));
    s.region = 2;
    s.wall_skin = "guangzong";
    s.spawn = arrival(Edge::East);
    let (tx, ty, tw, th) = (CITY[0], CITY[1], CITY[2], CITY[3]);
    let t = 40.0;
    let cx = tx + tw / 2.0;
    let door = GATE_DOOR / 2.0;
    let fields = blob(3900.0, 1800.0, 800.0, 1400.0, 241, 0.18);
    s.zones = vec![
        zone_rect("Ngoại thành Quảng Tông", "guangzong", [0.0, 0.0, W, H]),
        zone_blob("Đồng Hoang", "rice_field", fields.clone()),
        zone_rect("Thành Quảng Tông", "guangzong", CITY),
    ];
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
    walls.extend([
        ([3600.0, 500.0, 120.0, 90.0], "rock"),
        ([4300.0, 3000.0, 120.0, 80.0], "rock"),
        ([3000.0, 3200.0, 150.0, 80.0], "rock"),
    ]);
    s.walls = walls;
    s.roads = vec![
        main_road(&[(4800.0, 1800.0), (4100.0, 1830.0), (3500.0, 1800.0), (3300.0, 2400.0), (3100.0, 3100.0), (2300.0, 3150.0), (cx, 3100.0), (cx, ty + th)]),
        road("street", W_BRANCH, &[(cx, ty + th), (cx, 1500.0)]),
        branch(&[(3500.0, 1800.0), (3600.0, 1100.0), (3900.0, 700.0)]),
        trail(&[(3300.0, 2400.0), (3900.0, 2700.0), (4300.0, 2700.0)]),
        trail(&[(cx, 3100.0), (300.0, 3100.0), (300.0, 1800.0), (0.0, 1800.0)]),
    ];
    s.portals = vec![portal(Edge::East, HUB_ID, "Doanh trại Lư Thực"), sk_portal(Edge::West, "luong_chau", "Lương Châu", 26)];
    s.spawns = vec![
        // ngoại thành
        sp("dao_si_hoang_can", 3900.0, 700.0, 300.0, 7),
        sp("quy_binh_phu_chu", 4200.0, 2700.0, 300.0, 8),
        sp("quy_binh_phu_chu", 3400.0, 3250.0, 260.0, 7),
        sp("dao_si_hoang_can", 2000.0, 3250.0, 260.0, 6),
        // trong thành
        sp("quy_binh_phu_chu", 1000.0, 1400.0, 260.0, 7),
        sp("quy_binh_phu_chu", 2300.0, 1400.0, 260.0, 7),
        sp("quy_binh_phu_chu", 1000.0, 2300.0, 260.0, 7),
        sp("quy_binh_phu_chu", 2300.0, 2300.0, 260.0, 7),
        sp("truong_luong", cx, 2380.0, 0.0, 1),
        sp("truong_giac", cx, 1420.0, 0.0, 1),
    ];
    s.nodes = vec![
        ("quang_sat", [3000.0, 150.0, 1650.0, 3300.0], 8, None),
        ("quang_dong", [3000.0, 150.0, 1650.0, 3300.0], 4, None),
        ("huyen_thiet", [tx + 150.0, ty + 150.0, tw - 300.0, th - 300.0], 3, None),
    ];
    let inside = [tx + 120.0, ty + 120.0, tw - 240.0, th - 240.0];
    s.scatter = vec![
        ("tree_burnt", [2900.0, 0.0, 1900.0, H], 25, 100.0, None),
        ("scarecrow", bbox(&fields), 10, 60.0, Some(fields.clone())),
        ("hut_burnt", bbox(&fields), 5, 140.0, Some(fields)),
        ("rock", [0.0, 0.0, W, H], 40, 40.0, None),
        ("bush", [0.0, 0.0, W, H], 40, 40.0, None),
        ("hut_burnt", inside, 8, 140.0, None),
        ("flag", inside, 6, 60.0, None),
    ];
    s.furniture = vec![("altar_zhang_jue".into(), cx, 1250.0), ("gate".into(), cx, ty + th + 1.0)];
    let mut m = s.finish();
    // không rải gì ra ngoài sau tường thành phía Tây / Bắc / Nam (map hẹp ngoài tường)
    m.deco.retain(|d| !(d.0 != "gate" && d.0 != "altar_zhang_jue" && in_r(&CITY, d.1, d.2, 60.0) && !in_r(&CITY, d.1, d.2, -100.0)));
    m.build_nav(&[]);
    fix_reach(&mut m, &[]);
    m
}

pub fn maps() -> Vec<MapDef> {
    vec![doanh_trai_lu_thuc(), dong_lua_hoang(), dam_lay_cu_loc(), rung_phu_chu(), thanh_quang_tong()]
}
