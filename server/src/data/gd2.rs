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
                     ("da_cuong_hoa_cao", 1.0, 2, 3), ("xich_tho", 0.02, 1, 1)])),
        ];
        for mut m in mons {
            m.skill_fx = match m.id.as_str() {
                "truong_giac" => "fx_mon_set",
                "truong_bao" => "fx_mon_gio_cat",
                "son_tac_dau_muc" | "truong_luong" | "khan_vang_ky_binh" => "fx_boss_slam",
                _ => "",
            }
            .into();
            self.monsters.insert(m.id.clone(), m);
        }
    }

    pub(super) fn gd2_npcs(&mut self) {
        for n in crate::mapgen::V2_NPCS {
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
        // Trạm dịch: (map trung tâm vùng, tên, cấp tối thiểu, nhiệm vụ phải xong)
        self.travel = vec![
            ("trac_quan".into(), "Thành Trác Quận".into(), 1, None),
            (crate::mapgen::V2_HUB.into(), "Quảng Tông — Doanh trại Lư Thực".into(), 12, Some("q8".into())),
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
        self.q("qd2_2", "Giữ yên Rừng Phù Chú", "quan_vu_qt", "kill", "quy_binh_phu_chu", 25, 25, None, "repeat", &[],
            "Bùa của chúng chưa cháy hết, quỷ binh lại dậy. Đi dẹp tiếp.", "Tốt. Nghỉ một chút rồi đi tiếp.");
    }
}
