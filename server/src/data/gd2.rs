//! Nội dung giai đoạn 2 (docs/KICH_BAN_NHIEM_VU.md): quái / vật phẩm / NPC / nhiệm vụ của vùng 1 bổ sung và vùng 2.
//! Bản đồ vùng 2: mapgen/v2.rs. Chỉ số quái tính theo cấp (`mon`) để các vùng sau dùng chung một công thức.

use super::*;

/// EXP cần để lên cấp kế tiếp ở cấp `lv` (cùng công thức với `Data::exp_table`).
pub fn exp_need(lv: u32) -> u64 {
    (100.0 * (lv.max(1) as f64).powf(1.6)).round() as u64
}

/// Thưởng nhiệm vụ theo kiểu (KICH_BAN_NHIEM_VU §1): (EXP, vàng).
fn reward(kind: &str, lv: u32) -> (u64, u64) {
    let e = exp_need(lv) as f64;
    let l = lv as u64;
    match kind {
        "talk" => ((e * 0.15) as u64, l * 20),
        "elite" => ((e * 0.8) as u64, l * 60),
        "boss" => ((e * 1.5) as u64, l * 150),
        "repeat" => ((e * 0.15) as u64, l * 15),
        "side" => ((e * 0.25) as u64, l * 25),
        _ => ((e * 0.4) as u64, l * 40),
    }
}

#[derive(Clone, Copy, PartialEq)]
enum Rank {
    Normal,
    Elite,
    Boss,
}

/// Quái theo cấp: máu / công / thủ / EXP theo công thức chung, nhân hệ số theo bậc và kiểu.
#[allow(clippy::too_many_arguments)]
fn mon(id: &str, name: &str, lv: u32, rank: Rank, color: &str, speed: f32, ranged: &str, hp_mul: f32, atk_mul: f32, drops: Vec<DropDef>) -> MonDef {
    let l = lv as f32;
    let (hp_k, atk_k, def_k, exp_k, size, respawn) = match rank {
        Rank::Normal => (1.0, 1.0, 1.0, 1.0, 1.0, 15_000),
        Rank::Elite => (4.0, 1.3, 1.2, 5.0, 1.2, 120_000),
        Rank::Boss => (25.0, 1.6, 1.5, 40.0, 1.8, 300_000),
    };
    let ranged_k = if ranged.is_empty() { 1.0 } else { 0.8 };
    MonDef {
        id: id.into(),
        name: name.into(),
        lv,
        hp: (60.0 * l * (1.0 + l / 40.0) * hp_k * hp_mul).round(),
        atk: (4.6 * l * (1.0 + l / 60.0) * atk_k * atk_mul * ranged_k).round(),
        def: (1.8 * l * def_k).round(),
        exp: ((exp_need(lv) as f32 / 30.0) * exp_k * hp_mul.max(1.0)).round() as u64,
        aggro: if rank == Rank::Boss { 240.0 } else { 180.0 },
        speed,
        range: if ranged.is_empty() { if rank == Rank::Boss { 80.0 } else { 60.0 } } else { 280.0 },
        atk_cd: if ranged.is_empty() { 1400 } else { 1800 },
        respawn,
        boss: rank == Rank::Boss,
        color: color.into(),
        size,
        gold: ((lv as u64 * 3) * if rank == Rank::Normal { 1 } else { 10 }, (lv as u64 * 6) * if rank == Rank::Normal { 1 } else { 10 }),
        drops,
        elite: rank == Rank::Elite,
        proj: ranged.into(),
        skill_fx: String::new(),
        cast: String::new(),
        summon: String::new(),
        poison: false,
    }
}

fn dr(v: &[(&str, f32, u32, u32)]) -> Vec<DropDef> {
    v.iter().map(|(i, c, a, b)| DropDef { item: i.to_string(), chance: *c, min: *a, max: *b }).collect()
}

impl Data {
    pub(super) fn gd2_items(&mut self) {
        let z = St::default();
        self.item("mat_ran", "Mật Rắn", "quest", None, 1, 0, z, C_COMMON, "Mật rắn Đầm Lầy Cự Lộc, quân y dùng làm thuốc giải độc.");
        self.item("huyet_hac_ho", "Huyết Hắc Hổ", "quest", None, 1, 0, z, C_COMMON, "Máu hổ đen — tẩm vào tên và cờ để phá yêu thuật.");
        self.item("thuoc_giai_doc", "Thuốc Giải Độc", "consumable", None, 1, 60, z, C_GREEN, "Giải độc rắn đầm lầy, hồi 400 máu.");
        self.items.get_mut("thuoc_giai_doc").unwrap().heal_hp = 400.0;
        self.item("the_ho_tich", "Thẻ Hộ Tịch", "quest", None, 1, 0, z, C_COMMON, "Thẻ hộ tịch của dân Lạc Dương bị kỵ binh Tây Lương lùa đi.");
        self.item("manh_than_binh", "Mảnh Thần Binh", "material", None, 1, 5000, z, C_GOLD, "Mảnh binh khí huyền thoại rơi từ boss — dùng đúc thần binh (sắp có).");
        for p in 1..=6u32 {
            let name = ["", "Sơ Luyện", "Tinh Thiết", "Huyền Giáp", "Tinh Cương", "Long Văn", "Thiên Tướng"][p as usize];
            let color = [C_COMMON, C_COMMON, C_GREEN, C_BLUE, C_BLUE, C_PURPLE, C_GOLD][p as usize];
            self.item(&format!("ruong_p{p}"), &format!("Rương {name}"), "box", None, 1, 0, z, color,
                &format!("Mở ra 1 món trang bị phẩm {p} đúng hệ của bạn (cấp gần cấp bạn)."));
        }
    }

    pub(super) fn gd2_monsters(&mut self) {
        use Rank::*;
        let box1 = |c: f32| ("ruong_p1", c, 1u32, 1u32);
        let box2 = |c: f32| ("ruong_p2", c, 1u32, 1u32);
        let mons = vec![
            // ---- vùng 1 bổ sung
            mon("lon_rung", "Lợn Rừng", 2, Normal, "#6E4A2E", 150.0, "", 1.0, 1.0, dr(&[("da_thu", 0.6, 1, 2), ("binh_hp", 0.08, 1, 1)])),
            mon("gau_nau", "Gấu Nâu", 6, Normal, "#6B4A22", 110.0, "", 2.0, 1.1, dr(&[("da_thu", 0.8, 1, 3), ("binh_hp2", 0.08, 1, 1), ("da_cuong_hoa", 0.06, 1, 1)])),
            mon("son_tac_dau_muc", "Thủ Lĩnh Sơn Trại", 7, Elite, "#6E6A62", 125.0, "", 1.0, 1.0,
                dr(&[("da_cuong_hoa", 1.0, 1, 2), ("da_cuong_hoa_cao", 0.3, 1, 1), box1(0.3)])),
            mon("khan_vang_phu_thuy", "Phù Thủy Khăn Vàng", 9, Normal, "#E0B23A", 110.0, "fx_mon_bua_bay", 1.0, 1.0,
                dr(&[("khan_vang", 0.5, 1, 1), ("binh_mp", 0.1, 1, 1), ("da_cuong_hoa", 0.06, 1, 1)])),
            mon("khan_vang_ky_binh", "Kỵ Binh Khăn Vàng", 10, Elite, "#E0B23A", 165.0, "", 1.0, 1.0,
                dr(&[("khan_vang", 1.0, 2, 3), ("da_cuong_hoa_cao", 0.3, 1, 1), box1(0.3)])),
            // ---- vùng 2
            mon("tin_do_thai_binh", "Tín Đồ Thái Bình", 12, Normal, "#E0B23A", 115.0, "fx_mon_bua_bay", 0.9, 0.9,
                dr(&[("binh_hp2", 0.08, 1, 1), ("da_cuong_hoa", 0.06, 1, 1), ("thao_duoc", 0.15, 1, 1), box1(0.01)])),
            mon("luc_si_khan_vang", "Lực Sĩ Khăn Vàng", 15, Normal, "#C9873A", 105.0, "", 1.5, 1.2,
                dr(&[("khan_vang", 0.4, 1, 1), ("quang_sat", 0.2, 1, 2), ("da_cuong_hoa", 0.08, 1, 1), box1(0.015)])),
            mon("ran_dam_lay", "Rắn Đầm Lầy", 18, Normal, "#3B585C", 110.0, "", 1.0, 1.0,
                dr(&[("mat_ran", 0.5, 1, 1), ("da_thu", 0.4, 1, 1), ("thao_duoc", 0.2, 1, 1), box1(0.01)])),
            mon("cung_thu_khan_vang", "Cung Thủ Khăn Vàng", 20, Normal, "#E0B23A", 120.0, "fx_mon_mui_ten", 0.9, 1.0,
                dr(&[("khan_vang", 0.4, 1, 1), ("go", 0.2, 1, 2), ("da_cuong_hoa", 0.08, 1, 1), box1(0.015)])),
            mon("hac_ho", "Hắc Hổ", 22, Normal, "#2B2A30", 170.0, "", 1.1, 1.15,
                dr(&[("huyet_hac_ho", 0.5, 1, 1), ("da_thu", 0.6, 1, 2), ("da_cuong_hoa_cao", 0.02, 1, 1), box1(0.015)])),
            mon("dao_si_hoang_can", "Đạo Sĩ Hoàng Cân", 24, Normal, "#E0B23A", 110.0, "fx_mon_bua_bay", 1.0, 1.0,
                dr(&[("binh_mp", 0.12, 1, 1), ("da_cuong_hoa", 0.08, 1, 1), ("linh_chi", 0.02, 1, 1), box1(0.015)])),
            mon("quy_binh_phu_chu", "Quỷ Binh Phù Chú", 25, Normal, "#E8C547", 125.0, "", 1.0, 1.0,
                dr(&[("da_cuong_hoa", 0.1, 1, 1), ("da_cuong_hoa_cao", 0.02, 1, 1), box1(0.015)])),
            mon("truong_bao", "Trương Bảo — Địa Công Tướng Quân", 26, Elite, "#E0B23A", 115.0, "fx_mon_bua_bay", 1.0, 1.0,
                dr(&[("da_cuong_hoa_cao", 1.0, 1, 2), ("huyen_thiet", 0.5, 1, 2), box1(0.5)])),
            mon("truong_luong", "Trương Lương — Nhân Công Tướng Quân", 28, Elite, "#C9873A", 125.0, "", 1.2, 1.0,
                dr(&[("da_cuong_hoa_cao", 1.0, 1, 2), ("huyen_thiet", 0.5, 1, 2), box1(0.5)])),
            mon("truong_giac", "Trương Giác — Thiên Công Tướng Quân", 30, Boss, "#E0B23A", 110.0, "", 1.0, 1.0,
                dr(&[("ruong_p1", 1.0, 1, 2), ("ruong_p2", 0.3, 1, 1), ("huyet_ngoc", 0.3, 1, 1), ("huyen_thiet", 1.0, 2, 4),
                     ("da_cuong_hoa_cao", 1.0, 2, 3), ("manh_than_binh", 0.3, 1, 1)])),
            // ---- vùng 3
            mon("cho_san", "Chó Săn Tây Lương", 30, Normal, "#6E4A2E", 165.0, "", 0.9, 1.0,
                dr(&[("da_thu", 0.6, 1, 2), ("binh_hp2", 0.08, 1, 1), ("da_cuong_hoa", 0.08, 1, 1), box2(0.01)])),
            mon("tay_luong_binh", "Tây Lương Binh", 33, Normal, "#8C2F2F", 120.0, "", 1.0, 1.0,
                dr(&[("quang_sat", 0.25, 1, 2), ("binh_hp2", 0.1, 1, 1), ("da_cuong_hoa", 0.1, 1, 1), box2(0.015)])),
            mon("hoa_hung", "Hoa Hùng", 37, Elite, "#8C2F2F", 125.0, "", 1.0, 1.0,
                dr(&[("da_cuong_hoa_cao", 1.0, 1, 2), ("huyen_thiet", 0.6, 1, 2), box2(0.5)])),
            mon("no_thu_ho_lao", "Nỏ Thủ Hổ Lao", 39, Normal, "#6E6A62", 115.0, "fx_mon_no", 0.9, 1.0,
                dr(&[("go", 0.3, 1, 2), ("binh_mp", 0.1, 1, 1), ("da_cuong_hoa", 0.1, 1, 1), box2(0.015)])),
            mon("tay_luong_ky", "Tây Lương Kỵ", 42, Normal, "#8C2F2F", 170.0, "", 1.2, 1.1,
                dr(&[("the_ho_tich", 0.5, 1, 1), ("da_thu", 0.4, 1, 2), ("da_cuong_hoa", 0.1, 1, 1), box2(0.015)])),
            mon("thich_khach", "Thích Khách", 45, Normal, "#2B2A30", 150.0, "fx_mon_phi_tieu", 0.9, 1.1,
                dr(&[("binh_hp2", 0.12, 1, 1), ("da_cuong_hoa_cao", 0.03, 1, 1), box2(0.015)])),
            mon("hoan_quan", "Hoạn Quan Áo Tím", 47, Normal, "#5A2E8F", 105.0, "fx_mon_doc_binh", 1.0, 1.0,
                dr(&[("binh_mp", 0.15, 1, 1), ("ngoc_bich", 0.05, 1, 1), ("da_cuong_hoa", 0.1, 1, 1), box2(0.015)])),
            mon("thiet_ve_dong_gia", "Thiết Vệ Đổng Gia", 50, Normal, "#2B2A30", 100.0, "", 1.6, 1.1,
                dr(&[("quang_sat", 0.4, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.04, 1, 1), box2(0.02)])),
            mon("ly_giac", "Lý Giác", 53, Elite, "#8C2F2F", 125.0, "", 1.0, 1.0,
                dr(&[("da_cuong_hoa_cao", 1.0, 2, 3), ("huyen_thiet", 0.6, 1, 2), box2(0.5)])),
            mon("lu_bo", "Lữ Bố — Phụng Tiên", 60, Boss, "#8C2F2F", 150.0, "", 1.0, 1.0,
                dr(&[("ruong_p2", 1.0, 1, 2), ("ruong_p3", 0.3, 1, 1), ("xich_tho", 0.05, 1, 1), ("manh_than_binh", 0.5, 1, 1),
                     ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
        ];
        for mut m in mons {
            m.skill_fx = match m.id.as_str() {
                "truong_giac" => "fx_mon_set",
                "truong_bao" => "fx_mon_gio_cat",
                "truong_luong" => "fx_mon_dap_dat",
                "lu_bo" => "fx_hoanh_tao",
                "son_tac_dau_muc" | "khan_vang_ky_binh" | "hoa_hung" | "ly_giac" => "fx_boss_slam",
                _ => "",
            }
            .into();
            m.cast = match m.id.as_str() {
                "khan_vang_phu_thuy" => "fx_mon_bua_no",
                "truong_giac" => "fx_mon_set",
                "hoan_quan" => "fx_mon_doc",
                "lu_bo" => "fx_mon_lua_no",
                _ => "",
            }
            .into();
            m.summon = match m.id.as_str() {
                "dao_si_hoang_can" | "truong_bao" => "quy_binh_phu_chu",
                "lu_bo" => "tay_luong_ky",
                _ => "",
            }
            .into();
            m.poison = matches!(m.id.as_str(), "ran_dam_lay" | "hoan_quan");
            self.monsters.insert(m.id.clone(), m);
        }
    }

    pub(super) fn gd2_npcs(&mut self) {
        for n in crate::mapgen::V2_NPCS.iter().chain(crate::mapgen::V3_NPCS.iter()) {
            self.npcs.push(NpcDef {
                id: n.id.into(),
                name: n.name.into(),
                title: n.title.into(),
                x: n.x,
                y: n.y,
                color: n.color.into(),
                services: n.services.iter().map(|s| s.to_string()).collect(),
                line: n.line.into(),
                map: n.map.into(),
                sprite: n.sprite.into(),
            });
        }
    }

    pub(super) fn gd2_shops(&mut self) {
        self.shops.push(("quan_y".into(), ["binh_hp", "binh_hp2", "binh_mp", "thuoc_giai_doc"].iter().map(|s| s.to_string()).collect()));
        let mut forge = crate::gear::shop_list(self, 20);
        forge.extend(crate::gear::shop_list(self, 10));
        forge.push("da_cuong_hoa".into());
        self.shops.push(("tho_ren_qt".into(), forge));
        let mut forge3 = crate::gear::shop_list(self, 30);
        forge3.extend(crate::gear::shop_list(self, 40));
        forge3.push("da_cuong_hoa".into());
        self.shops.push(("tho_ren_tt".into(), forge3));
        self.shops.push(("quan_nhu_tt".into(), ["binh_hp", "binh_hp2", "binh_mp", "thuoc_giai_doc"].iter().map(|s| s.to_string()).collect()));
        // Trạm dịch: (map trung tâm vùng, tên, cấp tối thiểu, nhiệm vụ phải xong)
        self.travel = vec![
            ("trac_quan".into(), "Thành Trác Quận".into(), 1, None),
            (crate::mapgen::V2_HUB.into(), "Quảng Tông — Doanh trại Lư Thực".into(), 12, Some("q8".into())),
            (crate::mapgen::V3_HUB.into(), "Toan Táo — Doanh trại Liên quân".into(), 30, Some("q2_10".into())),
        ];
    }

    fn q(&mut self, id: &str, name: &str, npc: &str, kind: &str, target: &str, count: u32, lv: u32, prereq: Option<&str>, rk: &str, items: &[(&str, u32)], desc: &str, done: &str) {
        let (exp, gold) = reward(rk, lv);
        self.quest(id, name, npc, kind, target, count, lv, prereq, exp, gold, items, desc);
        let q = self.quests.get_mut(id).unwrap();
        q.done = done.into();
        q.repeat = rk == "repeat";
    }

    pub(super) fn gd2_quests(&mut self) {
        self.quests.get_mut("q8").unwrap().done =
            "Giặc ở Trác Quận đã tan. Nghe nói thầy ta là Lư Thực đang vây Trương Giác ở Quảng Tông, chính lúc cần người.".into();
        self.quests.get_mut("q8").unwrap().items.push(("ruong_p1".into(), 1));
        // ---- vùng 1 bổ sung
        self.q("q9", "Lên đường Quảng Tông", "luu_bi", "talk", "lu_thuc", 1, 12, Some("q8"), "talk", &[],
            "Ta dẫn năm trăm nghĩa binh đi trước. Ngươi đến Trạm dịch trong thành, đi Quảng Tông gặp Lư Trung Lang.",
            "Huyền Đức có người như ngươi, ta yên lòng. Ở đây giặc đông gấp mười Trác Quận.");
        self.q("sp1_1", "Lợn rừng phá ruộng", "truong_phi", "kill", "lon_rung", 10, 2, None, "side", &[],
            "Lũ lợn rừng ủi nát ruộng dưa nhà lão hàng xóm. Đi dạy chúng một bài!", "Tối nay có thịt nướng! Ha ha!");
        self.q("sp1_2", "Gấu nâu trong rừng", "truong_phi", "kill", "gau_nau", 6, 6, None, "side", &[("da_cuong_hoa_cao", 1)],
            "Tiều phu bảo trong Rừng Đông có gấu to bằng con trâu. Ngươi dám đi không?", "Khá lắm! Da gấu này may áo được đấy.");
        self.q("sp1_3", "Thủ lĩnh sơn trại", "quan_vu", "kill", "son_tac_dau_muc", 1, 7, None, "elite", &[("ruong_p1", 1)],
            "Bọn sơn tặc Đồi Bắc có kẻ cầm đầu. Chặt đầu rắn thì thân rắn tự tan.", "Ngươi dùng binh có phép tắc. Tốt.");
        // ---- vùng 2 — tuyến chính
        self.q("q2_01", "Lương thảo nghĩa quân", "lu_thuc", "kill", "tin_do_thai_binh", 20, 12, Some("q9"), "kill", &[("binh_hp2", 10)],
            "Tín đồ Thái Bình đốt ruộng, cướp xe lương của ta. Dọn sạch Đồng Lúa Hoang.",
            "Đường lương thông rồi. Quân ta có cơm ăn mới có sức đánh.");
        self.q("q2_02", "Lực sĩ chặn đường", "lu_thuc", "kill", "luc_si_khan_vang", 20, 15, Some("q2_01"), "kill", &[],
            "Bọn lực sĩ khăn vàng to như hộ pháp, một mình chặn cả đoàn xe. Chớ đánh tay đôi, dùng chiêu cho khéo.",
            "Ngươi đánh khá lắm. Huyền Đức chọn người không lầm.");
        self.q("q2_03", "Xe tù", "luu_bi_qt", "talk", "xe_tu_lu_thuc", 1, 17, Some("q2_02"), "talk", &[],
            "Có chuyện rồi! Triều đình sai bắt thầy ta giải về kinh. Ra đường lớn Đồng Lúa Hoang, xem thầy có dặn gì không.",
            "Tả Phong đòi hối lộ, ta không có. Đừng để Dực Đức làm liều. Trương Giác còn đó, các ngươi đánh thay ta.");
        self.q("q2_04", "Đầm lầy rắn độc", "luu_bi_qt", "collect", "mat_ran", 10, 18, Some("q2_03"), "kill", &[("thuoc_giai_doc", 10)],
            "Lính ta bị rắn đầm lầy cắn, chân sưng tím. Lấy Mật Rắn về cho quân y làm thuốc giải.",
            "Quân y bảo đủ thuốc cho cả doanh. Đa tạ.");
        self.q("q2_05", "Cứu Đổng Trác", "luu_bi_qt", "kill", "cung_thu_khan_vang", 25, 20, Some("q2_04"), "kill", &[("ruong_p1", 1)],
            "Quân triều đình của Đổng Trác bị cung thủ Khăn Vàng vây giữa đầm. Dù sao cũng là quân Hán, phải cứu.",
            "Đổng Trác: \"Các ngươi giữ chức gì? … Áo vải à? Lui ra.\" — Trương Phi: \"Ta cứu mạng hắn mà hắn coi ta như cỏ rác! Để ta chém!\" — Lưu Bị: \"Dực Đức, thôi đi.\"");
        self.q("q2_06", "Máu phá yêu thuật", "quan_vu_qt", "collect", "huyet_hac_ho", 10, 22, Some("q2_05"), "kill", &[],
            "Trương Bảo làm phép, gió cát mù trời, quân ta tự đánh lẫn nhau. Người xưa nói máu thú dữ phá được tà thuật. Đem Huyết Hắc Hổ về.",
            "Tẩm máu vào tên và cờ. Lần này phép của hắn hết linh.");
        self.q("q2_07", "Đốt bùa giấy", "quan_vu_qt", "kill", "quy_binh_phu_chu", 25, 24, Some("q2_06"), "kill", &[],
            "Rừng Phù Chú có binh lính làm từ giấy bùa, chém rồi lại đứng dậy. Diệt hết trước khi đánh Trương Bảo.",
            "Tro bùa bay đầy rừng. Đường đến Trương Bảo đã mở.");
        self.q("q2_08", "Địa Công Tướng Quân", "luu_bi_qt", "kill", "truong_bao", 1, 26, Some("q2_07"), "elite", &[("ruong_p1", 1)],
            "Trương Bảo trốn sau trận bùa giữa Rừng Phù Chú. Đem máu thú phá phép rồi trảm hắn.",
            "Gió cát tan rồi! Quân Khăn Vàng kêu khóc chạy về Quảng Tông.");
        self.q("q2_09", "Nhân Công Tướng Quân", "luu_bi_qt", "kill", "truong_luong", 1, 28, Some("q2_08"), "elite", &[],
            "Trương Lương giữ cổng thành Quảng Tông, sức địch muôn người. Hạ được hắn thì thành vỡ.",
            "Cổng thành mở. Chỉ còn Trương Giác.");
        self.q("q2_10", "Thiên Công Tướng Quân", "luu_bi_qt", "kill", "truong_giac", 1, 29, Some("q2_09"), "boss", &[("ruong_p1", 2), ("huyet_ngoc", 1)],
            "Trương Giác đứng trên đàn tế gọi sấm. 'Trời xanh đã chết'? Hôm nay cho hắn biết trời nào còn sống.",
            "Loạn Khăn Vàng đến đây coi như dẹp xong. Nhưng nghe nói Đổng Trác vào kinh, phế vua… Thiên hạ chưa yên đâu.");
        // ---- vùng 2 — phụ / lặp lại
        self.q("sp2_1", "Cứu đói dân chạy loạn", "quan_y", "gather", "thao_duoc", 15, 13, None, "side", &[("binh_hp2", 5)],
            "Dân chạy loạn đói lả bên đường. Hái thảo dược về nấu cháo thuốc.", "Bát cháo thuốc này cứu được mấy chục mạng người.");
        self.q("sp2_2", "Đạo sĩ Hoàng Cân", "quan_vu_qt", "kill", "dao_si_hoang_can", 20, 24, None, "side", &[],
            "Đạo sĩ Hoàng Cân gọi quỷ binh ra đánh. Giết người gọi thì quỷ tự tan.", "Không còn ai đọc bùa, quỷ binh cũng lặng.");
        self.q("qd2_1", "Diệt lực sĩ", "truong_phi_qt", "kill", "luc_si_khan_vang", 25, 15, None, "repeat", &[],
            "Ta đếm được hai mươi lăm thằng lực sĩ. Ai giết nhanh hơn, người đó mời rượu!", "Ha! Lần này ta mời!");
        // ---- vùng 2 → vùng 3
        self.q("q2_11", "Hịch chư hầu", "luu_bi_qt", "talk", "tao_thao", 1, 30, Some("q2_10"), "talk", &[],
            "Tào Mạnh Đức phát hịch kêu gọi chư hầu đánh Đổng Trác. Ngươi qua Trạm dịch đến Toan Táo trước, ta theo Công Tôn Toản đến sau.",
            "Lại một người của Lưu Huyền Đức? Tốt, liên quân đang cần người dám đánh.");
        // ---- vùng 3 — tuyến chính
        self.q("q3_01", "Chó săn Tây Lương", "tao_thao", "kill", "cho_san", 25, 30, Some("q2_11"), "kill", &[],
            "Đổng Trác thả chó săn Tây Lương đánh hơi trại ta. Diệt sạch, đừng để chúng báo tin.",
            "Mắt của Đổng Trác đã mù một bên.");
        self.q("q3_02", "Thám đường Tị Thủy", "tao_thao", "kill", "tay_luong_binh", 30, 33, Some("q3_01"), "kill", &[],
            "Hoa Hùng đóng quân ở Tị Thủy, đã chém Du Thiệp, Phan Phượng. Dò xem hắn có bao nhiêu binh.",
            "Hắn tự cho là vô địch, binh lính kiêu căng. Kiêu binh tất bại.");
        self.q("q3_03", "Rượu còn ấm", "quan_vu_tt", "kill", "hoa_hung", 1, 36, Some("q3_02"), "elite", &[("ruong_p2", 1)],
            "Minh chủ chê ta chỉ là mã cung thủ. Ngươi theo ta ra trận, cho họ biết thế nào là tướng.",
            "Tào Tháo: \"Chén rượu ta rót… vẫn còn ấm! Vân Trường quả là thần nhân.\"");
        self.q("q3_04", "Lạc Dương bốc cháy", "luu_bi_tt", "kill", "no_thu_ho_lao", 30, 39, Some("q3_03"), "kill", &[],
            "Đổng Trác đốt Lạc Dương rồi bỏ chạy! Nỏ thủ của hắn còn bắn tên lửa vào nhà dân. Dẹp chúng đi.",
            "Lửa đã ngừng lan. Kinh đô bốn trăm năm… thành tro trong một đêm.");
        self.q("q3_05", "Dân bị lùa đi", "luu_bi_tt", "collect", "the_ho_tich", 12, 42, Some("q3_04"), "kill", &[],
            "Kỵ binh Tây Lương lùa dân về Trường An như lùa trâu. Lấy lại thẻ hộ tịch, để dân còn đường về.",
            "Mấy trăm nhà được đoàn tụ. Đây mới là việc người làm tướng nên làm.");
        self.q("q3_06", "Thích khách trong tro", "quan_vu_tt", "kill", "thich_khach", 30, 45, Some("q3_05"), "kill", &[],
            "Đổng Trác để thích khách trốn trong đống tro, giết lính canh ban đêm. Đi tuần cẩn thận.",
            "Thích khách đã tuyệt. Doanh trại ngủ yên được rồi.");
        self.q("q3_07", "Hoạn quan áo tím", "luu_bi_tt", "kill", "hoan_quan", 30, 47, Some("q3_06"), "kill", &[],
            "Bọn hoạn quan theo Đổng Trác giữ hoàng cung, rải độc khắp nơi. Vào cung dẹp chúng.",
            "Thì ra Thập Thường Thị chưa chết hết… Thiên hạ hỏng từ bọn này.");
        self.q("q3_08", "Giếng hoàng cung", "luu_bi_tt", "talk", "ton_kien", 1, 50, Some("q3_07"), "talk", &[],
            "Nghe nói Tôn Văn Đài ở giếng trong cung, đêm qua có ánh sáng ngũ sắc. Đến hỏi xem.",
            "Ánh sáng gì? Không có gì cả. … Ngươi chưa thấy gì, hiểu chứ?");
        self.q("q3_09", "Thiết vệ Đổng gia", "quan_vu_tt", "kill", "thiet_ve_dong_gia", 30, 51, Some("q3_08"), "kill", &[],
            "Thiết vệ của Đổng gia mặc giáp nặng, đao kiếm khó vào. Dùng chiêu đánh vùng mà phá.",
            "Giáp dày mấy cũng có khe.");
        self.q("q3_10", "Lý Giác chặn hậu", "luu_bi_tt", "kill", "ly_giac", 1, 53, Some("q3_09"), "elite", &[("ruong_p2", 1)],
            "Lý Giác dẫn quân chặn đường ra khỏi cung. Hạ hắn, đường đến Hổ Lao sẽ mở.",
            "Lý Giác bỏ chạy về Trường An. Phía trước là Hổ Lao Quan… và Lữ Bố.");
        self.q("q3_11", "Tam anh chiến Lữ Bố", "luu_bi_tt", "kill", "lu_bo", 1, 58, Some("q3_10"), "boss", &[("ruong_p2", 2), ("manh_than_binh", 1)],
            "Lữ Phụng Tiên cưỡi Xích Thố, cầm Phương Thiên Họa Kích, đánh một mình tám tướng. Ba anh em ta cùng ngươi, phải đánh cho hắn lui.",
            "Trương Phi: \"Tam tính gia nô, chạy đâu!\" — Lưu Bị: \"Liên quân mỗi người một bụng, rồi sẽ tan. Ta về Bình Nguyên, chờ thời.\"");
        // ---- vùng 3 — phụ / lặp lại
        self.q("sp3_1", "Ngựa chiến cho liên quân", "cong_ton_toan", "kill", "tay_luong_ky", 25, 42, None, "side", &[],
            "Ngựa Tây Lương tốt lắm. Hạ kỵ binh, ngựa của chúng về tay ta.", "Bạch Mã Nghĩa Tòng của ta lại thêm ngựa tốt.");
        self.q("sp3_2", "Cổ vật trong tro", "tao_thao", "gather", "quang_dong", 20, 46, None, "side", &[],
            "Đồ đồng trong cung chảy thành cục. Nhặt về, đúc lại thành binh khí.", "Đồ của Hán thất, giờ thành binh khí đánh giặc Hán. Cũng hay.");
        self.q("qd3_1", "Tuần Tị Thủy", "truong_phi_tt", "kill", "tay_luong_binh", 30, 33, None, "repeat", &[],
            "Bên Tị Thủy lại có giặc! Đi thôi, ta ngứa tay quá.", "Ha! Giặc gì mà yếu xìu!");
        self.q("qd3_2", "Giữ cổng Hổ Lao", "quan_vu_tt", "kill", "thiet_ve_dong_gia", 30, 54, None, "repeat", &[],
            "Tàn quân Đổng gia vẫn bám quanh Hổ Lao. Dọn tiếp.", "Tốt. Giữ được Hổ Lao là giữ được đường về.");
        self.q("qd2_2", "Giữ yên Rừng Phù Chú", "quan_vu_qt", "kill", "quy_binh_phu_chu", 25, 25, None, "repeat", &[],
            "Bùa của chúng chưa cháy hết, quỷ binh lại dậy. Đi dẹp tiếp.", "Tốt. Nghỉ một chút rồi đi tiếp.");
    }
}
