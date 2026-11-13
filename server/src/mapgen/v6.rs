//! Vùng 6 — Kinh Châu, Xích Bích (207–208), cấp 120–150 (docs/KICH_BAN_NHIEM_VU.md).
//!
//! ```text
//!                     [giang_lang]            136–144
//!                          │ (N)
//!  [xich_bich] ─(W)─ [thanh_tan_da] ─(E)─ [bac_vong_pha]   120–128
//!   144–150, boss      │ (S)   hub (thành có tường)
//!                     [doc_truong_ban]        128–136
//! ```

use super::v2::NpcSpot;
use super::*;

pub const HUB_ID: &str = "thanh_tan_da";
const CITY: Rect = [1300.0, 1000.0, 2200.0, 1600.0];

pub const NPCS: &[NpcSpot] = &[
    NpcSpot { id: "luu_bi_td", name: "Lưu Bị", title: "Nhiệm vụ", map: HUB_ID, x: 2600.0, y: 1560.0, sprite: "luu_bi", services: &["quest"], color: "#2E8B57",
        line: "Ta ba lần đến Long Trung… chỉ mong được một người bày mưu." },
    NpcSpot { id: "gia_cat_luong_td", name: "Gia Cát Lượng", title: "Quân sư", map: HUB_ID, x: 2200.0, y: 1560.0, sprite: "gia_cat_luong", services: &["quest"], color: "#E8E4D8",
        line: "Thiên hạ chia ba, việc đã định. Chỉ còn chờ thời." },
    NpcSpot { id: "quan_vu_td", name: "Quan Vũ", title: "Nhiệm vụ", map: HUB_ID, x: 2060.0, y: 1650.0, sprite: "quan_vu", services: &["quest"], color: "#2E8B57",
        line: "Thằng nhãi mới ra núi… thôi, cứ xem hắn dùng binh." },
    NpcSpot { id: "truong_phi_td", name: "Trương Phi", title: "Nhiệm vụ", map: HUB_ID, x: 2740.0, y: 1650.0, sprite: "truong_phi", services: &["quest"], color: "#1F4E5F",
        line: "Đánh thì đánh, nói nhiều làm gì!" },
    NpcSpot { id: "trieu_van_td", name: "Triệu Vân", title: "Nhiệm vụ", map: HUB_ID, x: 3000.0, y: 1460.0, sprite: "trieu_van", services: &["quest"], color: "#E8E4D8",
        line: "Tử Long ở đây, chúa công cứ yên tâm." },
    NpcSpot { id: "tu_thu", name: "Từ Thứ", title: "Mưu sĩ", map: HUB_ID, x: 1800.0, y: 1460.0, sprite: "", services: &["quest"], color: "#4A5A78",
        line: "Ở Long Trung có Ngọa Long. Được người ấy thì được thiên hạ." },
    NpcSpot { id: "tho_ren_td", name: "Thợ rèn Tân Dã", title: "Đúc đồ", map: HUB_ID, x: 1800.0, y: 2160.0, sprite: "tho_ren", services: &["forge", "shop"], color: "#1F4E5F",
        line: "Thành nhỏ, nhưng thép không tệ." },
    NpcSpot { id: "quan_nhu_td", name: "Hiệu thuốc", title: "Thuốc men", map: HUB_ID, x: 2200.0, y: 2300.0, sprite: "quan_y", services: &["shop"], color: "#2E8B57",
        line: "Đường xa, mang thêm thuốc đi." },
    NpcSpot { id: "thu_kho_td", name: "Thủ kho Tân Dã", title: "Kho đồ", map: HUB_ID, x: 3000.0, y: 2160.0, sprite: "thu_kho", services: &["storage"], color: "#1F4E5F",
        line: "Đồ gửi ở đâu, đến đây cũng lấy được." },
    NpcSpot { id: "tram_dich_td", name: "Dịch thừa", title: "Trạm dịch", map: HUB_ID, x: 2620.0, y: 2300.0, sprite: "tram_dich", services: &["travel"], color: "#D4A537",
        line: "Ngựa trạm sẵn sàng. Khách quan muốn đi đâu?" },
    // trên map dã ngoại
    NpcSpot { id: "dong_tu_long_trung", name: "Đồng tử", title: "Long Trung", map: "bac_vong_pha", x: 4050.0, y: 640.0, sprite: "", services: &[], color: "#B9A27E",
        line: "Tiên sinh đang ngủ trưa. Khách cứ đứng chờ." },
    NpcSpot { id: "gia_cat_luong", name: "Gia Cát Lượng", title: "Ngọa Long", map: "bac_vong_pha", x: 4300.0, y: 560.0, sprite: "", services: &[], color: "#E8E4D8",
        line: "Đại mộng thùy tiên giác? Bình sinh ngã tự tri…" },
    NpcSpot { id: "trieu_van_truong_ban", name: "Triệu Vân", title: "Trường Bản", map: "doc_truong_ban", x: 1200.0, y: 2650.0, sprite: "trieu_van", services: &[], color: "#E8E4D8",
        line: "Ấu chúa đây! Đường về nhờ ngươi mở!" },
    NpcSpot { id: "that_tinh_dan", name: "Thất Tinh Đàn", title: "", map: "xich_bich", x: 3700.0, y: 900.0, sprite: "prop:that_tinh_dan", services: &[], color: "#B9A27E",
        line: "Gió Đông… sắp nổi." },
];

// ====================================================================== Thành Tân Dã (hub)

fn thanh_tan_da() -> MapDef {
    let mut s = Spec::new(HUB_ID, "Thành Tân Dã", 207_0601, (1, 1));
    s.region = 6;
    s.wall_skin = "xinye";
    s.spawn = (2400.0, 1850.0);
    s.safe = CITY;
    let (tx, ty, tw, th) = (CITY[0], CITY[1], CITY[2], CITY[3]);
    let t = 40.0;
    let cx = tx + tw / 2.0;
    let door = GATE_DOOR / 2.0;
    let ne = blob(4100.0, 600.0, 650.0, 450.0, 601, 0.22);
    let sw = blob(700.0, 3000.0, 650.0, 450.0, 602, 0.22);
    s.zones = vec![
        zone_rect("Ngoại thành Tân Dã", "grass", [0.0, 0.0, W, H]),
        zone_blob("Ruộng", "rice_field", ne.clone()),
        zone_blob("Rừng Thưa", "forest", sw.clone()),
        zone_rect("Thành Tân Dã", "xinye", CITY),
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
        portal(Edge::North, "giang_lang", "Giang Lăng"),
        portal(Edge::South, "doc_truong_ban", "Dốc Trường Bản"),
        portal(Edge::East, "bac_vong_pha", "Bác Vọng Pha"),
        portal(Edge::West, "xich_bich", "Xích Bích"),
    ];
    s.spawns = vec![sp("thanh_chau_binh", 4200.0, 3000.0, 250.0, 5), sp("thanh_chau_binh", 650.0, 600.0, 250.0, 5)];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 8, None), ("cay", bbox(&sw), 3, Some(sw.clone())), ("quang_sat", all, 4, None)];
    s.scatter = vec![
        ("tree", bbox(&sw), 12, 100.0, Some(sw.clone())),
        ("pine", bbox(&sw), 10, 100.0, Some(sw)),
        ("scarecrow", bbox(&ne), 8, 60.0, Some(ne.clone())),
        ("xinye_haystack", bbox(&ne), 8, 100.0, Some(ne)),
        ("tree", all, 20, 100.0, None),
        ("rock", all, 20, 40.0, None),
        ("bush", all, 40, 40.0, None),
    ];
    for (k, x, y) in [
        ("gate", cx, ty + t + 1.0),
        ("gate", cx, ty + th + 1.0),
        ("xinye_stall", 1800.0, 1380.0),
        ("xinye_house", 3000.0, 1380.0),
        ("xinye_house", 1800.0, 2080.0),
        ("xinye_jars", 3000.0, 2090.0),
        ("xinye_house", 1620.0, 2480.0),
        ("xinye_house", 3200.0, 2480.0),
        ("xinye_house", 1620.0, 1250.0),
        ("xinye_haystack", 3200.0, 1250.0),
        ("xinye_well", 2620.0, 1660.0),
        ("tram_dich", 2760.0, 2320.0),
        ("lantern", 2245.0, 1250.0),
        ("lantern", 2555.0, 1250.0),
    ] {
        s.furniture.push((k.into(), x, y));
    }
    s.finish()
}

// ====================================================================== Bác Vọng Pha (E, cổng W → hub)

fn bac_vong_pha() -> MapDef {
    let mut s = Spec::new("bac_vong_pha", "Bác Vọng Pha", 207_0602, (2, 1));
    s.region = 6;
    s.spawn = arrival(Edge::West);
    let longtrung = blob(4150.0, 600.0, 520.0, 380.0, 611, 0.18);
    s.zones = vec![zone_rect("Bác Vọng Pha", "bowang", [0.0, 0.0, W, H]), zone_blob("Long Trung", "forest", longtrung.clone())];
    s.roads = vec![
        main_road(&[(0.0, 1800.0), (800.0, 1770.0), (1700.0, 1830.0), (2600.0, 1800.0), (3400.0, 1780.0), (4200.0, 1800.0)]),
        trail(&[(1700.0, 1830.0), (1650.0, 1100.0), (2200.0, 800.0), (3200.0, 800.0), (3900.0, 650.0)]),
        trail(&[(1700.0, 1830.0), (1650.0, 2500.0), (2200.0, 2850.0), (3200.0, 2850.0), (3800.0, 2600.0)]),
    ];
    // đường hẹp giữa hai dải vách (nơi phục hỏa công)
    let mut walls = cliff_band("cliff", 2200.0, 3600.0, 1350.0, 20.0, 0.4, &[]);
    walls.extend(cliff_band("cliff", 2200.0, 3600.0, 2250.0, 20.0, 1.3, &[]));
    walls.push(([1200.0, 600.0, 120.0, 80.0], "rock"));
    s.walls = walls;
    s.portals = vec![portal(Edge::West, HUB_ID, "Thành Tân Dã")];
    s.spawns = vec![
        sp("thanh_chau_binh", 1100.0, 900.0, 300.0, 8),
        sp("thanh_chau_binh", 1100.0, 2700.0, 300.0, 8),
        sp("thanh_chau_binh", 2900.0, 1800.0, 260.0, 8),
        sp("thuy_quan_kinh_chau", 3200.0, 2850.0, 280.0, 8),
        sp("thuy_quan_kinh_chau", 2300.0, 2850.0, 260.0, 6),
        sp("ha_hau_don", 4200.0, 1800.0, 0.0, 1),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 12, None), ("cay", bbox(&longtrung), 4, Some(longtrung.clone())), ("linh_chi", bbox(&longtrung), 2, Some(longtrung.clone()))];
    s.scatter = vec![
        ("bowang_reeds", all, 70, 60.0, None),
        ("bowang_reeds_small", all, 60, 30.0, None),
        ("bowang_reeds_burning", [2200.0, 1350.0, 1400.0, 900.0], 14, 60.0, None),
        ("bowang_tree_burnt", all, 20, 100.0, None),
        ("bowang_rocks", all, 18, 120.0, None),
        ("pine", bbox(&longtrung), 10, 100.0, Some(longtrung.clone())),
        ("tree", bbox(&longtrung), 6, 100.0, Some(longtrung)),
    ];
    s.furniture = vec![("xinye_house".into(), 4300.0, 470.0)];
    s.finish()
}

// ====================================================================== Dốc Trường Bản (S, cổng N → hub)

fn doc_truong_ban() -> MapDef {
    let mut s = Spec::new("doc_truong_ban", "Dốc Trường Bản", 207_0603, (1, 2));
    s.region = 6;
    s.spawn = arrival(Edge::North);
    s.zones = vec![zone_rect("Dốc Trường Bản", "changban", [0.0, 0.0, W, H])];
    s.water = vec![road("river", 240.0, &[(0.0, 2250.0), (900.0, 2200.0), (1800.0, 2300.0), (2700.0, 2230.0), (3600.0, 2300.0), (4800.0, 2250.0)])];
    // cầu Trường Bản ngang dòng sông (sông chạy ngang → cầu là khối dọc)
    let by = 2265.0;
    s.bridges = vec![[2400.0 - 130.0, by - 220.0, 260.0, 440.0]];
    s.roads = vec![
        main_road(&[(2400.0, 0.0), (2380.0, 700.0), (2450.0, 1400.0), (2400.0, 2000.0)]),
        main_road(&[(2400.0, 2500.0), (2380.0, 3000.0), (2400.0, 3400.0)]),
        branch(&[(2450.0, 1400.0), (1600.0, 1300.0), (800.0, 1200.0)]),
        branch(&[(2450.0, 1400.0), (3200.0, 1300.0), (4000.0, 1200.0)]),
        trail(&[(2380.0, 3000.0), (1600.0, 2900.0), (1000.0, 2700.0)]),
        trail(&[(2380.0, 3000.0), (3200.0, 2900.0), (3900.0, 2800.0)]),
    ];
    s.walls = vec![([1000.0, 500.0, 110.0, 90.0], "rock"), ([3800.0, 450.0, 120.0, 80.0], "rock")];
    s.roads.push(trail(&[(4000.0, 1200.0), (4800.0, 1800.0)]));
    s.portals = vec![portal(Edge::North, HUB_ID, "Thành Tân Dã"), sk_portal(Edge::East, "tuong_phan", "Tương Dương", 120)];
    s.spawns = vec![
        sp("ho_bao_ky", 900.0, 900.0, 300.0, 7),
        sp("ho_bao_ky", 3900.0, 900.0, 300.0, 7),
        sp("ho_bao_ky", 1600.0, 1700.0, 260.0, 6),
        sp("thiet_lien_binh", 3200.0, 1700.0, 260.0, 7),
        sp("thiet_lien_binh", 3900.0, 2900.0, 280.0, 7),
        sp("thiet_lien_binh", 2400.0, 3300.0, 260.0, 6),
        sp("hua_chu", 2400.0, 2700.0, 0.0, 1),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 12, None), ("cay", all, 6, None), ("quang_dong", all, 6, None)];
    s.scatter = vec![
        ("changban_willow", all, 30, 100.0, None),
        ("changban_mound", all, 14, 120.0, None),
        ("changban_cart", all, 8, 120.0, None),
        ("changban_bundles", all, 20, 60.0, None),
        ("changban_basket", all, 16, 50.0, None),
        ("reeds", [0.0, 2000.0, W, 500.0], 40, 30.0, None),
        ("bush", all, 30, 40.0, None),
    ];
    let mut m = s.finish();
    m.deco.push(("changban_bridge".into(), 2400.0, by + 30.0));
    m
}

// ====================================================================== Giang Lăng (N, cổng S → hub)

fn giang_lang() -> MapDef {
    let mut s = Spec::new("giang_lang", "Giang Lăng", 207_0604, (1, 0));
    s.region = 6;
    s.spawn = arrival(Edge::South);
    s.zones = vec![zone_rect("Giang Lăng", "jiangling", [0.0, 0.0, W, H])];
    // Trường Giang phía Đông, thủy trại dọc bờ
    s.water = vec![road("river", 560.0, &[(3900.0, 0.0), (3850.0, 900.0), (3950.0, 1800.0), (3880.0, 2700.0), (3920.0, 3600.0)])];
    let main = [(2400.0, 3600.0), (2380.0, 3000.0), (2450.0, 2350.0), (2400.0, 1700.0), (2350.0, 1100.0), (2400.0, 500.0)];
    s.roads = vec![
        main_road(&main),
        branch(&[(2450.0, 2350.0), (1600.0, 2200.0), (900.0, 1900.0)]),
        branch(&[(2450.0, 2350.0), (3100.0, 2200.0), (3400.0, 1900.0)]),
        trail(&[(2350.0, 1100.0), (1700.0, 950.0), (1100.0, 850.0)]),
        trail(&[(2350.0, 1100.0), (2900.0, 950.0), (3350.0, 850.0)]),
    ];
    s.walls = vec![([700.0, 1300.0, 120.0, 90.0], "rock"), ([1500.0, 2700.0, 100.0, 100.0], "rock")];
    s.roads.push(trail(&[(900.0, 1900.0), (0.0, 1800.0)]));
    s.portals = vec![portal(Edge::South, HUB_ID, "Thành Tân Dã"), sk_portal(Edge::West, "long_trung", "Long Trung", 118)];
    s.spawns = vec![
        sp("thuy_quan_kinh_chau", 1200.0, 2900.0, 300.0, 7),
        sp("cung_thu_chien_thuyen", 900.0, 1900.0, 300.0, 8),
        sp("cung_thu_chien_thuyen", 3300.0, 1900.0, 260.0, 8),
        sp("cung_thu_chien_thuyen", 1100.0, 850.0, 280.0, 7),
        sp("giao_long", 3350.0, 850.0, 260.0, 5),
        sp("giao_long", 3350.0, 2800.0, 260.0, 5),
        sp("thuy_quan_kinh_chau", 2400.0, 500.0, 260.0, 8),
    ];
    let land = [150.0, 150.0, 3100.0, 3300.0];
    s.nodes = vec![("thao_duoc", land, 12, None), ("cay", land, 8, None), ("quang_sat", land, 6, None)];
    s.scatter = vec![
        ("jiangling_stakes", [2900.0, 0.0, 600.0, H], 16, 80.0, None),
        ("jiangling_store", land, 6, 160.0, None),
        ("jiangling_tower", land, 8, 100.0, None),
        ("jiangling_banner", land, 10, 60.0, None),
        ("pine", land, 25, 100.0, None),
        ("bush", land, 30, 40.0, None),
    ];
    let mut m = s.finish();
    for (i, y) in [400.0, 1300.0, 2200.0, 3100.0].iter().enumerate() {
        let x = line_x_at(&m.water[0].pts, *y);
        m.deco.push((if i % 2 == 0 { "jiangling_warship" } else { "jiangling_boat" }.into(), x, y + 40.0));
    }
    m.deco.push(("jiangling_watergate".into(), 3500.0, 1800.0));
    m.build_nav(&[]);
    fix_reach(&mut m, &[]);
    m
}

// ====================================================================== Xích Bích (W, cổng E → hub)

fn xich_bich() -> MapDef {
    let mut s = Spec::new("xich_bich", "Xích Bích", 207_0605, (0, 1));
    s.region = 6;
    s.spawn = arrival(Edge::East);
    s.zones = vec![zone_rect("Xích Bích", "chibi", [0.0, 0.0, W, H])];
    // Trường Giang phía Tây, hạm đội Tào xích liền nhau trên sông
    s.water = vec![road("river", 900.0, &[(700.0, 0.0), (750.0, 900.0), (650.0, 1800.0), (720.0, 2700.0), (680.0, 3600.0)])];
    s.roads = vec![
        main_road(&[(4800.0, 1800.0), (4100.0, 1830.0), (3300.0, 1800.0), (2300.0, 1800.0)]),
        branch(&[(3300.0, 1800.0), (3500.0, 1100.0), (3700.0, 950.0)]),
        branch(&[(3300.0, 1800.0), (3300.0, 2700.0), (2400.0, 3000.0)]),
        trail(&[(2300.0, 1800.0), (1700.0, 1300.0), (1500.0, 800.0)]),
        trail(&[(2300.0, 1800.0), (1700.0, 2400.0), (1500.0, 2900.0)]),
    ];
    s.walls = vec![([4000.0, 500.0, 120.0, 90.0], "rock"), ([4300.0, 3000.0, 120.0, 80.0], "rock")];
    s.roads.push(trail(&[(2300.0, 1800.0), (2400.0, 900.0), (2400.0, 0.0)]));
    s.portals = vec![portal(Edge::East, HUB_ID, "Thành Tân Dã"), sk_portal(Edge::North, "sai_tang", "Sài Tang", 130)];
    s.spawns = vec![
        sp("thiet_lien_binh", 3300.0, 2700.0, 280.0, 7),
        sp("hoa_thuyen_cam_tu", 1600.0, 900.0, 260.0, 6),
        sp("hoa_thuyen_cam_tu", 1600.0, 2800.0, 260.0, 6),
        sp("giao_long", 1500.0, 1800.0, 220.0, 5),
        sp("thiet_lien_binh", 2400.0, 3000.0, 260.0, 6),
        sp("cung_thu_chien_thuyen", 2600.0, 900.0, 260.0, 6),
        sp("tao_thao", 1900.0, 1800.0, 0.0, 1),
    ];
    let land = [1300.0, 150.0, 3350.0, 3300.0];
    s.nodes = vec![("thao_duoc", land, 10, None), ("quang_sat", land, 8, None), ("huyen_thiet", land, 3, None)];
    s.scatter = vec![
        ("chibi_debris", land, 20, 90.0, None),
        ("chibi_wreck", [1100.0, 0.0, 700.0, H], 8, 140.0, None),
        ("chibi_chain", [1100.0, 0.0, 700.0, H], 14, 60.0, None),
        ("chibi_smoke", land, 10, 60.0, None),
        ("rock", land, 30, 40.0, None),
        ("pine", [3000.0, 0.0, 1800.0, H], 20, 100.0, None),
    ];
    let mut m = s.finish();
    // vách đỏ 赤壁 dọc bờ, chiến thuyền xích liền và hỏa thuyền trên mặt sông
    for y in [500.0, 1400.0, 2300.0, 3200.0] {
        m.deco.push(("chibi_cliff".into(), 1450.0, y));
    }
    for (i, y) in [300.0, 1050.0, 1800.0, 2550.0, 3300.0].iter().enumerate() {
        let x = line_x_at(&m.water[0].pts, *y);
        m.deco.push((if i % 2 == 0 { "chibi_chained_ships_burning" } else { "chibi_chained_ships" }.into(), x, *y));
        m.deco.push(("chibi_fire_boat_burning".into(), x + 260.0, y + 220.0));
    }
    let npcs = npc_points("xich_bich");
    m.build_nav(&npcs);
    fix_reach(&mut m, &npcs);
    m
}

pub fn maps() -> Vec<MapDef> {
    vec![thanh_tan_da(), bac_vong_pha(), doc_truong_ban(), giang_lang(), xich_bich()]
}
