//! Map Sử Ký 184–192 (docs/KE_HOACH_SU_KY.md, server/content/su_ky): 5 map gắn thêm vào map lá của vùng có sẵn,
//! đi bộ tới được qua cổng ở mép ngoài map lá (không cần Trạm dịch).
//!
//! ```text
//!  Vùng 1:  [doi_bac] ─(E)─ [dich_kinh]            Dịch Kinh (U Châu) + bến Giới Kiều (biến thể ben_dien_tan@gioi_kieu)
//!  Vùng 2:  [luong_chau] ─(W)─ [thanh_quang_tong]   doanh Mỹ Dương + thành Hán Dương
//!           [dam_lay_cu_loc] ─(S)─ [uyen_thanh]      Uyển Thành + rừng trúc Hiện Sơn (biến thể rung_ba_thuc@hien_son)
//!  Vùng 3:  [truong_an] ─(W)─ [ho_lao_quan]          Trường An
//!           [lac_duong_chay] ─(S)─ [truong_sa]       Trường Sa
//! ```
//! Biến thể `map@x` ở map cũ (trac_quan@an_hy, hoang_cung@nguyen, dong_lua_hoang@lua): đồ vật đặt trong
//! `server/content/su_ky/placements.tsv` (dòng `prop`), nạp ở su_ky.rs. Vị trí NPC / điểm / hộ tống / node Sử Ký
//! cũng ở file đó (không đặt trong mã).

use super::*;

/// Map Sử Ký trên thế giới (id, vùng) — cho map_role / tài liệu.
pub const IDS: [&str; 5] = ["uyen_thanh", "luong_chau", "dich_kinh", "truong_sa", "truong_an"];

/// Doanh trại có rào gỗ (khu an toàn), mỗi cạnh mở 1 khe giữa rộng 300.
fn fenced(c: Rect) -> Vec<(Rect, &'static str)> {
    let (x, y, w, h) = (c[0], c[1], c[2], c[3]);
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

/// Tường thành (ảnh theo `wall_skin`) quanh `c` + 4 tháp góc; cổng chính Bắc / Nam (prop `gate`, cửa GATE_DOOR),
/// cổng hông Đông / Tây (prop `gate_side`, khe = đường lớn). Trả (tường, đồ vật cổng).
fn city(c: Rect, n: bool, s: bool, w_gate: bool, e_gate: bool) -> (Vec<(Rect, &'static str)>, Vec<(String, f32, f32)>) {
    let (tx, ty, tw, th) = (c[0], c[1], c[2], c[3]);
    let t = 40.0;
    let (cx, cy) = (tx + tw / 2.0, ty + th / 2.0);
    let door = GATE_DOOR / 2.0;
    let side = W_MAIN / 2.0;
    let mut walls: Vec<(Rect, &'static str)> = vec![];
    let mut furn: Vec<(String, f32, f32)> = vec![];
    for (gate, y) in [(n, ty), (s, ty + th - t)] {
        if gate {
            walls.push(([tx, y, cx - door - tx, t], "town_wall"));
            walls.push(([cx + door, y, tx + tw - cx - door, t], "town_wall"));
            furn.push(("gate".into(), cx, y + t + 1.0));
        } else {
            walls.push(([tx, y, tw, t], "town_wall"));
        }
    }
    for (gate, x) in [(w_gate, tx + t / 2.0), (e_gate, tx + tw - t / 2.0)] {
        if gate {
            walls.push(([x - TV / 2.0, ty + t, TV, cy - side - ty - t], "town_wall"));
            walls.push(([x - TV / 2.0, cy + side, TV, ty + th - cy - side], "town_wall"));
            furn.push(("gate_side".into(), x, cy + side + 1.0));
        } else {
            walls.push(([x - TV / 2.0, ty + t, TV, th - t], "town_wall"));
        }
    }
    for (x, y) in [(tx + t / 2.0, ty + t), (tx + tw - t / 2.0, ty + t), (tx + t / 2.0, ty + th), (tx + tw - t / 2.0, ty + th)] {
        walls.push((building("wall_corner", x, y + 1.0), "wall_corner"));
    }
    (walls, furn)
}

/// Bỏ đồ rải ngẫu nhiên nằm sát chân tường thành (dải 60 ngoài → 100 trong), giữ đồ đặt tay.
fn clear_wall_band(m: &mut MapDef, c: &Rect, keep: &[&str]) {
    m.deco.retain(|d| keep.contains(&d.0.as_str()) || !(in_r(c, d.1, d.2, 60.0) && !in_r(c, d.1, d.2, -100.0)));
}

fn put(s: &mut Spec, v: &[(&str, f32, f32)]) {
    for (k, x, y) in v {
        s.furniture.push((k.to_string(), *x, *y));
    }
}

// ====================================================================== Uyển Thành (S của Đầm Lầy Cự Lộc)

const UY_CAMP: Rect = [500.0, 650.0, 1400.0, 950.0];
const UY_CITY: Rect = [2700.0, 1100.0, 1700.0, 1700.0];

fn uyen_thanh() -> MapDef {
    let mut s = Spec::new("uyen_thanh", "Uyển Thành", 184_0801, (1, 3));
    s.region = 2;
    s.wall_skin = "uyen";
    s.spawn = arrival(Edge::North);
    s.safe = UY_CAMP;
    let hien_son = blob(1050.0, 2650.0, 950.0, 430.0, 801, 0.18);
    let ccx = UY_CITY[0] + UY_CITY[2] / 2.0;
    s.zones = vec![
        zone_rect("Ngoại thành Uyển", "uyen_thanh", [0.0, 0.0, W, H]),
        zone_blob("Rừng trúc Hiện Sơn", "bashu", hien_son.clone()),
        zone_rect("Doanh Chu Tuấn", "han_camp", UY_CAMP),
        zone_rect("Thành Uyển", "uyen_thanh", UY_CITY),
    ];
    let (mut walls, gates) = city(UY_CITY, false, true, false, false);
    walls.extend(fenced(UY_CAMP));
    walls.extend([([2050.0, 3000.0, 120.0, 80.0], "rock"), ([4300.0, 450.0, 120.0, 90.0], "rock")]);
    s.walls = walls;
    s.water = vec![road("river", 200.0, &[(0.0, 3260.0), (900.0, 3380.0), (2000.0, 3460.0), (3200.0, 3470.0), (4800.0, 3440.0)])];
    s.roads = vec![
        main_road(&[(2400.0, 0.0), (2400.0, 1100.0), (2300.0, 1800.0), (2350.0, 2500.0), (2600.0, 3020.0), (ccx, 3020.0), (ccx, UY_CITY[1] + UY_CITY[3])]),
        road("street", W_BRANCH, &[(ccx, UY_CITY[1] + UY_CITY[3]), (ccx, 1500.0)]),
        branch(&[(2400.0, 1125.0), (1900.0, 1125.0), (1200.0, 1125.0)]),
        branch(&[(2300.0, 1800.0), (1500.0, 2150.0), (700.0, 2300.0), (0.0, 2300.0)]),
        trail(&[(1500.0, 2150.0), (1450.0, 2700.0), (1500.0, 3120.0)]),
        trail(&[(1500.0, 3120.0), (2600.0, 3150.0), (4300.0, 3200.0)]),
        trail(&[(2400.0, 800.0), (3300.0, 650.0), (4100.0, 650.0)]),
    ];
    s.portals = vec![portal(Edge::North, "dam_lay_cu_loc", "Đầm Lầy Cự Lộc")];
    s.spawns = vec![
        sp("cung_thu_khan_vang", 3150.0, 1550.0, 250.0, 7),
        sp("luc_si_khan_vang", 3950.0, 1550.0, 250.0, 7),
        sp("dao_si_hoang_can", 3150.0, 2350.0, 240.0, 6),
        sp("cung_thu_khan_vang", 3950.0, 2350.0, 240.0, 6),
        sp("luc_si_khan_vang", 3300.0, 650.0, 260.0, 7),
        sp("dao_si_hoang_can", 4150.0, 700.0, 260.0, 7),
        sp("cung_thu_khan_vang", 4300.0, 3150.0, 220.0, 5),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 10, None), ("quang_sat", [2500.0, 200.0, 2200.0, 900.0], 4, None), ("cay", bbox(&hien_son), 5, Some(hien_son.clone()))];
    let inside = [UY_CITY[0] + 120.0, UY_CITY[1] + 120.0, UY_CITY[2] - 240.0, UY_CITY[3] - 240.0];
    s.scatter = vec![
        ("hien_son_cay", bbox(&hien_son), 14, 110.0, Some(hien_son.clone())),
        ("bashu_bamboo", bbox(&hien_son), 22, 80.0, Some(hien_son.clone())),
        ("bashu_fern", bbox(&hien_son), 20, 30.0, Some(hien_son)),
        ("tree_burnt", [2500.0, 0.0, 2300.0, 1050.0], 14, 100.0, None),
        ("rock", all, 30, 40.0, None),
        ("bush", all, 30, 40.0, None),
        ("reeds", [0.0, 3050.0, W, 550.0], 30, 30.0, None),
        ("hut_burnt", inside, 6, 150.0, None),
        ("co_khan_vang", inside, 7, 60.0, None),
    ];
    put(
        &mut s,
        &[
            // doanh Chu Tuấn (Hán)
            ("command_tent", 1200.0, 900.0),
            ("han_tent", 780.0, 1000.0),
            ("han_tent", 1620.0, 1000.0),
            ("han_tent", 780.0, 1480.0),
            ("han_tent", 1620.0, 1480.0),
            ("flag_han", 950.0, 760.0),
            ("flag_han", 1450.0, 760.0),
            ("weapon_rack", 1000.0, 1350.0),
            ("war_drum", 1400.0, 1350.0),
            ("supply_cart", 1200.0, 1520.0),
            // trận công thành phía nam: thang, xe phá thành, gạch đá vỡ ở góc tây nam
            ("thang_cong_thanh", 2930.0, 2930.0),
            ("rubble", 2820.0, 2900.0),
            ("xe_pha_thanh", 3250.0, 3150.0),
            ("flag_han", 3800.0, 3130.0),
            // trong thành: Khăn Vàng chiếm giữ
            ("tent", ccx - 300.0, 1900.0),
            ("tent", ccx + 300.0, 1900.0),
            ("fire", ccx, 2050.0),
            ("flag", ccx - 150.0, 1350.0),
            ("flag", ccx + 150.0, 1350.0),
            // Hiện Sơn: vách đá, đá lăn, bến sông
            ("hien_son_vach", 760.0, 2520.0),
            ("hien_son_go_lan", 1180.0, 2560.0),
            ("huai_jetty", 1500.0, 3240.0),
            ("hien_son_thuyen_tang", 1720.0, 3330.0),
            ("hien_son_xe_tang", 330.0, 2210.0),
        ],
    );
    for g in gates {
        s.furniture.push(g);
    }
    let mut m = s.finish();
    clear_wall_band(&mut m, &UY_CITY, &["gate", "thang_cong_thanh", "rubble"]);
    m.build_nav(&[]);
    fix_reach(&mut m, &[]);
    m
}

// ====================================================================== Lương Châu (W của Thành Quảng Tông)

const LC_CAMP: Rect = [2900.0, 1150.0, 1300.0, 1200.0];
const LC_CITY: Rect = [400.0, 500.0, 1700.0, 1100.0];

fn luong_chau() -> MapDef {
    let mut s = Spec::new("luong_chau", "Lương Châu", 185_0802, (-1, 1));
    s.region = 2;
    s.spawn = arrival(Edge::East);
    s.safe = LC_CAMP;
    let (ccx, ccy) = (LC_CAMP[0] + LC_CAMP[2] / 2.0, LC_CAMP[1] + LC_CAMP[3] / 2.0);
    let hx = LC_CITY[0] + LC_CITY[2] / 2.0;
    let steppe = blob(2200.0, 2950.0, 1900.0, 520.0, 811, 0.15);
    s.zones = vec![
        zone_rect("Đất Lương Châu", "luong_chau", [0.0, 0.0, W, H]),
        zone_blob("Thảo nguyên Khương", "baima", steppe.clone()),
        zone_rect("Doanh Mỹ Dương", "han_camp", LC_CAMP),
        zone_rect("Thành Hán Dương", "town", LC_CITY),
    ];
    let (mut walls, gates) = city(LC_CITY, false, true, false, false);
    walls.extend(fenced(LC_CAMP));
    walls.extend([([2300.0, 900.0, 120.0, 90.0], "rock"), ([4400.0, 2700.0, 120.0, 80.0], "rock"), ([200.0, 2200.0, 110.0, 90.0], "rock")]);
    s.walls = walls;
    s.roads = vec![
        main_road(&[(4800.0, 1800.0), (4400.0, 1780.0), (LC_CAMP[0] + LC_CAMP[2], ccy), (LC_CAMP[0], ccy), (2300.0, 1850.0), (hx, 1900.0), (hx, LC_CITY[1] + LC_CITY[3])]),
        road("street", W_BRANCH, &[(hx, LC_CITY[1] + LC_CITY[3]), (hx, 900.0)]),
        branch(&[(ccx, LC_CAMP[1] + LC_CAMP[3]), (ccx, 2650.0), (2600.0, 2900.0), (1200.0, 2650.0)]),
        trail(&[(ccx, 2650.0), (4100.0, 3050.0)]),
        trail(&[(ccx, LC_CAMP[1]), (ccx, 800.0), (3300.0, 520.0), (4300.0, 560.0)]),
    ];
    s.portals = vec![portal(Edge::East, "thanh_quang_tong", "Thành Quảng Tông")];
    s.spawns = vec![
        sp("khuong_ky", 1050.0, 2600.0, 300.0, 8),
        sp("khuong_cung_ky", 2000.0, 3050.0, 280.0, 8),
        sp("khuong_ky", 2900.0, 3150.0, 270.0, 7),
        sp("khuong_cung_ky", 4150.0, 3100.0, 250.0, 7),
        sp("khuong_ky", 3250.0, 520.0, 250.0, 6),
        sp("khuong_cung_ky", 4300.0, 560.0, 240.0, 6),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 10, None), ("quang_sat", all, 6, None), ("quang_dong", all, 3, None)];
    s.scatter = vec![
        ("luong_chau_dead_poplar", all, 22, 110.0, None),
        ("luong_chau_thorn_bush", all, 30, 50.0, None),
        ("luong_chau_rock", all, 26, 50.0, None),
        ("baima_dry_grass", bbox(&steppe), 30, 30.0, Some(steppe)),
        ("rock", all, 15, 40.0, None),
    ];
    put(
        &mut s,
        &[
            // doanh Mỹ Dương: cổng doanh phía nam, trướng chủ soái phía bắc
            ("luong_chau_camp_gate", ccx, LC_CAMP[1] + LC_CAMP[3] + 2.0),
            ("command_tent", ccx, 1420.0),
            ("luong_chau_tent", 3200.0, 1460.0),
            ("luong_chau_tent", 3900.0, 1460.0),
            ("luong_chau_tent", 3200.0, 2180.0),
            ("luong_chau_tent", 3900.0, 2180.0),
            ("luong_chau_banner_han", ccx - 260.0, 1250.0),
            ("luong_chau_banner_han", ccx + 260.0, 1250.0),
            ("luong_chau_saddles", 3150.0, 1950.0),
            ("luong_chau_trough", 3950.0, 1950.0),
            ("weapon_rack", 3380.0, 2000.0),
            ("fire", ccx, 2050.0),
            // trại Khương: lều tròn, yên ngựa ở mép bắc bãi
            ("luong_chau_yurt", 850.0, 2240.0),
            ("luong_chau_yurt", 1250.0, 2250.0),
            ("luong_chau_yurt", 1850.0, 2700.0),
            ("luong_chau_yurt", 2900.0, 2830.0),
            ("luong_chau_saddles", 2150.0, 2740.0),
            ("luong_chau_yurt", 4150.0, 2800.0),
            // thành Hán Dương
            ("house_1", 800.0, 900.0),
            ("house_2", 1700.0, 900.0),
            ("house_3", 800.0, 1350.0),
            ("market_stall", 1650.0, 1350.0),
            ("well", 1450.0, 1150.0),
            ("flag_han", hx - 120.0, 720.0),
            ("flag_han", hx + 120.0, 720.0),
        ],
    );
    for g in gates {
        s.furniture.push(g);
    }
    let mut m = s.finish();
    clear_wall_band(&mut m, &LC_CITY, &["gate"]);
    m.build_nav(&[]);
    fix_reach(&mut m, &[]);
    m
}

// ====================================================================== Dịch Kinh (E của Đồi Bắc) + bến Giới Kiều

const DK_FORT: Rect = [800.0, 700.0, 2000.0, 1500.0];
const DK_RIVER_BRIDGE_Y: f32 = 2300.0;

fn dich_kinh() -> MapDef {
    let mut s = Spec::new("dich_kinh", "Dịch Kinh", 188_0803, (2, 0));
    s.region = 1;
    s.wall_skin = "dich_kinh";
    s.spawn = arrival(Edge::West);
    s.safe = [DK_FORT[0] + 60.0, DK_FORT[1] + 60.0, DK_FORT[2] - 120.0, DK_FORT[3] - 120.0];
    let fx = DK_FORT[0] + DK_FORT[2] / 2.0;
    let fb = DK_FORT[1] + DK_FORT[3];
    let gioi_kieu = blob(3950.0, 2450.0, 900.0, 600.0, 821, 0.15);
    s.zones = vec![
        zone_rect("Đất U Châu", "dich_kinh", [0.0, 0.0, W, H]),
        zone_blob("Giới Kiều", "baima", gioi_kieu.clone()),
        zone_rect("Thành Dịch Kinh", "dich_kinh", DK_FORT),
    ];
    let (mut walls, gates) = city(DK_FORT, false, true, false, false);
    // ải Thạch Môn: hai vách đá ở rìa bắc, lối hẹp giữa
    walls.extend([([2500.0, 430.0, 650.0, 70.0], "cliff"), ([3470.0, 430.0, 480.0, 70.0], "cliff")]);
    walls.extend([([600.0, 3000.0, 120.0, 80.0], "rock"), ([2300.0, 3250.0, 120.0, 90.0], "rock")]);
    s.walls = walls;
    s.water = vec![road("river", 200.0, &[(4050.0, 0.0), (3990.0, 900.0), (3960.0, 1800.0), (3940.0, 2600.0), (3900.0, 3600.0)])];
    s.bridge(0, DK_RIVER_BRIDGE_Y, 190.0);
    s.roads = vec![
        main_road(&[(0.0, 1800.0), (600.0, 1800.0), (620.0, 2450.0), (fx, 2450.0), (fx, fb)]),
        road("street", W_BRANCH, &[(fx, fb), (fx, 1150.0)]),
        branch(&[(fx, 2450.0), (2800.0, 2480.0), (3350.0, DK_RIVER_BRIDGE_Y), (4600.0, DK_RIVER_BRIDGE_Y), (4650.0, 1200.0)]),
        trail(&[(2800.0, 2480.0), (2950.0, 1500.0), (3310.0, 800.0), (3310.0, 300.0)]),
        trail(&[(620.0, 2450.0), (900.0, 3050.0), (2900.0, 3150.0)]),
    ];
    s.portals = vec![portal(Edge::West, "doi_bac", "Đồi Bắc")];
    s.spawns = vec![
        sp("hac_son_tac", 2900.0, 3150.0, 270.0, 7),
        sp("bach_ba_tac", 1250.0, 3000.0, 270.0, 7),
        sp("hac_son_tac", 4450.0, 900.0, 260.0, 6),
        sp("bach_ba_tac", 3300.0, 1450.0, 240.0, 6),
        sp("hac_son_tac", 4450.0, 3200.0, 240.0, 6),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("quang_sat", all, 8, None), ("cay", all, 6, None), ("thao_duoc", all, 6, None)];
    s.scatter = vec![
        ("dich_kinh_pine", all, 40, 110.0, None),
        ("dich_kinh_rock", all, 30, 50.0, None),
        ("ye_snow_rock", all, 12, 50.0, None),
        ("reeds", bbox(&gioi_kieu), 16, 30.0, Some(gioi_kieu)),
    ];
    put(
        &mut s,
        &[
            // trong thành: phủ châu mục, chuồng ngựa trắng, kho lương
            ("hanzhong_yamen", fx, 1050.0),
            ("dich_kinh_stable", 2350.0, 1250.0),
            ("luofeng_white_horse", 2250.0, 1420.0),
            ("dich_kinh_granary", 1200.0, 1200.0),
            ("dich_kinh_tent", 1150.0, 1750.0),
            ("dich_kinh_tent", 2450.0, 1800.0),
            ("dich_kinh_weapon_rack", 1500.0, 1850.0),
            ("dich_kinh_campfire", 2100.0, 1900.0),
            ("banner_cong_ton", fx - 160.0, 2080.0),
            ("banner_cong_ton", fx + 160.0, 2080.0),
            ("beacon_dich_kinh", 2600.0, 900.0),
            ("dich_kinh_banner", 1000.0, 900.0),
            // ải Thạch Môn
            ("dich_kinh_thach_mon", 3310.0, 500.0),
            // Giới Kiều: doanh Công Tôn Toản bờ tây (soái kỳ Bạch Mã), lầu tên + khiên Viên Thiệu bờ đông
            ("gioi_kieu_cau", 3950.0, DK_RIVER_BRIDGE_Y + 110.0),
            ("gioi_kieu_co_bach_ma", 3330.0, 2150.0),
            ("dich_kinh_tent", 3050.0, 2080.0),
            ("dich_kinh_tent", 3300.0, 2720.0),
            ("banner_cong_ton", 3600.0, 2160.0),
            ("hien_son_vach", 3420.0, 2900.0),
            ("dich_kinh_rock", 3640.0, 2620.0),
            ("gioi_kieu_lau", 4400.0, 2120.0),
            ("gioi_kieu_khien_ten", 4250.0, 2520.0),
            ("gioi_kieu_khien_ten", 4420.0, 2560.0),
            ("gioi_kieu_khien_ten", 4590.0, 2520.0),
            ("banner_vien", 4200.0, 2100.0),
            ("banner_vien", 4620.0, 2100.0),
        ],
    );
    for g in gates {
        s.furniture.push(g);
    }
    let mut m = s.finish();
    clear_wall_band(&mut m, &DK_FORT, &["gate", "dich_kinh_banner", "beacon_dich_kinh"]);
    m.build_nav(&[]);
    fix_reach(&mut m, &[]);
    m
}

// ====================================================================== Trường Sa (S của Lạc Dương Cháy)

const TS_CITY: Rect = [900.0, 1300.0, 2200.0, 1600.0];

fn truong_sa() -> MapDef {
    let mut s = Spec::new("truong_sa", "Trường Sa", 187_0804, (1, 3));
    s.region = 3;
    s.wall_skin = "truong_sa";
    s.spawn = arrival(Edge::North);
    let cx = TS_CITY[0] + TS_CITY[2] / 2.0;
    s.safe = [cx - 550.0, 1500.0, 1100.0, 750.0];
    let tea = blob(3950.0, 1450.0, 650.0, 520.0, 831, 0.18);
    let rebels = blob(3900.0, 3050.0, 750.0, 420.0, 832, 0.2);
    s.zones = vec![
        zone_rect("Đất Trường Sa", "truong_sa", [0.0, 0.0, W, H]),
        zone_blob("Đồi chè", "forest", tea.clone()),
        zone_blob("Trại Khu Tinh", "camp", rebels.clone()),
        zone_rect("Thành Trường Sa", "town", TS_CITY),
    ];
    let (mut walls, gates) = city(TS_CITY, true, false, false, false);
    walls.extend([([300.0, 500.0, 120.0, 90.0], "rock"), ([4500.0, 2300.0, 110.0, 90.0], "rock")]);
    s.walls = walls;
    s.water = vec![road("river", 180.0, &[(0.0, 3300.0), (1000.0, 3250.0), (2000.0, 3380.0), (2700.0, 3600.0)])];
    s.roads = vec![
        main_road(&[(2400.0, 0.0), (2400.0, 700.0), (2200.0, 1000.0), (cx, 1150.0), (cx, TS_CITY[1])]),
        road("street", W_BRANCH, &[(cx, TS_CITY[1]), (cx, 2000.0)]),
        road("street", W_BRANCH, &[(1200.0, 2450.0), (2800.0, 2450.0)]),
        road("street", W_BRANCH, &[(cx, 2000.0), (cx, 2450.0)]),
        branch(&[(2400.0, 700.0), (3300.0, 1050.0), (3450.0, 2250.0), (3800.0, 2800.0)]),
        trail(&[(3300.0, 1050.0), (3700.0, 1150.0), (4000.0, 1250.0)]),
        trail(&[(cx, 1150.0), (800.0, 1050.0), (500.0, 700.0)]),
    ];
    s.portals = vec![portal(Edge::North, "lac_duong_chay", "Lạc Dương Cháy")];
    s.spawns = vec![
        sp("hac_son_tac", 3700.0, 3050.0, 280.0, 8),
        sp("hac_son_tac", 4350.0, 2950.0, 240.0, 6),
        sp("bach_ba_tac", 2900.0, 3150.0, 240.0, 6),
        sp("bach_ba_tac", 650.0, 750.0, 250.0, 6),
        sp("hac_son_tac", 600.0, 3000.0, 240.0, 6),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", bbox(&tea), 6, Some(tea.clone())), ("cay", all, 8, None), ("quang_sat", all, 4, None)];
    let inside = [TS_CITY[0] + 120.0, TS_CITY[1] + 120.0, TS_CITY[2] - 240.0, TS_CITY[3] - 240.0];
    s.scatter = vec![
        ("truong_sa_tea_bushes", bbox(&tea), 34, 40.0, Some(tea.clone())),
        ("truong_sa_camphor", all, 22, 110.0, None),
        ("truong_sa_bamboo", all, 26, 90.0, None),
        ("truong_sa_mossy_rock", all, 24, 50.0, None),
        ("bush", all, 25, 40.0, None),
        ("truong_sa_house", inside, 6, 170.0, None),
        ("rebel_hut_placeholder", rebels.iter().fold([W, H, 0.0, 0.0], |a, _| a), 0, 0.0, None),
    ];
    put(
        &mut s,
        &[
            ("truong_sa_phu_thai_thu", cx, 1900.0),
            ("truong_sa_gieng", cx + 380.0, 2150.0),
            ("watchtower_truong_sa", TS_CITY[0] + 250.0, 1600.0),
            ("watchtower_truong_sa", TS_CITY[0] + TS_CITY[2] - 250.0, 1600.0),
            ("banner_ton", cx - 250.0, 1980.0),
            ("banner_ton", cx + 250.0, 1980.0),
            ("market_stall", 1500.0, 2650.0),
            ("market_stall", 1650.0, 2650.0),
            ("truong_sa_tea_baskets", 3500.0, 1700.0),
            ("truong_sa_tea_baskets", 3600.0, 1760.0),
            // làng dưới đồi chè
            ("truong_sa_house", 3250.0, 2150.0),
            ("truong_sa_house", 3700.0, 2250.0),
            ("well", 3480.0, 2380.0),
            // trại Khu Tinh
            ("truong_sa_rebel_hut", 3450.0, 2780.0),
            ("truong_sa_rebel_hut", 3950.0, 2700.0),
            ("truong_sa_rebel_hut", 4350.0, 2680.0),
            ("fire", 3750.0, 3080.0),
            ("flag", 4050.0, 2750.0),
        ],
    );
    for g in gates {
        s.furniture.push(g);
    }
    let mut m = s.finish();
    clear_wall_band(&mut m, &TS_CITY, &["gate", "watchtower_truong_sa"]);
    m.build_nav(&[]);
    fix_reach(&mut m, &[]);
    m
}

// ====================================================================== Trường An (W của Hổ Lao Quan)

const TA_CITY: Rect = [500.0, 400.0, 3400.0, 2600.0];

fn truong_an() -> MapDef {
    let mut s = Spec::new("truong_an", "Trường An", 192_0805, (-1, 1));
    s.region = 3;
    s.wall_skin = "truong_an";
    s.spawn = arrival(Edge::East);
    let (cx, cy) = (TA_CITY[0] + TA_CITY[2] / 2.0, TA_CITY[1] + TA_CITY[3] / 2.0);
    let bottom = TA_CITY[1] + TA_CITY[3];
    // phủ Tư đồ (Vương Doãn) — khu an toàn trong thành
    let phu = [700.0, 1900.0, 1000.0, 800.0];
    s.safe = phu;
    s.zones = vec![
        zone_rect("Ngoại thành Trường An", "dingjun", [0.0, 0.0, W, H]),
        zone_rect("Thành Trường An", "truong_an", TA_CITY),
        zone_rect("Phủ Tư đồ", "town", phu),
    ];
    let (mut walls, gates) = city(TA_CITY, false, true, true, true);
    walls.extend([([4400.0, 600.0, 120.0, 90.0], "rock"), ([4200.0, 3000.0, 120.0, 80.0], "rock")]);
    s.walls = walls;
    s.water = vec![road("river", 220.0, &[(0.0, 3330.0), (1500.0, 3420.0), (3000.0, 3380.0), (4800.0, 3460.0)])];
    s.roads = vec![
        road("street", W_MAIN, &[(TA_CITY[0], cy), (TA_CITY[0] + TA_CITY[2], cy)]),
        road("street", W_MAIN, &[(cx, bottom), (cx, 1250.0)]),
        main_road(&[(TA_CITY[0] + TA_CITY[2], cy), (4300.0, 1760.0), (4800.0, 1800.0)]),
        main_road(&[(TA_CITY[0], cy), (200.0, cy), (150.0, 2600.0)]),
        branch(&[(cx, bottom), (cx, 3150.0), (3500.0, 3150.0), (4400.0, 2400.0), (4300.0, 1760.0)]),
        trail(&[(4300.0, 1760.0), (4350.0, 900.0)]),
    ];
    s.portals = vec![portal(Edge::East, "ho_lao_quan", "Hổ Lao Quan")];
    s.spawns = vec![
        sp("loan_binh_truong_an", 3100.0, 2550.0, 260.0, 7),
        sp("loan_binh_truong_an", 2900.0, 1150.0, 240.0, 6),
        sp("thiet_ve_dong_gia", 1400.0, 1150.0, 240.0, 6),
        sp("tay_luong_ky", 4350.0, 900.0, 260.0, 7),
        sp("loan_binh_truong_an", 2900.0, 3150.0, 240.0, 6),
        sp("tay_luong_ky", 1000.0, 3150.0, 240.0, 6),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", [3950.0, 0.0, 850.0, H], 6, None), ("quang_dong", all, 4, None)];
    let inside = [TA_CITY[0] + 120.0, TA_CITY[1] + 120.0, TA_CITY[2] - 240.0, TA_CITY[3] - 240.0];
    s.scatter = vec![
        ("truong_an_willow", inside, 16, 110.0, None),
        ("truong_an_willow", [3950.0, 0.0, 850.0, H], 8, 110.0, None),
        ("dingjun_pine", [3950.0, 0.0, 850.0, H], 12, 100.0, None),
        ("reeds", [0.0, 3150.0, W, 450.0], 40, 30.0, None),
        ("rock", all, 20, 40.0, None),
    ];
    let mut f: Vec<(&str, f32, f32)> = vec![
        // cung Vị Ương phía bắc: điện chính, tường cung có cửa Bắc dịch giữa (cx), sư tử đá, đỉnh đồng
        ("truong_an_palace_hall", cx, 860.0),
        ("truong_an_stone_lions", cx - 160.0, 1260.0),
        ("truong_an_stone_lions", cx + 160.0, 1260.0),
        ("truong_an_ding", cx - 420.0, 1050.0),
        ("truong_an_ding", cx + 420.0, 1050.0),
        ("truong_an_que_pillars", cx - 260.0, 1000.0),
        ("truong_an_que_pillars", cx + 260.0, 1000.0),
        // phủ Tư đồ: lầu, ao sen
        ("truong_an_pavilion", 1000.0, 2250.0),
        ("truong_an_lotus_pond", 1400.0, 2450.0),
        ("house_2", 1450.0, 2100.0),
        // chợ Trường An
        ("truong_an_market_stall", 2700.0, 2150.0),
        ("truong_an_market_stall", 3000.0, 2150.0),
        ("truong_an_market_stall", 3300.0, 2150.0),
        ("truong_an_weapon_rack", 3500.0, 1550.0),
        ("watchtower_truong_an", TA_CITY[0] + 250.0, 700.0),
        ("watchtower_truong_an", TA_CITY[0] + TA_CITY[2] - 250.0, 700.0),
        ("banner_vien", 3600.0, 2700.0),
        ("house_1", 1000.0, 1450.0),
        ("house_3", 3400.0, 1300.0),
    ];
    // tường cung (prop có va chạm) từ x 1300 → 3100, chừa cửa Bắc dịch 400 px ở giữa
    let mut x = 1300.0;
    while x < 3100.0 {
        if (x - cx).abs() > 300.0 {
            f.push(("truong_an_palace_wall", x, 1280.0));
        }
        x += 380.0;
    }
    put(&mut s, &f);
    for g in gates {
        s.furniture.push(g);
    }
    let mut m = s.finish();
    clear_wall_band(&mut m, &TA_CITY, &["gate", "gate_side", "watchtower_truong_an"]);
    m.build_nav(&[]);
    fix_reach(&mut m, &[]);
    m
}

pub fn maps() -> Vec<MapDef> {
    vec![uyen_thanh(), luong_chau(), dich_kinh(), truong_sa(), truong_an()]
}
