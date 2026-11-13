//! Vùng 4 — Từ Châu, Hạ Phì (194–199), cấp 60–90 (docs/KICH_BAN_NHIEM_VU.md).
//!
//! ```text
//!                     [nui_mang_dang]         68–76
//!                          │ (N)
//!  [tho_xuan] ─(W)─ [thanh_tu_chau] ─(E)─ [ben_song_hoai]   60–68
//!   84–90, boss       │ (S)   hub (thành có tường)
//!                     [dong_ha_bi]            76–84
//! ```

use super::v2::NpcSpot;
use super::*;

pub const HUB_ID: &str = "thanh_tu_chau";
/// Thành Từ Châu (an toàn), tường prop_wall_xuzhou*, cổng Bắc + Nam.
const CITY: Rect = [1300.0, 1000.0, 2200.0, 1600.0];

pub const NPCS: &[NpcSpot] = &[
    NpcSpot { id: "dao_khiem", name: "Đào Khiêm", title: "Từ Châu mục", map: HUB_ID, x: 2200.0, y: 1560.0, sprite: "", services: &["quest"], color: "#B9A27E",
        line: "Lão phu già yếu, Từ Châu này… mong có người nhân đức gánh vác." },
    NpcSpot { id: "luu_bi_tc", name: "Lưu Bị", title: "Nhiệm vụ", map: HUB_ID, x: 2600.0, y: 1560.0, sprite: "luu_bi", services: &["quest"], color: "#2E8B57",
        line: "Dân Từ Châu khổ vì binh đao đã lâu." },
    NpcSpot { id: "quan_vu_tc", name: "Quan Vũ", title: "Nhiệm vụ", map: HUB_ID, x: 2060.0, y: 1650.0, sprite: "quan_vu", services: &["quest"], color: "#2E8B57",
        line: "Lữ Bố ở Tiểu Bái, lòng hắn khó lường." },
    NpcSpot { id: "truong_phi_tc", name: "Trương Phi", title: "Nhiệm vụ", map: HUB_ID, x: 2740.0, y: 1650.0, sprite: "truong_phi", services: &["quest"], color: "#1F4E5F",
        line: "Rượu à? Không… không uống nữa đâu." },
    NpcSpot { id: "mi_truc", name: "Mi Trúc", title: "Phú thương", map: HUB_ID, x: 1800.0, y: 1460.0, sprite: "", services: &["quest"], color: "#4A5A78",
        line: "Nhà họ Mi có của, nguyện giúp Lưu sứ quân." },
    NpcSpot { id: "tran_dang", name: "Trần Đăng", title: "Mưu sĩ", map: HUB_ID, x: 3000.0, y: 1460.0, sprite: "", services: &["quest"], color: "#1F4E5F",
        line: "Kẻ thắng ở Từ Châu là kẻ biết chờ." },
    NpcSpot { id: "tho_ren_tc", name: "Thợ rèn Từ Châu", title: "Đúc đồ", map: HUB_ID, x: 1800.0, y: 2160.0, sprite: "tho_ren", services: &["forge", "shop"], color: "#1F4E5F",
        line: "Thép Từ Châu tôi nước sông Hoài, bền lắm." },
    NpcSpot { id: "quan_nhu_tc", name: "Hiệu thuốc", title: "Thuốc men", map: HUB_ID, x: 2200.0, y: 2300.0, sprite: "quan_y", services: &["shop"], color: "#2E8B57",
        line: "Thuốc nào cũng có, giá phải chăng." },
    NpcSpot { id: "thu_kho_tc", name: "Thủ kho Từ Châu", title: "Kho đồ", map: HUB_ID, x: 3000.0, y: 2160.0, sprite: "thu_kho", services: &["storage"], color: "#1F4E5F",
        line: "Đồ gửi ở đâu, đến đây cũng lấy được." },
    NpcSpot { id: "tram_dich_tc", name: "Dịch thừa", title: "Trạm dịch", map: HUB_ID, x: 2620.0, y: 2300.0, sprite: "tram_dich", services: &["travel"], color: "#D4A537",
        line: "Ngựa trạm sẵn sàng. Khách quan muốn đi đâu?" },
];

// ====================================================================== Thành Từ Châu (hub)

fn thanh_tu_chau() -> MapDef {
    let mut s = Spec::new(HUB_ID, "Thành Từ Châu", 194_0401, (1, 1));
    s.region = 4;
    s.wall_skin = "xuzhou";
    s.spawn = (2400.0, 1850.0);
    s.safe = CITY;
    let (tx, ty, tw, th) = (CITY[0], CITY[1], CITY[2], CITY[3]);
    let t = 40.0;
    let cx = tx + tw / 2.0;
    let door = GATE_DOOR / 2.0;
    let ne = blob(4100.0, 600.0, 650.0, 450.0, 401, 0.22);
    let sw = blob(700.0, 3000.0, 650.0, 450.0, 402, 0.22);
    s.zones = vec![
        zone_rect("Ngoại thành Từ Châu", "grass", [0.0, 0.0, W, H]),
        zone_blob("Ruộng", "rice_field", ne.clone()),
        zone_blob("Rừng Thưa", "forest", sw.clone()),
        zone_rect("Thành Từ Châu", "xuzhou", CITY),
    ];
    let mut walls: Vec<(Rect, &'static str)> = vec![
        ([tx, ty, cx - door - tx, t], "town_wall"),
        ([cx + door, ty, tx + tw - cx - door, t], "town_wall"),
        ([tx, ty + th - t, cx - door - tx, t], "town_wall"),
        ([cx + door, ty + th - t, tx + tw - cx - door, t], "town_wall"),
        ([tx + t / 2.0 - TV / 2.0, ty + t, TV, th - t], "town_wall"),
        ([tx + tw - t / 2.0 - TV / 2.0, ty + t, TV, th - t], "town_wall"),
    ];
    for (x, y) in [(tx + t / 2.0, ty + t), (tx + tw - t / 2.0, ty + t), (tx + t / 2.0, ty + th), (tx + tw - t / 2.0, ty + th)] {
        walls.push((building("wall_corner", x, y + 1.0), "wall_corner"));
    }
    walls.extend([([800.0, 1500.0, 110.0, 90.0], "rock"), ([4300.0, 2400.0, 120.0, 80.0], "rock")]);
    s.walls = walls;
    s.roads = vec![
        road("street", W_MAIN, &[(cx, ty), (cx, ty + th)]),
        road("street", W_BRANCH, &[(tx + 150.0, 1800.0), (tx + tw - 150.0, 1800.0)]),
        main_road(&[(cx, 0.0), (cx, ty)]),
        main_road(&[(cx, ty + th), (cx, H)]),
        main_road(&[(4800.0, 1800.0), (4150.0, 1800.0), (3950.0, 1100.0), (3400.0, 720.0), (cx, 700.0)]),
        main_road(&[(0.0, 1800.0), (750.0, 1800.0), (900.0, 2600.0), (1500.0, 2950.0), (cx, 2950.0)]),
    ];
    s.portals = vec![
        portal(Edge::North, "nui_mang_dang", "Núi Mang Đãng"),
        portal(Edge::South, "dong_ha_bi", "Đồng Hạ Bi"),
        portal(Edge::East, "ben_song_hoai", "Bến Sông Hoài"),
        portal(Edge::West, "tho_xuan", "Thọ Xuân"),
    ];
    s.spawns = vec![sp("thuy_tac_hoai_ha", 4200.0, 3000.0, 250.0, 5), sp("dao_tac_mang_dang", 650.0, 600.0, 250.0, 5)];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 8, None), ("cay", bbox(&sw), 3, Some(sw.clone())), ("quang_sat", all, 4, None)];
    s.scatter = vec![
        ("tree", bbox(&sw), 12, 100.0, Some(sw.clone())),
        ("pine", bbox(&sw), 10, 100.0, Some(sw)),
        ("scarecrow", bbox(&ne), 8, 60.0, Some(ne.clone())),
        ("rice_bund", bbox(&ne), 10, 80.0, Some(ne)),
        ("tree", all, 20, 100.0, None),
        ("pine", all, 15, 100.0, None),
        ("rock", all, 20, 40.0, None),
        ("bush", all, 40, 40.0, None),
    ];
    for (k, x, y) in [
        ("gate", cx, ty + t + 1.0),
        ("gate", cx, ty + th + 1.0),
        ("xuzhou_stall_blue", 1800.0, 1380.0),
        ("xuzhou_stall_brown", 3000.0, 1380.0),
        ("xuzhou_shop", 1800.0, 2080.0),
        ("xuzhou_house", 3000.0, 2080.0),
        ("xuzhou_house", 1620.0, 2480.0),
        ("xuzhou_house", 3200.0, 2480.0),
        ("xuzhou_house", 1620.0, 1250.0),
        ("xuzhou_house", 3200.0, 1250.0),
        ("xuzhou_well", 2620.0, 1660.0),
        ("tram_dich", 2760.0, 2320.0),
        ("lantern", 2245.0, 1250.0),
        ("lantern", 2555.0, 1250.0),
        ("lantern", 2245.0, 2400.0),
        ("lantern", 2555.0, 2400.0),
    ] {
        s.furniture.push((k.into(), x, y));
    }
    s.finish()
}

// ====================================================================== Bến Sông Hoài (E, cổng W → hub)

fn ben_song_hoai() -> MapDef {
    let mut s = Spec::new("ben_song_hoai", "Bến Sông Hoài", 194_0402, (2, 1));
    s.region = 4;
    s.spawn = arrival(Edge::West);
    s.zones = vec![zone_rect("Bến Sông Hoài", "huai_bank", [0.0, 0.0, W, H])];
    s.water = vec![road("river", 320.0, &[(3100.0, 0.0), (3050.0, 800.0), (3150.0, 1500.0), (3080.0, 2200.0), (3150.0, 2900.0), (3100.0, 3600.0)])];
    s.bridge(0, 900.0, 200.0);
    s.bridge(0, 1800.0, 290.0);
    s.bridge(0, 2800.0, 200.0);
    s.roads = vec![
        main_road(&[(0.0, 1800.0), (800.0, 1770.0), (1700.0, 1830.0), (3110.0, 1800.0), (3800.0, 1780.0), (4400.0, 1800.0)]),
        trail(&[(1700.0, 1830.0), (1650.0, 1100.0), (2200.0, 900.0), (3060.0, 900.0), (3800.0, 950.0)]),
        trail(&[(1700.0, 1830.0), (1650.0, 2500.0), (2200.0, 2800.0), (3140.0, 2800.0), (3800.0, 2700.0)]),
    ];
    s.walls = vec![([1200.0, 600.0, 120.0, 80.0], "rock"), ([4300.0, 3000.0, 110.0, 90.0], "rock")];
    s.roads.push(trail(&[(1700.0, 1830.0), (2400.0, 2600.0), (2400.0, 3600.0)]));
    s.portals = vec![portal(Edge::West, HUB_ID, "Thành Từ Châu"), sk_portal(Edge::South, "giang_dong", "Giang Đông", 65)];
    s.spawns = vec![
        sp("thuy_tac_hoai_ha", 1100.0, 900.0, 300.0, 8),
        sp("thuy_tac_hoai_ha", 1100.0, 2700.0, 300.0, 8),
        sp("thuy_tac_hoai_ha", 2300.0, 1350.0, 260.0, 7),
        sp("ca_sau_song_hoai", 2600.0, 2400.0, 220.0, 6),
        sp("ca_sau_song_hoai", 2600.0, 500.0, 220.0, 6),
        sp("ca_sau_song_hoai", 3650.0, 1300.0, 240.0, 7),
        sp("ca_sau_song_hoai", 3650.0, 2400.0, 240.0, 7),
        sp("thuy_tac_hoai_ha", 4200.0, 1800.0, 280.0, 7),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 12, None), ("cay", all, 8, None), ("quang_dong", [3400.0, 200.0, 1300.0, 3200.0], 6, None)];
    s.scatter = vec![
        ("huai_reeds", [2600.0, 0.0, 1100.0, H], 70, 30.0, None),
        ("huai_fish_rack", [300.0, 300.0, 2300.0, 3000.0], 10, 120.0, None),
        ("huai_fish_traps", [2500.0, 0.0, 1300.0, H], 12, 60.0, None),
        ("huai_mooring_post", [2700.0, 0.0, 900.0, H], 14, 40.0, None),
        ("huai_hut", [300.0, 300.0, 2200.0, 3000.0], 8, 140.0, None),
        ("tree", all, 30, 100.0, None),
        ("pine", all, 15, 100.0, None),
        ("bush", all, 40, 40.0, None),
    ];
    s.furniture = vec![("huai_fish_store".into(), 2100.0, 1600.0)];
    let mut m = s.finish();
    // bến + thuyền neo ở bờ Tây sông (đặt sau: nằm sát / trên mặt nước, không chặn)
    for y in [500.0, 1350.0, 2350.0, 3200.0] {
        let x = line_x_at(&m.water[0].pts, y);
        m.deco.push(("huai_jetty".into(), x - 230.0, y));
        m.deco.push(("huai_boat".into(), x - 20.0, y + 60.0));
    }
    m
}

// ====================================================================== Núi Mang Đãng (N, cổng S → hub)

fn nui_mang_dang() -> MapDef {
    let mut s = Spec::new("nui_mang_dang", "Núi Mang Đãng", 194_0403, (1, 0));
    s.region = 4;
    s.spawn = arrival(Edge::South);
    let foot = blob(2400.0, 3330.0, 1400.0, 480.0, 431, 0.18);
    let lair = blob(2400.0, 500.0, 750.0, 380.0, 432, 0.15);
    s.zones = vec![
        zone_rect("Núi Mang Đãng", "mangdang", [0.0, 0.0, W, H]),
        zone_blob("Chân Núi", "grass", foot.clone()),
        zone_blob("Hang Cướp", "mangdang", lair.clone()),
    ];
    let main = [(2400.0, 3600.0), (2380.0, 3000.0), (2450.0, 2350.0), (2400.0, 1700.0), (2350.0, 1100.0), (2400.0, 650.0)];
    s.roads = vec![
        main_road(&main),
        branch(&[(2450.0, 2350.0), (1600.0, 2150.0), (900.0, 1850.0)]),
        branch(&[(2450.0, 2350.0), (3200.0, 2150.0), (3900.0, 1850.0)]),
        trail(&[(2350.0, 1100.0), (1800.0, 950.0), (1300.0, 850.0)]),
        trail(&[(2350.0, 1100.0), (2900.0, 950.0), (3500.0, 850.0)]),
    ];
    let mut walls = cliff_band("cliff", 150.0, 4650.0, 2600.0, 30.0, 0.7, &[(line_x_at(&main, 2600.0), 340.0)]);
    walls.extend(cliff_band("cliff", 150.0, 4650.0, 1350.0, 30.0, 2.1, &[(line_x_at(&main, 1350.0), 340.0)]));
    s.walls = walls;
    s.roads.push(trail(&[(900.0, 1850.0), (0.0, 1800.0)]));
    s.portals = vec![portal(Edge::South, HUB_ID, "Thành Từ Châu"), sk_portal(Edge::West, "boc_duong", "Bộc Dương", 60)];
    s.spawns = vec![
        sp("dao_tac_mang_dang", 1300.0, 2950.0, 280.0, 8),
        sp("dao_tac_mang_dang", 3500.0, 2950.0, 280.0, 8),
        sp("tinh_chau_lang_ky", 900.0, 1850.0, 320.0, 7),
        sp("tinh_chau_lang_ky", 3900.0, 1850.0, 320.0, 7),
        sp("quan_vien_thuat", 1300.0, 850.0, 300.0, 8),
        sp("quan_vien_thuat", 3500.0, 850.0, 300.0, 8),
        sp("dao_tac_mang_dang", 2400.0, 500.0, 260.0, 10),
    ];
    let upper = [150.0, 150.0, 4500.0, 2350.0];
    s.nodes = vec![("quang_sat", upper, 10, None), ("quang_dong", upper, 6, None), ("huyen_thiet", [150.0, 150.0, 4500.0, 1100.0], 3, None)];
    s.scatter = vec![
        ("mangdang_rocks", [0.0, 0.0, W, H], 50, 120.0, None),
        ("mangdang_spire", upper, 18, 120.0, None),
        ("rock", [0.0, 0.0, W, H], 80, 40.0, None),
        ("pine", [0.0, 0.0, W, H], 40, 100.0, None),
        ("tree", bbox(&foot), 10, 100.0, Some(foot)),
    ];
    for (k, x, y) in [
        ("mangdang_cave", 2400.0, 260.0),
        ("mangdang_tent", 1950.0, 520.0),
        ("mangdang_tent", 2850.0, 520.0),
        ("mangdang_flag", 2150.0, 760.0),
        ("mangdang_flag", 2650.0, 760.0),
        ("mangdang_loot", 2600.0, 420.0),
        ("mangdang_loot", 2200.0, 420.0),
        ("mangdang_palisade", 1700.0, 820.0),
        ("mangdang_palisade", 3100.0, 820.0),
        ("mangdang_tent", 1300.0, 2700.0),
        ("mangdang_tent", 3500.0, 2700.0),
    ] {
        s.furniture.push((k.into(), x, y));
    }
    s.finish()
}

// ====================================================================== Đồng Hạ Bi (S, cổng N → hub)

fn dong_ha_bi() -> MapDef {
    let mut s = Spec::new("dong_ha_bi", "Đồng Hạ Bi", 194_0404, (1, 2));
    s.region = 4;
    s.spawn = arrival(Edge::North);
    let dike = blob(2400.0, 300.0, 1400.0, 450.0, 441, 0.18);
    s.zones = vec![zone_rect("Đồng Hạ Bi", "hapi_flood", [0.0, 0.0, W, H]), zone_blob("Đê", "grass", dike.clone())];
    s.water = vec![
        road("river", 300.0, &[(600.0, 1350.0), (1200.0, 1500.0), (1600.0, 1450.0)]),
        road("river", 300.0, &[(3200.0, 1400.0), (3700.0, 1550.0), (4300.0, 1450.0)]),
        road("river", 320.0, &[(700.0, 2700.0), (1300.0, 2900.0), (1800.0, 2850.0)]),
        road("river", 320.0, &[(3000.0, 2850.0), (3500.0, 2750.0), (4100.0, 2900.0)]),
    ];
    let main = [(2400.0, 0.0), (2380.0, 600.0), (2450.0, 1300.0), (2400.0, 2050.0), (2350.0, 2700.0), (2400.0, 3300.0)];
    s.roads = vec![
        main_road(&main),
        branch(&[(2450.0, 1300.0), (1700.0, 1100.0), (900.0, 900.0)]),
        branch(&[(2450.0, 1300.0), (3200.0, 1100.0), (3900.0, 900.0)]),
        trail(&[(2400.0, 2050.0), (1600.0, 2150.0), (800.0, 2100.0)]),
        trail(&[(2400.0, 2050.0), (3200.0, 2150.0), (4000.0, 2100.0)]),
    ];
    s.walls = vec![([1000.0, 500.0, 110.0, 90.0], "rock"), ([3800.0, 450.0, 120.0, 80.0], "rock")];
    s.portals = vec![portal(Edge::North, HUB_ID, "Thành Từ Châu")];
    s.spawns = vec![
        sp("ham_tran_doanh", 900.0, 900.0, 300.0, 8),
        sp("ham_tran_doanh", 3900.0, 900.0, 300.0, 8),
        sp("ham_tran_doanh", 800.0, 2100.0, 300.0, 8),
        sp("ham_tran_doanh", 4000.0, 2100.0, 300.0, 8),
        sp("ham_tran_doanh", 2400.0, 3200.0, 260.0, 7),
        sp("cao_thuan", 1300.0, 3350.0, 0.0, 1),
        sp("tran_cung", 3500.0, 3350.0, 0.0, 1),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 12, None), ("cay", all, 6, None), ("linh_chi", [150.0, 2300.0, 4500.0, 1100.0], 2, None)];
    s.scatter = vec![
        ("hapi_flooded_house", all, 12, 160.0, None),
        ("hapi_dead_tree", all, 30, 100.0, None),
        ("hapi_boat_wreck", all, 8, 140.0, None),
        ("hapi_sandbags", all, 20, 120.0, None),
        ("reeds", all, 60, 40.0, None),
        ("pine", bbox(&dike), 10, 100.0, Some(dike.clone())),
        ("bush", bbox(&dike), 20, 40.0, Some(dike)),
    ];
    s.furniture = vec![("hapi_wall_ruin".into(), 1300.0, 3150.0), ("hapi_wall_ruin".into(), 3500.0, 3150.0)];
    s.finish()
}

// ====================================================================== Thọ Xuân (W, cổng E → hub)

const HALL: Rect = [400.0, 900.0, 2200.0, 1800.0];

fn tho_xuan() -> MapDef {
    let mut s = Spec::new("tho_xuan", "Thọ Xuân", 194_0405, (0, 1));
    s.region = 4;
    s.spawn = arrival(Edge::East);
    let garden = blob(3900.0, 1800.0, 800.0, 1400.0, 451, 0.18);
    s.zones = vec![
        zone_rect("Ngoại cung Thọ Xuân", "xuzhou", [0.0, 0.0, W, H]),
        zone_blob("Ngự Uyển", "grass", garden.clone()),
        zone_rect("Cung Ngụy Đế", "shouchun_palace", HALL),
    ];
    s.roads = vec![
        main_road(&[(4800.0, 1800.0), (4100.0, 1830.0), (3300.0, 1800.0), (HALL[0] + HALL[2], 1800.0)]),
        road("street", W_MAIN, &[(HALL[0] + HALL[2], 1800.0), (1100.0, 1800.0)]),
        branch(&[(3300.0, 1800.0), (3300.0, 700.0), (2400.0, 500.0)]),
        branch(&[(3300.0, 1800.0), (3300.0, 2900.0), (2400.0, 3100.0)]),
    ];
    s.walls = vec![([3800.0, 500.0, 120.0, 90.0], "rock"), ([4300.0, 3000.0, 120.0, 80.0], "rock")];
    s.roads.push(trail(&[(1100.0, 1800.0), (0.0, 1800.0)]));
    s.portals = vec![portal(Edge::East, HUB_ID, "Thành Từ Châu"), sk_portal(Edge::West, "hua_xuong", "Hứa Xương", 66)];
    s.spawns = vec![
        sp("quan_vien_thuat", 3900.0, 700.0, 300.0, 8),
        sp("quan_vien_thuat", 3900.0, 2900.0, 300.0, 8),
        sp("phuong_si_vien_thuat", 2400.0, 500.0, 280.0, 7),
        sp("phuong_si_vien_thuat", 2400.0, 3100.0, 280.0, 7),
        sp("phuong_si_vien_thuat", 1800.0, 1250.0, 240.0, 6),
        sp("quan_vien_thuat", 1800.0, 2350.0, 240.0, 6),
        sp("vien_thuat", 1100.0, 1800.0, 0.0, 1),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("quang_dong", all, 8, None), ("mach_ngoc", [2800.0, 200.0, 1800.0, 3200.0], 3, None), ("thao_duoc", bbox(&garden), 6, Some(garden.clone()))];
    s.scatter = vec![
        ("shouchun_lantern", [HALL[0] + 100.0, HALL[1] + 100.0, HALL[2] - 200.0, HALL[3] - 200.0], 14, 90.0, None),
        ("shouchun_censer", [HALL[0] + 100.0, HALL[1] + 100.0, HALL[2] - 200.0, HALL[3] - 200.0], 8, 90.0, None),
        ("shouchun_treasure", [HALL[0] + 100.0, HALL[1] + 100.0, HALL[2] - 200.0, HALL[3] - 200.0], 8, 80.0, None),
        ("shouchun_chests", [HALL[0] + 100.0, HALL[1] + 100.0, HALL[2] - 200.0, HALL[3] - 200.0], 8, 80.0, None),
        ("tree", bbox(&garden), 18, 100.0, Some(garden.clone())),
        ("bush", bbox(&garden), 30, 40.0, Some(garden)),
        ("pine", all, 20, 100.0, None),
        ("rock", all, 20, 40.0, None),
    ];
    // hai hàng cột son dọc đường vào điện, bình phong hai bên ngai
    let f = &mut s.furniture;
    let mut x = HALL[0] + 500.0;
    while x < HALL[0] + HALL[2] - 100.0 {
        f.push(("shouchun_pillar".into(), x, 1550.0));
        f.push(("shouchun_pillar".into(), x, 2120.0));
        x += 330.0;
    }
    f.push(("shouchun_throne".into(), 760.0, 1700.0));
    f.push(("shouchun_screen".into(), 600.0, 1300.0));
    f.push(("shouchun_screen".into(), 600.0, 2350.0));
    s.finish()
}

pub fn maps() -> Vec<MapDef> {
    vec![thanh_tu_chau(), ben_song_hoai(), nui_mang_dang(), dong_ha_bi(), tho_xuan()]
}
