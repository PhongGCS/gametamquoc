//! Map Sử Ký đợt 4 (228–238). Cổng thành dùng bộ ảnh không chữ.
//!
//! ```text
//!  Vùng 7:  [ky_son] ─(N)─ [nhai_dinh]                          núi trọc, giếng nước
//!           [han_trung] ─(W)─ [am_binh]                        đường núi hoang, vực
//!           [dinh_quan_son] ─(N)─ [tran_thuong] ─(E)─ [ngu_truong_nguyen] ─(S)─ [thuong_phuong_coc]
//!  Vùng 4:  [hop_phi] ─(W)─ [thach_dinh]                       rừng phục binh
//!  Vùng 1:  [dich_kinh] ─(E)─ [tuong_binh] ─(E)─ [cao_cau_ly]   Liêu Đông tuyết, Hoàn Đô núi đá
//! ```

use super::v8::{city, put};
use super::v9::done;
use super::*;

fn gates(s: &mut Spec, g: Vec<(String, f32, f32)>) {
    for x in g {
        s.furniture.push(x);
    }
}

// ====================================================================== Nhai Đình (N của Kỳ Sơn)

fn nhai_dinh() -> MapDef {
    let mut s = Spec::new("nhai_dinh", "Nhai Đình", 228_1201, (0, -1));
    s.region = 7;
    s.spawn = arrival(Edge::South);
    // núi trọc giữa map (Mã Tắc đóng trên đỉnh), nguồn nước ở chân núi phía tây
    let hill = blob(2700.0, 1300.0, 1000.0, 650.0, 1201, 0.15);
    s.zones = vec![zone_rect("Nhai Đình", "dingjun", [0.0, 0.0, W, H]), zone_blob("Núi trọc", "hill", hill.clone())];
    s.water = vec![road("river", 140.0, &[(0.0, 2300.0), (900.0, 2200.0), (1500.0, 1700.0), (1600.0, 1100.0)])];
    s.walls = vec![([3900.0, 2700.0, 120.0, 90.0], "rock"), ([600.0, 600.0, 120.0, 90.0], "rock")];
    s.roads = vec![
        main_road(&[(2400.0, 3600.0), (2400.0, 2600.0), (2700.0, 1900.0), (2700.0, 1100.0)]),
        branch(&[(2400.0, 2600.0), (1200.0, 2600.0)]),
        trail(&[(2700.0, 1900.0), (4000.0, 1700.0)]),
        trail(&[(2700.0, 1100.0), (3900.0, 600.0)]),
    ];
    s.portals = vec![portal(Edge::South, "ky_son", "Kỳ Sơn")];
    s.spawns = vec![
        sp("thuc_lien_no", 3900.0, 600.0, 240.0, 9),
        sp("nguy_thuong_binh", 4000.0, 1700.0, 260.0, 9),
        sp("thuc_lien_no", 1100.0, 900.0, 240.0, 9),
        sp("nguy_trong_ky", 4100.0, 3000.0, 240.0, 8),
        sp("khuong_ky", 700.0, 3100.0, 240.0, 7),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("quang_sat", all, 8, None), ("thao_duoc", [0.0, 1000.0, 1800.0, 1600.0], 6, None)];
    s.scatter = vec![
        ("dingjun_rock", all, 40, 50.0, None),
        ("baima_dry_grass", all, 30, 30.0, None),
        ("dingjun_boulders", bbox(&hill), 8, 120.0, Some(hill)),
        ("dingjun_pine", [0.0, 0.0, 1500.0, H], 10, 100.0, None),
    ];
    put(&mut s, &[("dingjun_tent", 2550.0, 1000.0), ("dingjun_tent", 2900.0, 1050.0), ("banner_luu", 2700.0, 900.0), ("well", 1300.0, 2450.0)]);
    done(s, None, &[])
}

// ====================================================================== Thạch Đình (W của Hợp Phì)

fn thach_dinh() -> MapDef {
    let mut s = Spec::new("thach_dinh", "Thạch Đình", 228_1202, (0, 3));
    s.region = 4;
    s.spawn = arrival(Edge::East);
    // rừng phục binh: đường độc đạo giữa hai dải rừng rậm
    let wood_n = blob(2200.0, 900.0, 1700.0, 600.0, 1202, 0.2);
    let wood_s = blob(2200.0, 2800.0, 1700.0, 600.0, 1212, 0.2);
    s.zones = vec![zone_rect("Thạch Đình", "forest", [0.0, 0.0, W, H])];
    s.walls = vec![([700.0, 1500.0, 120.0, 90.0], "rock"), ([3600.0, 2200.0, 120.0, 90.0], "rock")];
    s.roads = vec![
        main_road(&[(4800.0, 1800.0), (3000.0, 1850.0), (1500.0, 1800.0), (600.0, 1900.0)]),
        trail(&[(3000.0, 1850.0), (3300.0, 600.0)]),
        trail(&[(1500.0, 1800.0), (1200.0, 3100.0)]),
    ];
    s.portals = vec![portal(Edge::East, "hop_phi", "Hợp Phì")];
    s.spawns = vec![
        sp("nguy_thuong_binh", 1200.0, 3100.0, 260.0, 9),
        sp("nguy_thuong_binh", 3300.0, 600.0, 260.0, 9),
        sp("nguy_trong_ky", 700.0, 700.0, 240.0, 8),
        sp("nguy_no_thu", 600.0, 2700.0, 240.0, 8),
        sp("nguy_thuong_binh", 2400.0, 3300.0, 220.0, 7),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("cay", all, 12, None), ("thao_duoc", all, 8, None)];
    s.scatter = vec![
        ("tree", bbox(&wood_n), 45, 90.0, Some(wood_n)),
        ("tree", bbox(&wood_s), 45, 90.0, Some(wood_s)),
        ("changban_willow", all, 14, 110.0, None),
        ("bush", all, 40, 40.0, None),
    ];
    put(&mut s, &[("banner_tao", 1500.0, 1650.0), ("supply_cart", 1700.0, 2000.0), ("banner_ton", 3300.0, 1700.0)]);
    done(s, None, &[])
}

// ====================================================================== Trần Thương (N của Định Quân Sơn)

const TR_CITY: Rect = [1500.0, 700.0, 1800.0, 1300.0];

fn tran_thuong() -> MapDef {
    let mut s = Spec::new("tran_thuong", "Thành Trần Thương", 228_1203, (1, -1));
    s.region = 7;
    s.wall_skin = "truong_an";
    s.spawn = arrival(Edge::South);
    let (cx, _cy) = (TR_CITY[0] + TR_CITY[2] / 2.0, TR_CITY[1] + TR_CITY[3] / 2.0);
    s.zones = vec![zone_rect("Đất Trần Thương", "dingjun", [0.0, 0.0, W, H]), zone_rect("Trần Thương", "town", TR_CITY)];
    let (walls, g) = city(TR_CITY, false, true, false, false);
    s.walls = walls;
    s.roads = vec![
        main_road(&[(2400.0, 3600.0), (2400.0, 2600.0), (cx, TR_CITY[1] + TR_CITY[3])]),
        road("street", W_BRANCH, &[(cx, TR_CITY[1] + TR_CITY[3]), (cx, 1100.0)]),
        branch(&[(2400.0, 2600.0), (4800.0, 1800.0)]),
        trail(&[(2400.0, 2600.0), (800.0, 2700.0), (700.0, 900.0)]),
        trail(&[(3800.0, 2150.0), (4000.0, 700.0)]),
    ];
    s.portals = vec![portal(Edge::South, "dinh_quan_son", "Định Quân Sơn"), sk_portal(Edge::East, "ngu_truong_nguyen", "Ngũ Trượng Nguyên", 236)];
    s.spawns = vec![
        sp("nguy_trong_ky", 4000.0, 700.0, 260.0, 9),
        sp("soi_tuyet", 700.0, 900.0, 260.0, 9),
        sp("nguy_trong_ky", 900.0, 2900.0, 240.0, 8),
        sp("soi_tuyet", 3900.0, 3200.0, 240.0, 8),
        sp("nguy_no_thu", 1000.0, 1900.0, 220.0, 7),
    ];
    let all = [0.0, 0.0, W, H];
    let inside = [TR_CITY[0] + 120.0, TR_CITY[1] + 120.0, TR_CITY[2] - 240.0, TR_CITY[3] - 240.0];
    s.nodes = vec![("quang_sat", all, 8, None), ("cay", all, 6, None)];
    s.scatter = vec![("dingjun_pine", all, 30, 100.0, None), ("dingjun_rock", all, 30, 50.0, None), ("ye_house", inside, 5, 180.0, None)];
    // quân Thục vây ở phía nam thành: thang mây, xe phá thành, máy bắn đá
    put(
        &mut s,
        &[
            ("hanzhong_yamen", cx, 1000.0),
            ("banner_tao", cx - 200.0, 1100.0),
            ("thang_cong_thanh", 1700.0, 2300.0),
            ("xe_pha_thanh", 2900.0, 2350.0),
            ("guandu_catapult", 3200.0, 2700.0),
            ("banner_luu", 3000.0, 2900.0),
            ("dingjun_tent", 1500.0, 3100.0),
        ],
    );
    gates(&mut s, g);
    done(s, Some(TR_CITY), &["gate", "gate_side"])
}

// ====================================================================== Âm Bình (W của Hán Trung)

fn am_binh() -> MapDef {
    let mut s = Spec::new("am_binh", "Đường Âm Bình", 229_1204, (-1, 1));
    s.region = 7;
    s.spawn = arrival(Edge::East);
    s.zones = vec![zone_rect("Âm Bình", "hulao", [0.0, 0.0, W, H])];
    // vực sâu chắn ngang giữa map, cầu Âm Bình (Kiều Đầu) bắc qua
    s.water = vec![road("river", 260.0, &[(0.0, 1500.0), (1600.0, 1400.0), (3200.0, 1550.0), (4800.0, 1450.0)])];
    s.bridges.push([2230.0, 1250.0, 340.0, 480.0]);
    s.walls = vec![([900.0, 2600.0, 120.0, 90.0], "rock"), ([3900.0, 700.0, 120.0, 90.0], "rock")];
    s.roads = vec![
        main_road(&[(4800.0, 1800.0), (3300.0, 2100.0), (2400.0, 2000.0), (2400.0, 700.0), (1200.0, 600.0)]),
        branch(&[(2400.0, 2000.0), (2400.0, 3600.0)]),
        trail(&[(3300.0, 2100.0), (3800.0, 3000.0)]),
        trail(&[(2400.0, 2800.0), (900.0, 3100.0)]),
        trail(&[(2400.0, 700.0), (3800.0, 400.0)]),
    ];
    s.portals = vec![portal(Edge::East, "han_trung", "Hán Trung"), sk_portal(Edge::South, "mien_truc", "Miên Trúc", 271)];
    s.spawns = vec![
        sp("nguy_thuong_binh", 1200.0, 600.0, 260.0, 9),
        sp("khuong_ky", 3800.0, 400.0, 260.0, 9),
        sp("nguy_trong_ky", 800.0, 2200.0, 240.0, 8),
        sp("vuon_nui", 3800.0, 3000.0, 260.0, 9),
        sp("vuon_nui", 900.0, 3100.0, 240.0, 8),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("quang_sat", all, 10, None), ("cay", all, 6, None), ("huyen_thiet", [150.0, 150.0, 4500.0, 1000.0], 2, None)];
    s.scatter = vec![("hulao_cliff", all, 14, 140.0, None), ("dingjun_rock", all, 40, 50.0, None), ("dingjun_pine", all, 20, 100.0, None), ("baima_dry_grass", all, 25, 30.0, None)];
    put(&mut s, &[("banner_luu", 2600.0, 2100.0), ("stele", 2200.0, 1850.0)]);
    done(s, None, &[])
}

// ====================================================================== Ngũ Trượng Nguyên (E của Trần Thương)

fn ngu_truong_nguyen() -> MapDef {
    let mut s = Spec::new("ngu_truong_nguyen", "Ngũ Trượng Nguyên", 234_1205, (2, -1));
    s.region = 7;
    s.spawn = arrival(Edge::West);
    let wheat = blob(1300.0, 2900.0, 900.0, 450.0, 1205, 0.15);
    // cao nguyên: doanh Thục trên gò (tây bắc), doanh Ngụy bên kia sông Vị (đông)
    let shu = [700.0, 500.0, 1600.0, 1000.0];
    s.zones = vec![zone_rect("Ngũ Trượng Nguyên", "dingjun", [0.0, 0.0, W, H]), zone_rect("Doanh Thục", "han_camp", shu), zone_blob("Ruộng lúa mạch", "rice_field", wheat.clone())];
    s.water = vec![road("river", 300.0, &[(3500.0, 0.0), (3400.0, 1200.0), (3550.0, 2400.0), (3450.0, 3600.0)])];
    s.bridges.push([3270.0, 1650.0, 440.0, 300.0]);
    s.walls = vec![([2900.0, 2300.0, 120.0, 90.0], "rock")];
    s.roads = vec![
        main_road(&[(0.0, 1800.0), (1500.0, 1800.0), (1500.0, 1500.0)]),
        branch(&[(1500.0, 1800.0), (4300.0, 1800.0), (4300.0, 900.0)]),
        branch(&[(2400.0, 1800.0), (2400.0, 3600.0)]),
        trail(&[(1500.0, 1800.0), (1300.0, 2900.0)]),
        trail(&[(4300.0, 1800.0), (4200.0, 3100.0)]),
    ];
    s.portals = vec![portal(Edge::West, "tran_thuong", "Trần Thương"), sk_portal(Edge::South, "thuong_phuong_coc", "Thượng Phương Cốc", 238)];
    s.spawns = vec![
        sp("lon_rung", 900.0, 3200.0, 260.0, 9),
        sp("lon_rung", 2900.0, 2900.0, 240.0, 8),
        sp("nguy_trong_ky", 4200.0, 3100.0, 260.0, 9),
        sp("nguy_thuong_binh", 2800.0, 600.0, 240.0, 8),
        sp("nguy_no_thu", 4300.0, 500.0, 220.0, 7),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("thao_duoc", all, 10, None), ("cay", all, 6, None)];
    s.scatter = vec![
        ("dingjun_rock", all, 30, 50.0, None),
        ("baima_dry_grass", all, 30, 30.0, None),
        ("rice_bund", bbox(&wheat), 12, 60.0, Some(wheat.clone())),
        ("xinye_haystack", bbox(&wheat), 5, 90.0, Some(wheat)),
    ];
    put(
        &mut s,
        &[
            ("command_tent", 1500.0, 900.0),
            ("dingjun_tent", 1000.0, 1100.0),
            ("dingjun_tent", 2000.0, 1100.0),
            ("banner_luu", 1300.0, 750.0),
            ("banner_luu", 1700.0, 750.0),
            ("lantern", 1350.0, 1150.0),
            ("lantern", 1650.0, 1150.0),
            ("dingjun_rampart", 4000.0, 1300.0),
            ("banner_tao", 4300.0, 1400.0),
            ("dingjun_tent", 4500.0, 2300.0),
        ],
    );
    done(s, None, &[])
}

// ====================================================================== Thượng Phương Cốc (S của Ngũ Trượng Nguyên)

fn thuong_phuong_coc() -> MapDef {
    let mut s = Spec::new("thuong_phuong_coc", "Thượng Phương Cốc", 234_1206, (2, 0));
    s.region = 7;
    s.spawn = arrival(Edge::North);
    s.zones = vec![zone_rect("Thượng Phương Cốc", "bowang", [0.0, 0.0, W, H])];
    // hẻm hồ lô: hai vách đá, miệng hẹp phía bắc, lòng cốc rộng
    let mut walls: Vec<(Rect, &'static str)> = vec![];
    for (x, y0, y1) in [(1500.0f32, 300.0f32, 1500.0f32), (3300.0, 300.0, 1500.0), (900.0, 1800.0, 3300.0), (3900.0, 1800.0, 3300.0)] {
        let mut y = y0;
        while y < y1 {
            walls.push(([x - 60.0, y, 120.0, 90.0], "rock"));
            y += 90.0;
        }
    }
    s.walls = walls;
    s.roads = vec![
        main_road(&[(2400.0, 0.0), (2400.0, 1600.0), (2400.0, 2900.0)]),
        trail(&[(2400.0, 2200.0), (1500.0, 2700.0)]),
        trail(&[(2400.0, 2200.0), (3300.0, 2700.0)]),
        trail(&[(2400.0, 600.0), (700.0, 600.0)]),
    ];
    s.portals = vec![portal(Edge::North, "ngu_truong_nguyen", "Ngũ Trượng Nguyên")];
    s.spawns = vec![
        sp("nguy_trong_ky", 2400.0, 2700.0, 260.0, 9),
        sp("soi_xam", 700.0, 600.0, 240.0, 9),
        sp("soi_xam", 4200.0, 1200.0, 240.0, 8),
        sp("nguy_trong_ky", 1700.0, 2900.0, 220.0, 8),
        sp("nguy_thuong_binh", 3100.0, 2900.0, 220.0, 8),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("cay", all, 10, None), ("thao_duoc", all, 6, None)];
    s.scatter = vec![("bowang_rocks", all, 30, 80.0, None), ("bowang_tree_burnt", all, 14, 100.0, None), ("baima_dry_grass", all, 30, 30.0, None)];
    // củi khô và địa lôi chất trong cốc
    put(&mut s, &[("xinye_haystack", 2100.0, 1900.0), ("xinye_haystack", 2700.0, 1950.0), ("burnt_cart", 2250.0, 2500.0), ("smoke", 2550.0, 2350.0), ("banner_luu", 2400.0, 900.0)]);
    done(s, None, &[])
}

// ====================================================================== Tương Bình – Liêu Đông (E của Dịch Kinh)

const TB_CITY: Rect = [2300.0, 800.0, 2000.0, 1500.0];

fn tuong_binh() -> MapDef {
    let mut s = Spec::new("tuong_binh", "Tương Bình – Liêu Đông", 233_1207, (3, 0));
    s.region = 1;
    s.wall_skin = "dich_kinh";
    s.spawn = arrival(Edge::West);
    let (cx, cy) = (TB_CITY[0] + TB_CITY[2] / 2.0, TB_CITY[1] + TB_CITY[3] / 2.0);
    s.zones = vec![zone_rect("Liêu Đông", "ye_snow", [0.0, 0.0, W, H]), zone_rect("Tương Bình", "ye_snow", TB_CITY)];
    let (walls, g) = city(TB_CITY, false, true, true, false);
    s.walls = walls;
    // sông Liêu chảy dọc phía tây thành, sông Lương Thủy phía nam
    s.water = vec![road("river", 260.0, &[(1500.0, 0.0), (1450.0, 1200.0), (1550.0, 2500.0), (1500.0, 3600.0)])];
    s.bridges.push([1270.0, 1650.0, 460.0, 300.0]);
    s.roads = vec![
        main_road(&[(0.0, 1800.0), (TB_CITY[0], cy)]),
        road("street", W_MAIN, &[(TB_CITY[0], cy), (TB_CITY[0] + TB_CITY[2] - 300.0, cy)]),
        road("street", W_BRANCH, &[(cx, TB_CITY[1] + TB_CITY[3]), (cx, 1200.0)]),
        branch(&[(cx, TB_CITY[1] + TB_CITY[3]), (cx, 2900.0), (4800.0, 2900.0)]),
        trail(&[(700.0, 1800.0), (700.0, 3100.0)]),
        trail(&[(700.0, 1800.0), (700.0, 600.0)]),
        trail(&[(cx, 2900.0), (2000.0, 3300.0)]),
    ];
    s.portals = vec![portal(Edge::West, "dich_kinh", "Dịch Kinh"), sk_portal(Edge::East, "cao_cau_ly", "Cao Câu Ly", 233)];
    s.spawns = vec![
        sp("gau_tuyet", 700.0, 3100.0, 260.0, 9),
        sp("soi_tuyet", 700.0, 600.0, 260.0, 9),
        sp("tien_ti_ky", 4300.0, 3300.0, 260.0, 9),
        sp("ha_bac_kich_binh", 2200.0, 3300.0, 240.0, 8),
        sp("gau_tuyet", 4500.0, 500.0, 240.0, 8),
        sp("tien_ti_ky", 3500.0, 3300.0, 220.0, 7),
    ];
    let all = [0.0, 0.0, W, H];
    let inside = [TB_CITY[0] + 120.0, TB_CITY[1] + 120.0, TB_CITY[2] - 240.0, TB_CITY[3] - 240.0];
    s.nodes = vec![("quang_sat", all, 8, None), ("thao_duoc", all, 6, None)];
    s.scatter = vec![("ye_pine", all, 30, 110.0, None), ("ye_snow_rock", all, 40, 50.0, None), ("ye_house", inside, 8, 180.0, None)];
    put(&mut s, &[("hanzhong_yamen", cx, 1150.0), ("banner_cong_ton", cx - 220.0, 1250.0), ("banner_cong_ton", cx + 220.0, 1250.0), ("dich_kinh_granary", TB_CITY[0] + 400.0, 1250.0)]);
    gates(&mut s, g);
    done(s, Some(TB_CITY), &["gate", "gate_side"])
}

// ====================================================================== Hoàn Đô – Cao Câu Ly (E của Tương Bình)

const CC_CITY: Rect = [2600.0, 500.0, 1700.0, 1200.0];

fn cao_cau_ly() -> MapDef {
    let mut s = Spec::new("cao_cau_ly", "Hoàn Đô – Cao Câu Ly", 244_1208, (4, 0));
    s.region = 1;
    s.wall_skin = "dich_kinh";
    s.spawn = arrival(Edge::West);
    let (cx, _cy) = (CC_CITY[0] + CC_CITY[2] / 2.0, CC_CITY[1] + CC_CITY[3] / 2.0);
    s.zones = vec![zone_rect("Núi Cao Câu Ly", "ye_snow", [0.0, 0.0, W, H]), zone_rect("Hoàn Đô", "ye_snow", CC_CITY)];
    let (mut walls, g) = city(CC_CITY, false, true, false, false);
    // vách núi đá ngăn sườn tây nam, chừa đèo
    let main = [(0.0, 1800.0), (1500.0, 1900.0), (2400.0, 2300.0), (cx, 2300.0), (cx, CC_CITY[1] + CC_CITY[3])];
    walls.extend(cliff_band("cliff", 150.0, 2300.0, 2700.0, 30.0, 0.8, &[(1200.0, 340.0)]));
    s.walls = walls;
    s.roads = vec![
        main_road(&main),
        road("street", W_BRANCH, &[(cx, CC_CITY[1] + CC_CITY[3]), (cx, 900.0)]),
        trail(&[(1500.0, 1900.0), (1200.0, 3200.0)]),
        trail(&[(1500.0, 1900.0), (900.0, 700.0)]),
        trail(&[(cx, 2300.0), (4200.0, 3100.0)]),
    ];
    s.portals = vec![portal(Edge::West, "tuong_binh", "Tương Bình")];
    s.spawns = vec![
        sp("cao_cau_ly_binh", 4200.0, 3100.0, 260.0, 9),
        sp("cao_cau_ly_binh", 1900.0, 1000.0, 240.0, 8),
        sp("soi_tuyet", 900.0, 700.0, 260.0, 9),
        sp("soi_tuyet", 1200.0, 3200.0, 260.0, 9),
        sp("vi_cung", cx, 1000.0, 0.0, 1),
        sp("cao_cau_ly_binh", 3000.0, 3300.0, 220.0, 7),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![("quang_sat", all, 10, None), ("huyen_thiet", [150.0, 2800.0, 2000.0, 700.0], 2, None)];
    s.scatter = vec![("ye_pine", all, 35, 110.0, None), ("ye_snow_rock", all, 45, 50.0, None), ("dingjun_boulders", all, 8, 120.0, None)];
    put(&mut s, &[("stele", 1700.0, 2150.0), ("dich_kinh_tent", 2000.0, 2600.0), ("dich_kinh_campfire", 2200.0, 2650.0), ("banner_tao", 1850.0, 2500.0)]);
    gates(&mut s, g);
    done(s, Some(CC_CITY), &["gate", "gate_side"])
}

pub fn maps() -> Vec<MapDef> {
    vec![nhai_dinh(), thach_dinh(), tran_thuong(), am_binh(), ngu_truong_nguyen(), thuong_phuong_coc(), tuong_binh(), cao_cau_ly()]
}
