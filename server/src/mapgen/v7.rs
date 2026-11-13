//! Vùng 7 — Ích Châu, Hán Trung (211–219), cấp 150–180 (docs/KICH_BAN_NHIEM_VU.md).
//!
//! ```text
//!                     [dinh_quan_son]         166–174
//!                          │ (N)
//!  [han_trung] ─(W)─ [gia_manh_quan] ─(E)─ [lac_phuong_pha]   150–158
//!   174–180, boss      │ (S)   hub
//!                     [rung_ba_thuc]          158–166
//! ```

use super::v2::NpcSpot;
use super::*;

pub const HUB_ID: &str = "gia_manh_quan";
const CAMP: Rect = super::v2::CAMP;

pub const NPCS: &[NpcSpot] = &[
    NpcSpot { id: "bang_thong", name: "Bàng Thống", title: "Phượng Sồ", map: HUB_ID, x: 2200.0, y: 1560.0, sprite: "", services: &["quest"], color: "#6E6A62",
        line: "Ngọa Long, Phượng Sồ, được một người là đủ yên thiên hạ." },
    NpcSpot { id: "gia_cat_luong_gm", name: "Gia Cát Lượng", title: "Quân sư", map: HUB_ID, x: 2600.0, y: 1560.0, sprite: "gia_cat_luong", services: &["quest"], color: "#E8E4D8",
        line: "Lấy Ích Châu làm gốc, rồi mới tính chuyện Trung Nguyên." },
    NpcSpot { id: "luu_bi_gm", name: "Lưu Bị", title: "Chúa công", map: HUB_ID, x: 2400.0, y: 1450.0, sprite: "luu_bi", services: &["quest"], color: "#2E8B57",
        line: "Từ Trác Quận đến đây… đường dài quá." },
    NpcSpot { id: "truong_phi_gm", name: "Trương Phi", title: "Nhiệm vụ", map: HUB_ID, x: 2740.0, y: 1650.0, sprite: "truong_phi", services: &["quest"], color: "#1F4E5F",
        line: "Đường Ba Thục khó đi, nhưng ta có cách!" },
    NpcSpot { id: "hoang_trung", name: "Hoàng Trung", title: "Lão tướng", map: HUB_ID, x: 2060.0, y: 1650.0, sprite: "", services: &["quest"], color: "#C9873A",
        line: "Ai bảo Hoàng Hán Thăng già?" },
    NpcSpot { id: "phap_chinh", name: "Pháp Chính", title: "Mưu sĩ", map: HUB_ID, x: 1800.0, y: 1460.0, sprite: "", services: &["quest"], color: "#1F4E5F",
        line: "Hán Trung là cửa ngõ của Thục. Mất Hán Trung là mất Ích Châu." },
    NpcSpot { id: "su_gia_luu_chuong", name: "Sứ giả Lưu Chương", title: "Thành Đô", map: HUB_ID, x: 3000.0, y: 1460.0, sprite: "", services: &[], color: "#4A5A78",
        line: "Chúa ta… muốn bàn chuyện mở cửa thành." },
    NpcSpot { id: "tho_ren_gm", name: "Thợ rèn Gia Manh", title: "Đúc đồ", map: HUB_ID, x: 1750.0, y: 2160.0, sprite: "tho_ren", services: &["forge", "shop"], color: "#1F4E5F",
        line: "Thép Thục Sơn, rèn binh khí Thiên Tướng." },
    NpcSpot { id: "quan_nhu_gm", name: "Quân nhu", title: "Thuốc men", map: HUB_ID, x: 2750.0, y: 2160.0, sprite: "quan_y", services: &["shop"], color: "#2E8B57",
        line: "Đường núi hiểm, mang thêm thuốc." },
    NpcSpot { id: "thu_kho_gm", name: "Thủ kho Gia Manh", title: "Kho đồ", map: HUB_ID, x: 3050.0, y: 2160.0, sprite: "thu_kho", services: &["storage"], color: "#1F4E5F",
        line: "Đồ gửi ở đâu, đến đây cũng lấy được." },
    NpcSpot { id: "tram_dich_gm", name: "Dịch thừa", title: "Trạm dịch", map: HUB_ID, x: 3050.0, y: 1650.0, sprite: "tram_dich", services: &["travel"], color: "#D4A537",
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

// ====================================================================== Gia Manh Quan (hub)

fn gia_manh_quan() -> MapDef {
    let mut s = Spec::new(HUB_ID, "Doanh trại Gia Manh Quan", 214_0701, (1, 1));
    s.region = 7;
    s.spawn = (2400.0, 1880.0);
    s.safe = CAMP;
    let nw = blob(650.0, 550.0, 600.0, 400.0, 701, 0.22);
    let se = blob(4100.0, 3000.0, 650.0, 450.0, 702, 0.22);
    s.zones = vec![
        zone_rect("Đèo Gia Manh", "dingjun", [0.0, 0.0, W, H]),
        zone_blob("Rừng Thục", "bashu", nw.clone()),
        zone_blob("Rừng Thục", "bashu", se.clone()),
        zone_rect("Doanh trại Gia Manh Quan", "jiameng", CAMP),
    ];
    let mut walls = camp_walls();
    walls.extend([([800.0, 1500.0, 110.0, 90.0], "rock"), ([4000.0, 1900.0, 120.0, 80.0], "rock")]);
    s.walls = walls;
    s.roads = vec![
        main_road(&[(2400.0, 0.0), (2420.0, 600.0), (2400.0, 1100.0), (2400.0, 2500.0), (2380.0, 3000.0), (2400.0, 3600.0)]),
        main_road(&[(0.0, 1800.0), (700.0, 1830.0), (1500.0, 1800.0), (3300.0, 1800.0), (4100.0, 1770.0), (4800.0, 1800.0)]),
    ];
    s.portals = vec![
        portal(Edge::North, "dinh_quan_son", "Định Quân Sơn"),
        portal(Edge::South, "rung_ba_thuc", "Rừng Ba Thục"),
        portal(Edge::East, "lac_phuong_pha", "Lạc Phượng Pha"),
        portal(Edge::West, "han_trung", "Hán Trung"),
    ];
    s.spawns = vec![sp("ich_chau_binh", 4100.0, 650.0, 250.0, 5), sp("ich_chau_binh", 700.0, 3000.0, 250.0, 5)];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 8, None), ("cay", bbox(&nw), 3, Some(nw.clone())), ("huyen_thiet", all, 2, None)];
    s.scatter = vec![
        ("bashu_bamboo", bbox(&nw), 14, 90.0, Some(nw.clone())),
        ("bashu_fern", bbox(&nw), 14, 40.0, Some(nw)),
        ("bashu_bamboo", bbox(&se), 14, 90.0, Some(se.clone())),
        ("bashu_fern", bbox(&se), 14, 40.0, Some(se)),
        ("dingjun_pine", all, 25, 100.0, None),
        ("dingjun_rock", all, 25, 50.0, None),
    ];
    for (k, x, y) in [
        ("jiameng_command_tent", 2400.0, 1360.0),
        ("jiameng_tent", 1800.0, 1380.0),
        ("jiameng_tent", 3000.0, 1380.0),
        ("tram_dich", 3050.0, 1580.0),
        ("jiameng_tent", 1750.0, 2080.0),
        ("jiameng_weapon_rack", 2750.0, 2090.0),
        ("jiameng_supplies", 3050.0, 2080.0),
        ("jiameng_drum", 2200.0, 2330.0),
        ("jiameng_drum", 2600.0, 2330.0),
        ("jiameng_banner", 2220.0, 1150.0),
        ("jiameng_banner", 2580.0, 1150.0),
        ("jiameng_banner", 2220.0, 2500.0),
        ("jiameng_banner", 2580.0, 2500.0),
        ("fire", 2100.0, 2000.0),
        ("fire", 2700.0, 2000.0),
    ] {
        s.furniture.push((k.into(), x, y));
    }
    let mut m = s.finish();
    // cổng ải 葭萌關 trên đường Bắc, vách núi hai bên đèo
    m.deco.push(("jiameng_gate".into(), 2400.0, 640.0));
    for x in [900.0, 3900.0] {
        m.deco.push(("jiameng_cliff".into(), x, 700.0));
    }
    let npcs = npc_points(HUB_ID);
    m.build_nav(&npcs);
    fix_reach(&mut m, &npcs);
    m
}

// ====================================================================== Lạc Phượng Pha (E, cổng W → hub)

fn lac_phuong_pha() -> MapDef {
    let mut s = Spec::new("lac_phuong_pha", "Lạc Phượng Pha", 214_0702, (2, 1));
    s.region = 7;
    s.spawn = arrival(Edge::West);
    s.zones = vec![zone_rect("Lạc Phượng Pha", "luofeng", [0.0, 0.0, W, H])];
    s.roads = vec![
        main_road(&[(0.0, 1800.0), (800.0, 1770.0), (1700.0, 1830.0), (2600.0, 1800.0), (3400.0, 1780.0), (4200.0, 1800.0)]),
        trail(&[(1700.0, 1830.0), (1650.0, 1100.0), (2200.0, 800.0), (3200.0, 800.0), (3800.0, 1000.0)]),
        trail(&[(1700.0, 1830.0), (1650.0, 2500.0), (2200.0, 2850.0), (3200.0, 2850.0), (3800.0, 2600.0)]),
    ];
    // dốc hẹp: hai dải vách nơi Trương Nhiệm phục tên
    let mut walls = cliff_band("cliff", 2600.0, 3900.0, 1400.0, 25.0, 0.8, &[]);
    walls.extend(cliff_band("cliff", 2600.0, 3900.0, 2200.0, 25.0, 2.0, &[]));
    walls.push(([1200.0, 600.0, 120.0, 80.0], "rock"));
    s.walls = walls;
    s.portals = vec![portal(Edge::West, HUB_ID, "Gia Manh Quan")];
    s.spawns = vec![
        sp("ich_chau_binh", 1100.0, 900.0, 300.0, 8),
        sp("ich_chau_binh", 1100.0, 2700.0, 300.0, 8),
        sp("ich_chau_binh", 2200.0, 1300.0, 260.0, 7),
        sp("no_thu_lac_thanh", 2200.0, 2350.0, 260.0, 7),
        sp("no_thu_lac_thanh", 3300.0, 800.0, 280.0, 8),
        sp("no_thu_lac_thanh", 3300.0, 2850.0, 280.0, 8),
        sp("truong_nhiem", 3500.0, 1800.0, 0.0, 1),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 12, None), ("cay", all, 8, None), ("quang_sat", all, 6, None)];
    s.scatter = vec![
        ("luofeng_tree", all, 60, 100.0, None),
        ("luofeng_bush", all, 30, 90.0, None),
        ("luofeng_rocks", all, 18, 120.0, None),
        ("luofeng_torn_banner", all, 10, 60.0, None),
        ("pine", all, 20, 100.0, None),
    ];
    s.furniture = vec![("luofeng_white_horse".into(), 3150.0, 1650.0)];
    s.finish()
}

// ====================================================================== Rừng Ba Thục (S, cổng N → hub)

fn rung_ba_thuc() -> MapDef {
    let mut s = Spec::new("rung_ba_thuc", "Rừng Ba Thục", 214_0703, (1, 2));
    s.region = 7;
    s.spawn = arrival(Edge::North);
    s.zones = vec![zone_rect("Rừng Ba Thục", "bashu", [0.0, 0.0, W, H])];
    s.water = vec![road("river", 170.0, &[(3300.0, 0.0), (3250.0, 800.0), (3350.0, 1700.0), (3280.0, 2600.0), (3330.0, 3600.0)])];
    s.bridge(0, 1300.0, 200.0);
    s.bridge(0, 2700.0, 200.0);
    let main = [(2400.0, 0.0), (2380.0, 600.0), (2450.0, 1300.0), (2400.0, 2050.0), (2350.0, 2700.0), (2400.0, 3300.0)];
    s.roads = vec![
        main_road(&main),
        branch(&[(2450.0, 1300.0), (3290.0, 1300.0), (4100.0, 1200.0)]),
        branch(&[(2350.0, 2700.0), (3310.0, 2700.0), (4100.0, 2800.0)]),
        trail(&[(2400.0, 2050.0), (1600.0, 2150.0), (800.0, 2100.0)]),
        trail(&[(2450.0, 1300.0), (1600.0, 1100.0), (900.0, 900.0)]),
    ];
    s.walls = vec![([1000.0, 500.0, 110.0, 90.0], "rock"), ([4300.0, 450.0, 120.0, 80.0], "rock")];
    s.roads.push(main_road(&[(2400.0, 3300.0), (2400.0, 3600.0)]));
    s.roads.push(trail(&[(800.0, 2100.0), (0.0, 1800.0)]));
    s.portals = vec![
        portal(Edge::North, HUB_ID, "Gia Manh Quan"),
        sk_portal(Edge::South, "thanh_do", "Thành Đô", 152),
        sk_portal(Edge::West, "kiem_cac", "Kiếm Các", 271),
    ];
    s.spawns = vec![
        sp("bao_den_ba_thuc", 900.0, 900.0, 300.0, 7),
        sp("bao_den_ba_thuc", 800.0, 2100.0, 300.0, 7),
        sp("bao_den_ba_thuc", 1500.0, 3100.0, 280.0, 6),
        sp("tran_gam_thuc_son", 4100.0, 1200.0, 280.0, 7),
        sp("tran_gam_thuc_son", 4100.0, 2800.0, 280.0, 7),
        sp("tran_gam_thuc_son", 2900.0, 2000.0, 240.0, 6),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("cay", all, 14, None), ("thao_duoc", all, 12, None), ("linh_chi", all, 3, None), ("cay_co_thu", all, 2, None)];
    s.scatter = vec![
        ("bashu_ancient_tree", all, 30, 120.0, None),
        ("bashu_bamboo", all, 60, 80.0, None),
        ("bashu_vines", all, 25, 80.0, None),
        ("bashu_fern", all, 70, 30.0, None),
        ("bashu_boulders", all, 15, 120.0, None),
        ("bashu_mist", all, 14, 60.0, None),
    ];
    let mut m = s.finish();
    for (x, y) in [(600.0, 400.0), (4300.0, 3300.0)] {
        m.deco.push(("bashu_cliff".into(), x, y));
    }
    m.build_nav(&[]);
    fix_reach(&mut m, &[]);
    m
}

// ====================================================================== Định Quân Sơn (N, cổng S → hub)

fn dinh_quan_son() -> MapDef {
    let mut s = Spec::new("dinh_quan_son", "Định Quân Sơn", 214_0704, (1, 0));
    s.region = 7;
    s.spawn = arrival(Edge::South);
    let foot = blob(2400.0, 3330.0, 1400.0, 480.0, 741, 0.18);
    s.zones = vec![zone_rect("Định Quân Sơn", "dingjun", [0.0, 0.0, W, H]), zone_blob("Chân Núi", "bashu", foot.clone())];
    let main = [(2400.0, 3600.0), (2380.0, 3000.0), (2450.0, 2350.0), (2400.0, 1700.0), (2350.0, 1100.0), (2400.0, 750.0)];
    s.roads = vec![
        main_road(&main),
        branch(&[(2450.0, 2350.0), (1600.0, 2150.0), (900.0, 1850.0)]),
        branch(&[(2450.0, 2350.0), (3200.0, 2150.0), (3900.0, 1850.0)]),
        trail(&[(2350.0, 1100.0), (1800.0, 950.0), (1300.0, 850.0)]),
        trail(&[(2350.0, 1100.0), (2900.0, 950.0), (3500.0, 850.0)]),
    ];
    let mut walls = cliff_band("cliff", 150.0, 4650.0, 2600.0, 30.0, 0.5, &[(line_x_at(&main, 2600.0), 340.0)]);
    walls.extend(cliff_band("cliff", 150.0, 4650.0, 1350.0, 30.0, 1.6, &[(line_x_at(&main, 1350.0), 340.0)]));
    s.walls = walls;
    s.roads.push(trail(&[(2400.0, 750.0), (2400.0, 0.0)]));
    s.portals = vec![portal(Edge::South, HUB_ID, "Gia Manh Quan"), sk_portal(Edge::North, "tran_thuong", "Trần Thương", 220)];
    s.spawns = vec![
        sp("nguy_binh_han_trung", 1300.0, 2950.0, 280.0, 8),
        sp("nguy_binh_han_trung", 3500.0, 2950.0, 280.0, 8),
        sp("phuc_binh_dinh_quan", 900.0, 1850.0, 300.0, 7),
        sp("phuc_binh_dinh_quan", 3900.0, 1850.0, 300.0, 7),
        sp("nguy_binh_han_trung", 1300.0, 850.0, 280.0, 7),
        sp("phuc_binh_dinh_quan", 3500.0, 850.0, 280.0, 7),
        sp("ha_hau_uyen", 2400.0, 650.0, 0.0, 1),
    ];
    let upper = [150.0, 150.0, 4500.0, 2350.0];
    s.nodes = vec![("quang_sat", upper, 10, None), ("huyen_thiet", upper, 3, None), ("thao_duoc", bbox(&foot), 8, Some(foot.clone()))];
    s.scatter = vec![
        ("dingjun_pine", [0.0, 0.0, W, H], 60, 100.0, None),
        ("dingjun_rock", [0.0, 0.0, W, H], 50, 50.0, None),
        ("dingjun_boulders", upper, 20, 120.0, None),
        ("dingjun_tent", upper, 8, 160.0, None),
        ("dingjun_banner_wei", upper, 10, 60.0, None),
        ("bashu_fern", bbox(&foot), 30, 30.0, Some(foot)),
    ];
    for (k, x, y) in [
        ("dingjun_peak", 2400.0, 380.0),
        ("dingjun_banner_xiahou", 2150.0, 760.0),
        ("dingjun_banner_xiahou", 2650.0, 760.0),
        ("dingjun_drum", 2000.0, 900.0),
        ("dingjun_drum", 2800.0, 900.0),
        ("dingjun_rampart", 1700.0, 1000.0),
        ("dingjun_rampart", 3100.0, 1000.0),
    ] {
        s.furniture.push((k.into(), x, y));
    }
    s.finish()
}

// ====================================================================== Hán Trung (W, cổng E → hub)

const CITY: Rect = [500.0, 800.0, 2300.0, 2000.0];

fn han_trung() -> MapDef {
    let mut s = Spec::new("han_trung", "Hán Trung", 214_0705, (0, 1));
    s.region = 7;
    s.wall_skin = "hanzhong";
    s.spawn = arrival(Edge::East);
    let (tx, ty, tw, th) = (CITY[0], CITY[1], CITY[2], CITY[3]);
    let t = 40.0;
    let cx = tx + tw / 2.0;
    let door = GATE_DOOR / 2.0;
    s.zones = vec![zone_rect("Ngoại thành Hán Trung", "dingjun", [0.0, 0.0, W, H]), zone_rect("Thành Hán Trung", "hanzhong", CITY)];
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
    s.roads.push(trail(&[(3900.0, 700.0), (2400.0, 450.0), (2400.0, 0.0)]));
    s.roads.push(trail(&[(cx, 3100.0), (300.0, 3100.0), (300.0, 1800.0), (0.0, 1800.0)]));
    s.portals = vec![
        portal(Edge::East, HUB_ID, "Gia Manh Quan"),
        sk_portal(Edge::North, "ky_son", "Kỳ Sơn", 218),
        sk_portal(Edge::West, "am_binh", "Âm Bình", 221),
    ];
    s.spawns = vec![
        sp("nguy_binh_han_trung", 3900.0, 700.0, 300.0, 7),
        sp("ho_ve_quan", 4200.0, 2700.0, 300.0, 7),
        sp("ho_ve_quan", 3400.0, 3250.0, 260.0, 6),
        sp("ho_ve_quan", 1000.0, 1300.0, 260.0, 6),
        sp("ho_ve_quan", 2300.0, 1300.0, 260.0, 6),
        sp("nguy_binh_han_trung", 1000.0, 2300.0, 240.0, 6),
        sp("nguy_binh_han_trung", 2300.0, 2300.0, 240.0, 6),
        sp("tao_thao_han_trung", cx, 1400.0, 0.0, 1),
    ];
    s.nodes = vec![
        ("quang_sat", [3000.0, 150.0, 1650.0, 3300.0], 8, None),
        ("huyen_thiet", [tx + 150.0, ty + 150.0, tw - 300.0, th - 300.0], 3, None),
        ("cay", [3000.0, 150.0, 1650.0, 3300.0], 6, None),
    ];
    let inside = [tx + 120.0, ty + 120.0, tw - 240.0, th - 240.0];
    s.scatter = vec![
        ("dingjun_pine", [2900.0, 0.0, 1900.0, H], 35, 100.0, None),
        ("dingjun_rock", [0.0, 0.0, W, H], 40, 50.0, None),
        ("hanzhong_cart", [2900.0, 0.0, 1900.0, H], 6, 120.0, None),
        ("hanzhong_crates", inside, 12, 70.0, None),
        ("hanzhong_weapon_rack", inside, 8, 70.0, None),
        ("hanzhong_banner_wei", inside, 8, 60.0, None),
        ("hanzhong_censer", inside, 6, 60.0, None),
    ];
    s.furniture = vec![
        ("gate".into(), cx, ty + th + 1.0),
        ("hanzhong_yamen".into(), cx, 1180.0),
        ("hanzhong_granary".into(), 900.0, 1250.0),
        ("hanzhong_granary".into(), 2400.0, 1250.0),
    ];
    let mut m = s.finish();
    m.deco.retain(|d| !(d.0 != "gate" && in_r(&CITY, d.1, d.2, 60.0) && !in_r(&CITY, d.1, d.2, -100.0)));
    m.build_nav(&[]);
    fix_reach(&mut m, &[]);
    m
}

pub fn maps() -> Vec<MapDef> {
    vec![gia_manh_quan(), lac_phuong_pha(), rung_ba_thuc(), dinh_quan_son(), han_trung()]
}
