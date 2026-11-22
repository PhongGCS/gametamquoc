//! Nội dung giai đoạn 2 (docs/KICH_BAN_NHIEM_VU.md): quái / vật phẩm / NPC / nhiệm vụ của vùng 1 bổ sung và vùng 2.
//! Bản đồ vùng 2: mapgen/v2.rs. Chỉ số quái tính theo cấp (`mon`) để các vùng sau dùng chung một công thức.

use super::*;

/// EXP cần để lên cấp kế tiếp ở cấp `lv` (cùng công thức với `Data::exp_table`).
pub fn exp_need(lv: u32) -> u64 {
    (100.0 * (lv.max(1) as f64).powf(1.6)).round() as u64
}

/// Thưởng nhiệm vụ theo kiểu (KICH_BAN_NHIEM_VU §1): (EXP, vàng).
pub(crate) fn reward(kind: &str, lv: u32) -> (u64, u64) {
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

/// Thời gian hồi sinh (ms): tinh anh / boss — người chơi canh một con, đợi lâu quá thì nản.
pub const RESPAWN_ELITE: u64 = 30_000;
pub const RESPAWN_BOSS: u64 = 120_000;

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
        Rank::Elite => (4.0, 1.3, 1.2, 5.0, 1.2, RESPAWN_ELITE),
        Rank::Boss => (25.0, 1.6, 1.5, 40.0, 1.8, RESPAWN_BOSS),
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
        heal: false,
        explode: false,
        stealth: false,
    }
}

/// Sử Ký: quái mới chưa có trong game (mã trong danh mục `00_DANH_MUC.md` 4.2 / boss) — TẠM: chỉ số theo công thức chung,
/// tên = mã viết hoa, màu xám. `rank`: "boss" | "elite" | khác = thường.
pub(crate) fn placeholder_mon(id: &str, lv: u32, rank: &str) -> MonDef {
    let r = match rank { "boss" => Rank::Boss, "elite" => Rank::Elite, _ => Rank::Normal };
    let name: String = id.split('_').map(|w| { let mut c = w.chars(); c.next().map(|f| f.to_uppercase().collect::<String>() + c.as_str()).unwrap_or_default() }).collect::<Vec<_>>().join(" ");
    mon(id, &name, lv.max(1), r, "#7A7A7A", 120.0, "", 1.0, 1.0, vec![])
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
        self.item("rang_ca_sau", "Răng Cá Sấu", "quest", None, 1, 0, z, C_COMMON, "Răng cá sấu sông Hoài — nhà họ Mi trả hậu.");
        self.item("vo_ruou", "Vò Rượu Tào Báo", "quest", None, 1, 0, z, C_COMMON, "Rượu Tào Báo chở theo kỵ binh Tịnh Châu.");
        self.item("binh_thu_vien_gia", "Binh Thư Viên Gia", "quest", None, 1, 0, z, C_COMMON, "Binh thư của mưu sĩ Viên gia — kế hay mà chủ không dùng.");
        self.item("long_gau_tuyet", "Lông Gấu Tuyết", "quest", None, 1, 0, z, C_COMMON, "Lông gấu tuyết Bắc địa, may áo rét cho quân.");
        self.item("mui_ten_tao", "Mũi Tên Quân Tào", "quest", None, 1, 0, z, C_COMMON, "Tên của quân Tào cắm đầy thuyền cỏ — mượn mười vạn mũi.");
        self.item("da_tran_gam", "Da Trăn Gấm", "quest", None, 1, 0, z, C_COMMON, "Da trăn gấm Thục Sơn, làm yên ngựa vượt núi.");
        self.item("manh_than_binh", "Mảnh Thần Binh", "material", None, 1, 5000, z, C_GOLD, "Mảnh binh khí huyền thoại rơi từ boss — dùng đúc thần binh (sắp có).");
        for p in 1..=6u32 {
            let name = ["", "Sơ Luyện", "Tinh Thiết", "Huyền Giáp", "Tinh Cương", "Long Văn", "Thiên Tướng"][p as usize];
            let color = [C_COMMON, C_COMMON, C_GREEN, C_BLUE, C_BLUE, C_PURPLE, C_GOLD][p as usize];
            self.item(&format!("ruong_p{p}"), &format!("Rương {name}"), "box", None, 1, 0, z, color,
                &format!("Mở ra 1 món trang bị phẩm {p} đúng hệ của bạn (cấp gần cấp bạn)."));
        }
        // Rương P7–P10 (thưởng nhiệm vụ Sử Ký vùng 8–11). TODO: khi có đồ / nguyên liệu P7–P10 thì mở đúng phẩm;
        // tạm thời box_loot kẹp về phẩm cao nhất đang có (P6) và mượn icon rương P6.
        for p in 7..=10u32 {
            self.item(&format!("ruong_p{p}"), &format!("Rương Phẩm {p}"), "box", None, 1, 0, z, C_GOLD,
                &format!("Rương phẩm {p} — tạm thời mở ra như Rương Thiên Tướng (phẩm 6) đến khi có đồ phẩm {p}."));
            self.items.get_mut(&format!("ruong_p{p}")).unwrap().icon = "icon_ruong_p6".into();
        }
    }

    pub(super) fn gd2_monsters(&mut self) {
        use Rank::*;
        let box1 = |c: f32| ("ruong_p1", c, 1u32, 1u32);
        let box2 = |c: f32| ("ruong_p2", c, 1u32, 1u32);
        let box3 = |c: f32| ("ruong_p3", c, 1u32, 1u32);
        let box4 = |c: f32| ("ruong_p4", c, 1u32, 1u32);
        let box5 = |c: f32| ("ruong_p5", c, 1u32, 1u32);
        let box6 = |c: f32| ("ruong_p6", c, 1u32, 1u32);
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
            // ---- vùng 4
            mon("thuy_tac_hoai_ha", "Thủy Tặc Hoài Hà", 60, Normal, "#4F6B7A", 120.0, "fx_mon_lao_moc", 0.9, 1.0,
                dr(&[("binh_hp2", 0.1, 1, 1), ("da_cuong_hoa", 0.1, 1, 1), ("da_cuong_hoa_cao", 0.03, 1, 1), box3(0.012)])),
            mon("ca_sau_song_hoai", "Cá Sấu Sông Hoài", 64, Normal, "#6B6B3A", 115.0, "", 1.3, 1.1,
                dr(&[("rang_ca_sau", 0.5, 1, 1), ("da_thu", 0.6, 1, 2), box3(0.012)])),
            mon("dao_tac_mang_dang", "Đạo Tặc Mang Đãng", 68, Normal, "#6E6A62", 160.0, "", 0.9, 1.05,
                dr(&[("quang_sat", 0.3, 1, 2), ("binh_hp2", 0.1, 1, 1), ("da_cuong_hoa_cao", 0.03, 1, 1), box3(0.012)])),
            mon("tinh_chau_lang_ky", "Tịnh Châu Lang Kỵ", 71, Normal, "#2B2A30", 170.0, "", 1.2, 1.1,
                dr(&[("vo_ruou", 0.5, 1, 1), ("da_thu", 0.4, 1, 2), ("da_cuong_hoa_cao", 0.03, 1, 1), box3(0.015)])),
            mon("quan_vien_thuat", "Quân Viên Thuật", 74, Normal, "#E0B23A", 120.0, "", 1.0, 1.0,
                dr(&[("binh_hp2", 0.12, 1, 1), ("ngoc_bich", 0.04, 1, 1), ("da_cuong_hoa_cao", 0.03, 1, 1), box3(0.015)])),
            mon("ham_tran_doanh", "Hãm Trận Doanh", 77, Normal, "#2B2A30", 105.0, "", 1.6, 1.15,
                dr(&[("quang_sat", 0.4, 1, 3), ("huyen_thiet", 0.06, 1, 1), ("da_cuong_hoa_cao", 0.04, 1, 1), box3(0.02)])),
            mon("cao_thuan", "Cao Thuận", 80, Elite, "#2B2A30", 125.0, "", 1.1, 1.0,
                dr(&[("da_cuong_hoa_cao", 1.0, 2, 3), ("huyen_thiet", 0.6, 1, 2), box3(0.5)])),
            mon("tran_cung", "Trần Cung", 83, Elite, "#1F4E5F", 115.0, "fx_mon_bua_bay", 1.0, 1.0,
                dr(&[("da_cuong_hoa_cao", 1.0, 2, 3), ("huyen_thiet", 0.6, 1, 2), box3(0.5)])),
            mon("phuong_si_vien_thuat", "Phương Sĩ Viên Thuật", 85, Normal, "#E0B23A", 110.0, "fx_mon_bua_bay", 1.0, 1.0,
                dr(&[("binh_mp", 0.15, 1, 1), ("linh_chi", 0.04, 1, 1), ("da_cuong_hoa_cao", 0.04, 1, 1), box3(0.015)])),
            mon("vien_thuat", "Ngụy Đế Viên Thuật", 90, Boss, "#E0B23A", 110.0, "", 1.0, 1.0,
                dr(&[("ruong_p3", 1.0, 1, 2), ("ruong_p4", 0.3, 1, 1), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5),
                     ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            // ---- vùng 5
            mon("ha_bac_kich_binh", "Hà Bắc Kích Binh", 90, Normal, "#C9873A", 120.0, "", 1.0, 1.0,
                dr(&[("binh_hp2", 0.12, 1, 1), ("quang_sat", 0.3, 1, 2), ("da_cuong_hoa_cao", 0.04, 1, 1), box4(0.012)])),
            mon("tien_dang_no_thu", "Tiên Đăng Nỏ Thủ", 93, Normal, "#C9873A", 115.0, "fx_mon_no", 0.9, 1.05,
                dr(&[("go", 0.3, 1, 2), ("binh_mp", 0.12, 1, 1), ("da_cuong_hoa_cao", 0.04, 1, 1), box4(0.012)])),
            mon("nhan_luong", "Nhan Lương", 97, Elite, "#C9873A", 125.0, "", 1.0, 1.0,
                dr(&[("da_cuong_hoa_cao", 1.0, 2, 3), ("huyen_thiet", 0.7, 1, 2), box4(0.5)])),
            mon("dai_kich_si", "Đại Kích Sĩ", 99, Normal, "#6E6A62", 110.0, "", 1.4, 1.2,
                dr(&[("quang_sat", 0.4, 1, 3), ("huyen_thiet", 0.06, 1, 1), ("da_cuong_hoa_cao", 0.05, 1, 1), box4(0.015)])),
            mon("o_hoan_ky", "Ô Hoàn Kỵ", 102, Normal, "#6B4A22", 170.0, "fx_mon_mui_ten", 1.0, 1.0,
                dr(&[("da_thu", 0.5, 1, 2), ("binh_hp2", 0.12, 1, 1), ("da_cuong_hoa_cao", 0.05, 1, 1), box4(0.015)])),
            mon("van_su", "Văn Sửu", 105, Elite, "#C9873A", 135.0, "", 1.0, 1.0,
                dr(&[("da_cuong_hoa_cao", 1.0, 2, 3), ("huyen_thiet", 0.7, 1, 2), box4(0.5)])),
            mon("hoa_cong_o_sao", "Lính Hỏa Công Ô Sào", 107, Normal, "#B8321A", 115.0, "fx_mon_lua_nem", 1.0, 1.0,
                dr(&[("binh_hp2", 0.12, 1, 1), ("go", 0.3, 1, 2), ("da_cuong_hoa_cao", 0.05, 1, 1), box4(0.015)])),
            mon("muu_si_vien_gia", "Mưu Sĩ Viên Gia", 110, Normal, "#1F4E5F", 110.0, "fx_mon_bua_bay", 1.0, 0.9,
                dr(&[("binh_thu_vien_gia", 0.5, 1, 1), ("binh_mp", 0.15, 1, 1), ("linh_chi", 0.05, 1, 1), box4(0.015)])),
            mon("gau_tuyet", "Gấu Tuyết Bắc Địa", 114, Normal, "#E8E4D8", 115.0, "", 1.8, 1.2,
                dr(&[("long_gau_tuyet", 0.5, 1, 1), ("da_thu", 0.7, 1, 3), ("da_cuong_hoa_cao", 0.06, 1, 1), box4(0.02)])),
            mon("vien_thieu", "Viên Thiệu — Bản Sơ", 120, Boss, "#C9873A", 115.0, "", 1.0, 1.0,
                dr(&[("ruong_p4", 1.0, 1, 2), ("ruong_p5", 0.3, 1, 1), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 6),
                     ("da_cuong_hoa_cao", 1.0, 3, 5)])),
            // ---- vùng 6
            mon("thanh_chau_binh", "Thanh Châu Binh", 120, Normal, "#2B2A30", 120.0, "", 1.0, 1.0,
                dr(&[("binh_hp2", 0.12, 1, 1), ("quang_sat", 0.3, 1, 2), ("da_cuong_hoa_cao", 0.05, 1, 1), box5(0.012)])),
            mon("thuy_quan_kinh_chau", "Thủy Quân Kinh Châu", 123, Normal, "#4F6B7A", 120.0, "", 1.0, 1.0,
                dr(&[("binh_hp2", 0.12, 1, 1), ("go", 0.3, 1, 2), ("da_cuong_hoa_cao", 0.05, 1, 1), box5(0.012)])),
            mon("ha_hau_don", "Hạ Hầu Đôn", 127, Elite, "#2B2A30", 135.0, "", 1.0, 1.0,
                dr(&[("da_cuong_hoa_cao", 1.0, 2, 4), ("huyen_thiet", 0.7, 1, 2), box5(0.5)])),
            mon("ho_bao_ky", "Hổ Báo Kỵ", 129, Normal, "#2B2A30", 175.0, "", 1.2, 1.1,
                dr(&[("da_thu", 0.5, 1, 2), ("binh_hp2", 0.12, 1, 1), ("da_cuong_hoa_cao", 0.05, 1, 1), box5(0.015)])),
            mon("thiet_lien_binh", "Thiết Liên Binh", 132, Normal, "#6E6A62", 105.0, "", 1.6, 1.15,
                dr(&[("quang_sat", 0.4, 1, 3), ("huyen_thiet", 0.07, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box5(0.02)])),
            mon("hua_chu", "Hứa Chử", 135, Elite, "#6B4A22", 125.0, "", 1.2, 1.0,
                dr(&[("da_cuong_hoa_cao", 1.0, 2, 4), ("huyen_thiet", 0.7, 1, 2), box5(0.5)])),
            mon("cung_thu_chien_thuyen", "Cung Thủ Chiến Thuyền", 137, Normal, "#4F6B7A", 115.0, "fx_mon_mui_ten", 0.9, 1.05,
                dr(&[("mui_ten_tao", 0.5, 1, 2), ("go", 0.3, 1, 2), ("da_cuong_hoa_cao", 0.05, 1, 1), box5(0.015)])),
            mon("giao_long", "Giao Long Trường Giang", 141, Normal, "#3A6EA5", 110.0, "", 1.5, 1.1,
                dr(&[("ngoc_bich", 0.08, 1, 1), ("linh_chi", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.07, 1, 1), box5(0.02)])),
            mon("hoa_thuyen_cam_tu", "Hỏa Thuyền Cảm Tử", 144, Normal, "#B8321A", 165.0, "", 0.6, 1.0, dr(&[])),
            mon("tao_thao", "Tào Tháo — Mạnh Đức", 150, Boss, "#2B2A30", 115.0, "", 1.0, 1.0,
                dr(&[("ruong_p5", 1.0, 1, 2), ("ruong_p6", 0.2, 1, 1), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 4, 6),
                     ("da_cuong_hoa_cao", 1.0, 4, 6)])),
            // ---- vùng 7
            mon("ich_chau_binh", "Ích Châu Binh", 150, Normal, "#4A5A78", 120.0, "", 1.0, 1.0,
                dr(&[("binh_hp2", 0.12, 1, 1), ("quang_sat", 0.3, 1, 2), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.012)])),
            mon("no_thu_lac_thanh", "Nỏ Thủ Lạc Thành", 153, Normal, "#4A5A78", 115.0, "fx_mon_no", 0.9, 1.05,
                dr(&[("go", 0.3, 1, 2), ("binh_mp", 0.15, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.012)])),
            mon("truong_nhiem", "Trương Nhiệm", 156, Elite, "#4A5A78", 120.0, "fx_mon_mui_ten", 1.0, 1.0,
                dr(&[("da_cuong_hoa_cao", 1.0, 3, 4), ("huyen_thiet", 0.8, 1, 2), box6(0.5)])),
            mon("bao_den_ba_thuc", "Báo Đen Ba Thục", 158, Normal, "#2B2A30", 180.0, "", 1.0, 1.15,
                dr(&[("da_thu", 0.6, 1, 3), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.015)])),
            mon("tran_gam_thuc_son", "Trăn Gấm Thục Sơn", 161, Normal, "#5E6E3A", 110.0, "", 1.4, 1.0,
                dr(&[("da_tran_gam", 0.5, 1, 1), ("linh_chi", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.015)])),
            mon("nguy_binh_han_trung", "Ngụy Binh Hán Trung", 166, Normal, "#5A2E8F", 120.0, "", 1.0, 1.0,
                dr(&[("binh_hp2", 0.12, 1, 1), ("quang_sat", 0.3, 1, 2), ("da_cuong_hoa_cao", 0.07, 1, 1), box6(0.015)])),
            mon("phuc_binh_dinh_quan", "Phục Binh Định Quân Sơn", 169, Normal, "#2B2A30", 150.0, "", 0.9, 1.2,
                dr(&[("binh_hp2", 0.15, 1, 1), ("da_cuong_hoa_cao", 0.07, 1, 1), box6(0.015)])),
            mon("ha_hau_uyen", "Hạ Hầu Uyên", 172, Elite, "#5A2E8F", 175.0, "", 1.0, 1.0,
                dr(&[("da_cuong_hoa_cao", 1.0, 3, 5), ("huyen_thiet", 0.8, 1, 3), box6(0.5)])),
            mon("ho_ve_quan", "Hổ Vệ Quân", 175, Normal, "#2B2A30", 110.0, "", 1.6, 1.15,
                dr(&[("quang_sat", 0.4, 1, 3), ("huyen_thiet", 0.08, 1, 1), ("da_cuong_hoa_cao", 0.08, 1, 1), box6(0.02)])),
            mon("tao_thao_han_trung", "Tào Tháo (Hán Trung)", 180, Boss, "#5A2E8F", 115.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 1.0, 2, 3), ("manh_than_binh", 1.0, 1, 2), ("huyen_thiet", 1.0, 5, 8), ("da_cuong_hoa_cao", 1.0, 5, 8)])),
            mon("lu_bo", "Lữ Bố — Phụng Tiên", 60, Boss, "#8C2F2F", 150.0, "", 1.0, 1.0,
                dr(&[("ruong_p2", 1.0, 1, 2), ("ruong_p3", 0.3, 1, 1), ("xich_tho", 0.05, 1, 1), ("manh_than_binh", 0.5, 1, 1),
                     ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            // ---- Sử Ký 184–192 (server/content/su_ky): quái cảnh + bãi ở map Sử Ký (mapgen/v8.rs)
            mon("hac_son_tac", "Hắc Sơn Tặc", 28, Normal, "#2B2A30", 125.0, "", 1.0, 1.05,
                dr(&[("quang_sat", 0.3, 1, 2), ("binh_hp2", 0.06, 1, 1), ("da_cuong_hoa", 0.06, 1, 1), box2(0.02)])),
            mon("khuong_ky", "Khương Kỵ", 29, Normal, "#8C5A2E", 170.0, "", 1.1, 1.05,
                dr(&[("da_thu", 0.5, 1, 2), ("binh_hp2", 0.06, 1, 1), ("da_cuong_hoa", 0.06, 1, 1), box2(0.02)])),
            mon("khuong_cung_ky", "Khương Cung Kỵ", 30, Normal, "#8C5A2E", 165.0, "fx_mon_mui_ten", 0.9, 1.0,
                dr(&[("da_thu", 0.4, 1, 2), ("binh_mp", 0.06, 1, 1), ("da_cuong_hoa", 0.06, 1, 1), box2(0.02)])),
            mon("bach_ba_tac", "Bạch Ba Tặc", 31, Normal, "#E8E4D8", 125.0, "", 1.0, 1.05,
                dr(&[("quang_sat", 0.3, 1, 2), ("binh_hp2", 0.06, 1, 1), ("da_cuong_hoa", 0.07, 1, 1), box2(0.02)])),
            mon("tay_vien_binh", "Tây Viên Binh", 31, Normal, "#4A5A78", 120.0, "", 1.0, 1.0,
                dr(&[("quang_sat", 0.3, 1, 2), ("binh_hp2", 0.06, 1, 1), ("da_cuong_hoa", 0.07, 1, 1), box2(0.02)])),
            mon("ngu_lam_quan", "Ngự Lâm Quân", 32, Normal, "#B8321A", 115.0, "", 1.2, 1.05,
                dr(&[("quang_sat", 0.3, 1, 2), ("binh_hp2", 0.06, 1, 1), ("da_cuong_hoa", 0.07, 1, 1), box2(0.02)])),
            mon("thap_thuong_thi", "Thập Thường Thị", 32, Elite, "#5A2E8F", 105.0, "fx_mon_doc_binh", 1.0, 1.0,
                dr(&[("ruong_p2", 0.5, 1, 1), ("da_cuong_hoa", 0.6, 1, 2), ("binh_hp2", 0.5, 1, 2)])),
            mon("loan_binh_truong_an", "Loạn Binh Trường An", 60, Normal, "#6E4A2E", 125.0, "", 1.0, 1.05,
                dr(&[("quang_sat", 0.3, 1, 3), ("binh_hp2", 0.07, 1, 1), ("da_cuong_hoa", 0.08, 1, 1), box3(0.02)])),
            // ---- Sử Ký 193–208 (lô 4, mapgen/v9.rs)
            mon("quan_hoi", "Quản Hợi", 62, Boss, "#E0B23A", 120.0, "", 1.0, 1.0,
                dr(&[("ruong_p3", 1.0, 1, 2), ("da_cuong_hoa_cao", 1.0, 2, 3), ("huyen_thiet", 0.5, 1, 2)])),
            mon("ngo_thuy_quan", "Thủy Quân Đông Ngô", 67, Normal, "#4F6B7A", 120.0, "fx_mon_lao_moc", 0.9, 1.0,
                dr(&[("quang_sat", 0.3, 1, 3), ("binh_hp2", 0.07, 1, 1), ("da_cuong_hoa", 0.08, 1, 1), box3(0.02)])),
            mon("ngo_dao_binh", "Đao Binh Đông Ngô", 67, Normal, "#B8321A", 120.0, "", 1.0, 1.05,
                dr(&[("quang_sat", 0.3, 1, 3), ("binh_hp2", 0.07, 1, 1), ("da_cuong_hoa", 0.08, 1, 1), box3(0.02)])),
            mon("son_viet", "Sơn Việt", 72, Normal, "#6B4A22", 140.0, "", 1.1, 1.05,
                dr(&[("da_thu", 0.4, 1, 2), ("binh_hp2", 0.07, 1, 1), ("da_cuong_hoa", 0.08, 1, 1), box3(0.02)])),
            mon("nghiem_bach_ho", "Nghiêm Bạch Hổ", 73, Elite, "#E8E4D8", 130.0, "", 1.0, 1.0,
                dr(&[("ruong_p3", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("binh_hp2", 0.5, 1, 2)])),
            mon("ho_xa_nhi", "Hồ Xa Nhi", 74, Elite, "#6B4A22", 125.0, "", 1.2, 1.0,
                dr(&[("ruong_p3", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("binh_hp2", 0.5, 1, 2)])),
            mon("nguy_thuong_binh", "Thương Binh Tào Ngụy", 106, Normal, "#2B2A30", 120.0, "", 1.0, 1.0,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.04, 1, 1), ("da_cuong_hoa_cao", 0.05, 1, 1), box4(0.02)])),
            mon("nguy_no_thu", "Nỏ Thủ Tào Ngụy", 106, Normal, "#2B2A30", 115.0, "fx_mon_no", 0.9, 1.05,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.04, 1, 1), ("da_cuong_hoa_cao", 0.05, 1, 1), box4(0.02)])),
            mon("thuan_vu_quynh", "Thuần Vu Quỳnh", 108, Elite, "#C9873A", 110.0, "", 1.1, 1.0,
                dr(&[("ruong_p4", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("huyen_thiet", 0.3, 1, 1)])),
            mon("soi_tuyet", "Sói Tuyết", 120, Normal, "#E8E4D8", 175.0, "", 0.9, 1.1,
                dr(&[("da_thu", 0.5, 1, 3), ("long_gau_tuyet", 0.1, 1, 1), ("da_cuong_hoa_cao", 0.05, 1, 1), box4(0.02)])),
            mon("cam_pham_tac", "Cẩm Phàm Tặc", 120, Normal, "#B8321A", 140.0, "", 1.0, 1.05,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.05, 1, 1), box4(0.02)])),
            mon("xe_ban_da", "Xe Bắn Đá", 120, Normal, "#6E4A2E", 60.0, "fx_mon_lua_nem", 1.6, 1.1,
                dr(&[("go_co_thu", 0.3, 1, 2), ("quang_sat", 0.3, 1, 3), box4(0.02)])),
            mon("vien_dam", "Viên Đàm", 120, Elite, "#C9873A", 120.0, "", 1.0, 1.0,
                dr(&[("ruong_p4", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("huyen_thiet", 0.3, 1, 1)])),
            mon("cao_can", "Cao Cán", 120, Elite, "#2B2A30", 125.0, "", 1.1, 1.0,
                dr(&[("ruong_p4", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("huyen_thiet", 0.3, 1, 1)])),
            mon("hai_tac_quan_thua", "Hải Tặc Quản Thừa", 120, Normal, "#4F6B7A", 125.0, "", 1.0, 1.0,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.05, 1, 1), box4(0.02)])),
            mon("o_hoan_thiet_ky", "Ô Hoàn Thiết Kỵ", 120, Normal, "#2B2A30", 165.0, "", 1.3, 1.1,
                dr(&[("da_thu", 0.4, 1, 2), ("huyen_thiet", 0.06, 1, 1), ("da_cuong_hoa_cao", 0.05, 1, 1), box4(0.02)])),
            mon("tran_tuu", "Trần Tựu", 122, Elite, "#4F6B7A", 125.0, "", 1.0, 1.0,
                dr(&[("ruong_p4", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("huyen_thiet", 0.3, 1, 1)])),
            // ---- Sử Ký 209–222 (lô 5, mapgen/v10.rs)
            mon("nguu_kim", "Ngưu Kim", 141, Elite, "#2B2A30", 125.0, "", 1.0, 1.0,
                dr(&[("ruong_p5", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("huyen_thiet", 0.3, 1, 1)])),
            mon("tran_ung", "Trần Ứng", 142, Elite, "#5E6E3A", 125.0, "", 1.0, 1.0,
                dr(&[("ruong_p5", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("huyen_thiet", 0.3, 1, 1)])),
            mon("kim_toan", "Kim Toàn", 143, Elite, "#1F4E5F", 120.0, "", 1.0, 1.0,
                dr(&[("ruong_p5", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("huyen_thiet", 0.3, 1, 1)])),
            mon("hinh_dao_vinh", "Hình Đạo Vinh", 144, Elite, "#6B4A22", 115.0, "", 1.3, 1.1,
                dr(&[("ruong_p5", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("huyen_thiet", 0.3, 1, 1)])),
            mon("ngo_thuong_binh", "Thương Binh Đông Ngô", 146, Normal, "#B8321A", 120.0, "", 1.0, 1.0,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box5(0.02)])),
            mon("tao_hong", "Tào Hồng", 151, Elite, "#2B2A30", 125.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("huyen_thiet", 0.3, 1, 1)])),
            mon("tay_luong_thiet_ky", "Tây Lương Thiết Kỵ", 152, Normal, "#6E6A62", 170.0, "", 1.3, 1.1,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("thanh_nghi", "Thành Nghi", 152, Elite, "#8C5A2E", 130.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("huyen_thiet", 0.3, 1, 1)])),
            mon("chim_ung_thao_nguyen", "Chim Ưng Thảo Nguyên", 152, Normal, "#6B4A22", 190.0, "", 0.8, 1.1,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("chu_thien", "Chu Thiện", 154, Elite, "#3A6EA5", 130.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("huyen_thiet", 0.3, 1, 1)])),
            mon("duong_hoai", "Dương Hoài", 155, Elite, "#2E8B57", 125.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("huyen_thiet", 0.3, 1, 1)])),
            mon("chu_quang", "Chu Quang", 165, Elite, "#2B2A30", 120.0, "", 1.1, 1.0,
                dr(&[("ruong_p6", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("huyen_thiet", 0.3, 1, 1)])),
            mon("giai_phiem_quan", "Giải Phiêm Quân", 164, Normal, "#2B2A30", 105.0, "", 1.6, 1.1,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("nguy_trong_ky", "Trọng Kỵ Tào Ngụy", 164, Normal, "#2B2A30", 170.0, "", 1.3, 1.1,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("truong_cap", "Trương Cáp", 165, Elite, "#5A2E8F", 130.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("huyen_thiet", 0.3, 1, 1)])),
            mon("thuc_dao_binh", "Đao Binh Thục", 180, Normal, "#2E8B57", 120.0, "", 1.0, 1.05,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("thuc_lien_no", "Liên Nỏ Thục", 180, Normal, "#2E8B57", 115.0, "fx_mon_no", 0.9, 1.05,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("ngo_cung_thu", "Cung Thủ Đông Ngô", 180, Normal, "#B8321A", 115.0, "fx_mon_mui_ten", 0.9, 1.0,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("ly_di", "Lý Dị", 184, Boss, "#2E8B57", 120.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("bach_nhi_binh", "Bạch Nhĩ Binh", 188, Normal, "#6B4A22", 140.0, "", 1.0, 1.05,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("phung_tap", "Phùng Tập", 189, Boss, "#2E8B57", 120.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("thuong_dieu", "Thường Điêu", 191, Boss, "#2B2A30", 115.0, "", 1.1, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            // ---- Sử Ký 222–235 (lô 6, mapgen/v11.rs)
            mon("man_binh", "Man Binh", 194, Normal, "#6B4A22", 135.0, "", 1.0, 1.05,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("thanh_cot", "Thành Cót", 197, Normal, "#C9873A", 60.0, "", 2.0, 0.5,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("ca_sau_lu_thuy", "Cá Sấu Sông Lô", 202, Normal, "#6B6B3A", 115.0, "", 1.3, 1.1,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("ran_doc_nam_trung", "Rắn Độc Nam Trung", 203, Normal, "#5E6E3A", 130.0, "", 0.9, 1.1,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("man_cung_doc", "Man Cung Độc", 204, Normal, "#6B4A22", 120.0, "fx_mon_mui_ten", 0.9, 1.05,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("manh_hoach", "Mạnh Hoạch", 204, Boss, "#8C5A2E", 120.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("truong_uc", "Trương Dực", 209, Boss, "#2E8B57", 120.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("ho_bao_man_vuong", "Hổ Báo Man Vương", 210, Normal, "#C9873A", 175.0, "", 1.1, 1.15,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("moc_loc", "Mộc Lộc Đại Vương", 210, Boss, "#E8E4D8", 100.0, "", 1.2, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("dang_giap_binh", "Đằng Giáp Binh", 211, Normal, "#8C5A2E", 110.0, "", 1.6, 1.1,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("ngot_dot_cot", "Ngột Đột Cốt", 213, Boss, "#5E6E3A", 105.0, "", 1.3, 1.1,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("bao_hoa", "Báo Hoa", 215, Normal, "#C9873A", 185.0, "", 0.9, 1.15,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("manh_dat", "Mạnh Đạt", 220, Boss, "#6B4A22", 120.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("han_duc", "Hàn Đức", 221, Boss, "#E8E4D8", 115.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("tao_huu", "Tào Hưu", 225, Boss, "#1F4E5F", 120.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("vuong_song", "Vương Song", 226, Boss, "#2B2A30", 115.0, "fx_mon_bua_bay", 1.0, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("phi_dieu", "Phí Diệu", 230, Boss, "#5A2E8F", 125.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("vo_duong_phi_quan", "Vô Đương Phi Quân", 233, Normal, "#2E8B57", 150.0, "", 1.0, 1.1,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("vuon_nui", "Vượn Núi", 261, Normal, "#6E6A62", 165.0, "", 1.0, 1.1,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("tu_chat", "Từ Chất", 270, Elite, "#8C2F2F", 130.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("huyen_thiet", 0.3, 1, 1)])),
            mon("gia_cat_tu", "Gia Cát Tự", 276, Elite, "#2B2A30", 120.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("huyen_thiet", 0.3, 1, 1)])),
            mon("tien_ti_ky", "Kỵ Xạ Tiên Ti", 238, Normal, "#8C6A3A", 175.0, "fx_mon_mui_ten", 0.9, 1.0,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("cao_cau_ly_binh", "Lính Cao Câu Ly", 248, Normal, "#6B4A22", 130.0, "", 1.1, 1.05,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("cong_ton_uyen", "Công Tôn Uyên", 251, Boss, "#5A2E8F", 115.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("ti_dien", "Ti Diễn", 251, Boss, "#8C2F2F", 120.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("vi_cung", "Vị Cung", 258, Boss, "#B03A2E", 120.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("han_tong", "Hàn Tông", 266, Boss, "#4F6B7A", 120.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("dang_trung", "Đặng Trung", 277, Boss, "#6E4A2E", 125.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("su_toan", "Sư Toản", 277, Boss, "#2B2A30", 120.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("tan_bo_binh", "Bộ Binh Nhà Tấn", 279, Normal, "#8C2F2F", 125.0, "", 1.1, 1.05,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("tan_ky_binh", "Kỵ Binh Nhà Tấn", 280, Normal, "#8C2F2F", 175.0, "", 1.2, 1.1,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            // Sử Ký 255–280 (trước là quái tạm)
            mon("vuong_kinh", "Vương Kinh", 274, Elite, "#3A4F7A", 120.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("huyen_thiet", 0.3, 1, 1)])),
            mon("nhac_lam", "Nhạc Lâm", 269, Boss, "#5A4A2E", 120.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("tu_ma_tru", "Tư Mã Trụ", 272, Elite, "#2B2A30", 125.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 0.5, 1, 1), ("da_cuong_hoa_cao", 0.6, 1, 2), ("huyen_thiet", 0.3, 1, 1)])),
            mon("thu_co_nang", "Thụ Cơ Năng", 296, Boss, "#7A5A2E", 160.0, "", 1.1, 1.05,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("ton_ham", "Tôn Hâm", 299, Boss, "#B03A2E", 120.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("duong_trieu", "Dương Triệu", 289, Boss, "#8C2F2F", 125.0, "", 1.0, 1.0,
                dr(&[("ruong_p6", 1.0, 1, 2), ("manh_than_binh", 0.5, 1, 1), ("huyen_thiet", 1.0, 3, 5), ("da_cuong_hoa_cao", 1.0, 3, 4)])),
            mon("chuy_sat_ngam", "Chùy Sắt Ngầm", 288, Normal, "#5A5A5A", 40.0, "", 1.4, 0.8,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
            mon("lau_thuyen", "Lâu Thuyền Đông Ngô", 299, Normal, "#6E4A2E", 60.0, "fx_mon_mui_ten", 1.8, 1.0,
                dr(&[("quang_sat", 0.3, 1, 3), ("huyen_thiet", 0.05, 1, 1), ("da_cuong_hoa_cao", 0.06, 1, 1), box6(0.02)])),
        ];
        for mut m in mons {
            m.skill_fx = match m.id.as_str() {
                "truong_giac" => "fx_mon_set",
                "truong_bao" => "fx_mon_gio_cat",
                "truong_luong" => "fx_mon_dap_dat",
                "lu_bo" | "nhan_luong" | "ha_hau_uyen" => "fx_hoanh_tao",
                "truong_nhiem" => "fx_tien_vu",
                "hua_chu" => "fx_mon_dap_dat",
                "tran_cung" => "fx_mon_gio_cat",
                "son_tac_dau_muc" | "thap_thuong_thi" | "quan_hoi" | "nghiem_bach_ho" | "nguu_kim" | "tran_ung" | "kim_toan" | "hinh_dao_vinh" | "tao_hong" | "thanh_nghi" | "chu_thien" | "duong_hoai" | "chu_quang" | "truong_cap" | "ly_di" | "phung_tap" | "thuong_dieu" | "manh_hoach" | "truong_uc" | "moc_loc" | "ngot_dot_cot" | "manh_dat" | "han_duc" | "tao_huu" | "vuong_song" | "phi_dieu" | "tu_chat" | "gia_cat_tu" | "cong_ton_uyen" | "ti_dien" | "vi_cung" | "han_tong" | "dang_trung" | "su_toan" | "duong_trieu" | "ho_xa_nhi" | "thuan_vu_quynh" | "vien_dam" | "cao_can" | "tran_tuu" | "khan_vang_ky_binh" | "hoa_hung" | "ly_giac" | "cao_thuan" | "van_su" | "vien_thuat" | "vien_thieu" | "ha_hau_don" | "tao_thao" | "tao_thao_han_trung" => "fx_boss_slam",
                _ => "",
            }
            .into();
            m.cast = match m.id.as_str() {
                "khan_vang_phu_thuy" => "fx_mon_bua_no",
                "truong_giac" => "fx_mon_set",
                "hoan_quan" => "fx_mon_doc",
                "lu_bo" | "hoa_cong_o_sao" | "vien_thieu" => "fx_mon_lua_no",
                "phuong_si_vien_thuat" | "tran_cung" => "fx_mon_kim_phu_no",
                "giao_long" => "fx_mon_thuy_long_cot",
                "tao_thao" | "tao_thao_han_trung" => "fx_mon_lua_no",
                _ => "",
            }
            .into();
            m.summon = match m.id.as_str() {
                "dao_si_hoang_can" | "truong_bao" => "quy_binh_phu_chu",
                "lu_bo" => "tay_luong_ky",
                "vien_thuat" => "quan_vien_thuat",
                "muu_si_vien_gia" => "ha_bac_kich_binh",
                "vien_thieu" => "tien_dang_no_thu",
                "tao_thao" => "thiet_lien_binh",
                "tao_thao_han_trung" => "ho_ve_quan",
                _ => "",
            }
            .into();
            m.heal = m.id == "muu_si_vien_gia";
            m.explode = m.id == "hoa_thuyen_cam_tu";
            m.stealth = matches!(m.id.as_str(), "phuc_binh_dinh_quan" | "thich_khach");
            if m.id == "tran_gam_thuc_son" {
                m.poison = true;
            }
            m.poison = matches!(m.id.as_str(), "ran_dam_lay" | "hoan_quan");
            self.monsters.insert(m.id.clone(), m);
        }
    }

    pub(super) fn gd2_npcs(&mut self) {
        let all = crate::mapgen::V2_NPCS.iter().chain(crate::mapgen::V3_NPCS).chain(crate::mapgen::V4_NPCS).chain(crate::mapgen::V5_NPCS).chain(crate::mapgen::V6_NPCS).chain(crate::mapgen::V7_NPCS);
        for n in all {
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
        for (id, lv) in [("tho_ren_tc", 60u32), ("tho_ren_qd", 90), ("tho_ren_td", 120), ("tho_ren_gm", 150), ("tho_ren_gm", 170)] {
            let mut f = crate::gear::shop_list(self, lv);
            f.extend(crate::gear::shop_list(self, lv + 10));
            f.push("da_cuong_hoa".into());
            f.push("da_cuong_hoa_cao".into());
            self.shops.push((id.into(), f));
        }
        for id in ["quan_nhu_tc", "quan_nhu_qd", "quan_nhu_td", "quan_nhu_gm"] {
            self.shops.push((id.into(), ["binh_hp", "binh_hp2", "binh_mp", "thuoc_giai_doc"].iter().map(|s| s.to_string()).collect()));
        }
        self.shops.push(("quan_nhu_tt".into(), ["binh_hp", "binh_hp2", "binh_mp", "thuoc_giai_doc"].iter().map(|s| s.to_string()).collect()));
        // Trạm dịch: (map trung tâm vùng, tên, cấp tối thiểu, nhiệm vụ phải xong)
        self.travel = vec![
            ("trac_quan".into(), "Thành Trác Quận".into(), 1, None),
            (crate::mapgen::V2_HUB.into(), "Quảng Tông — Doanh trại Lư Thực".into(), 12, Some("q8".into())),
            (crate::mapgen::V3_HUB.into(), "Toan Táo — Doanh trại Liên quân".into(), 30, Some("q2_10".into())),
            (crate::mapgen::V4_HUB.into(), "Thành Từ Châu".into(), 60, Some("q3_11".into())),
            (crate::mapgen::V5_HUB.into(), "Quan Độ — Doanh trại Tào".into(), 90, Some("q4_11".into())),
            (crate::mapgen::V6_HUB.into(), "Thành Tân Dã".into(), 120, Some("q5_11".into())),
            (crate::mapgen::V7_HUB.into(), "Gia Manh Quan".into(), 150, Some("q6_12".into())),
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
        // ---- vùng 3 → 4, vùng 4, vùng 5 (sinh từ docs/KICH_BAN_NHIEM_VU.md)
        self.q("q3_12", "Từ Châu cầu viện", "luu_bi_tt", "talk", "dao_khiem", 1, 60, Some("q3_11"), "talk", &[],
            "Tào Tháo kéo quân đánh Từ Châu báo thù cha, giết dân như ngả rạ. Đào Cung Tổ cầu cứu. Ngươi đi trước.",
            "Đào Khiêm: \"Lưu sứ quân đến rồi sao? Trời chưa bỏ dân Từ Châu.\"");
        self.q("q4_01", "Thủy tặc sông Hoài", "dao_khiem", "kill", "thuy_tac_hoai_ha", 30, 60, Some("q3_12"), "kill", &[],
            "Nhân lúc Tào binh tràn vào, thủy tặc sông Hoài cướp thuyền lương. Dân Từ Châu sắp chết đói.",
            "Thuyền lương đã cập bến. Lão phu đội ơn.");
        self.q("q4_02", "Ba lần nhường Từ Châu", "dao_khiem", "talk", "luu_bi_tc", 1, 63, Some("q4_01"), "talk", &[("ngua_o", 1)],
            "Lão phu già yếu, con cái bất tài. Ngươi nói giúp với Huyền Đức: Từ Châu này, xin người nhận cho.",
            "Lưu Bị: \"Ta nhận Từ Châu là bất nghĩa… Nhưng nếu không nhận, dân Từ Châu ai che chở? Thôi, ta nhận.\"");
        self.q("q4_03", "Cá sấu ăn người", "mi_truc", "collect", "rang_ca_sau", 12, 65, Some("q4_02"), "kill", &[("ruong_p3", 1)],
            "Bến Hoài có cá sấu kéo người xuống nước. Nhà họ Mi trả hậu cho mỗi chiếc răng.",
            "Bến sông yên rồi, thương thuyền lại qua lại. Ngươi là ân nhân của nhà họ Mi.");
        self.q("q4_04", "Đạo tặc Mang Đãng", "luu_bi_tc", "kill", "dao_tac_mang_dang", 30, 68, Some("q4_03"), "kill", &[],
            "Núi Mang Đãng là đất cũ của Hán Cao Tổ, giờ thành ổ đạo tặc. Dẹp đi, để thương lộ thông suốt.",
            "Đường núi đã an. Nghe nói Lữ Bố đang đến xin nương nhờ…");
        self.q("q4_05", "Rượu hỏng việc", "truong_phi_tc", "collect", "vo_ruou", 10, 71, Some("q4_04"), "kill", &[],
            "Ta… ta say, đánh Tào Báo, hắn mở cổng cho Lữ Bố. Từ Châu mất là tại ta. Kỵ binh Tịnh Châu còn chở rượu của hắn đi khắp núi. Đập hết! Từ nay ta không uống nữa!",
            "… Thôi, uống chén cuối, thề lần này là chén cuối.");
        self.q("q4_06", "Bắn kích viên môn", "luu_bi_tc", "kill", "quan_vien_thuat", 30, 74, Some("q4_05"), "kill", &[],
            "Viên Thuật sai Kỷ Linh đánh ta. Lữ Bố bắn một mũi tên trúng cán kích ngoài trăm bước để giảng hòa, nhưng quân Viên vẫn quấy phá. Đuổi chúng đi.",
            "Lữ Bố mạnh thật, nhưng lòng hắn như gió. Không thể tin.");
        self.q("q4_07", "Hãm Trận Doanh", "quan_vu_tc", "kill", "ham_tran_doanh", 30, 77, Some("q4_06"), "kill", &[],
            "Hãm Trận Doanh của Cao Thuận chỉ bảy trăm người mà đánh đâu thắng đó. Đánh vỡ đội hình của chúng.",
            "Đội hình đã loạn. Cao Thuận sẽ phải tự ra mặt.");
        self.q("q4_08", "Cao Thuận", "quan_vu_tc", "kill", "cao_thuan", 1, 80, Some("q4_07"), "elite", &[("ruong_p3", 1)],
            "Cao Thuận trung với Lữ Bố, không bao giờ uống rượu, không nhận quà. Kẻ như vậy đáng kính, nhưng phải đánh.",
            "Hắn bị trói vẫn không cúi đầu. Tiếc thay.");
        self.q("q4_09", "Nước ngập Hạ Phì", "luu_bi_tc", "kill", "tran_cung", 1, 83, Some("q4_08"), "elite", &[],
            "Tào Tháo khơi sông Nghi, sông Tứ cho nước ngập Hạ Phì. Trần Cung vẫn giữ thành bày mưu. Phá mưu hắn, thành sẽ vỡ.",
            "Lữ Bố bị chính thủ hạ trói nộp ở Bạch Môn Lâu. Vô địch thiên hạ… mà chết vì không ai tin.");
        self.q("q4_10", "Phương sĩ Thọ Xuân", "tran_dang", "kill", "phuong_si_vien_thuat", 30, 86, Some("q4_09"), "kill", &[],
            "Viên Thuật nuôi phương sĩ đoán điềm trời, nói hắn có mệnh làm vua. Phá đám phương sĩ trước, lòng quân hắn sẽ lung lay.",
            "Đến phương sĩ của hắn cũng bỏ chạy. Ngụy đế sắp hết thời.");
        self.q("q4_11", "Ngụy Đế Thọ Xuân", "luu_bi_tc", "kill", "vien_thuat", 1, 88, Some("q4_10"), "boss", &[("ruong_p3", 2), ("manh_than_binh", 1)],
            "Viên Công Lộ cầm Ngọc tỷ xưng đế, hoang dâm vô độ, dân Hoài Nam đói chết đầy đường. Ta chặn đường hắn, ngươi đánh thẳng vào cung.",
            "Hắn chạy rồi, khát nước đòi mật ong cũng không có… Ngọc tỷ đã về triều.");
        self.q("q4_12", "Ba anh em thất tán", "mi_truc", "talk", "quan_vu_qd", 1, 90, Some("q4_11"), "talk", &[],
            "Tào Tháo phá Từ Châu, chúa công chạy sang Viên Thiệu, Dực Đức không rõ tung tích. Quan tướng quân đang ở doanh trại Quan Độ… bên phía Tào. Ngươi đến tìm ngài.",
            "Quan Vũ: \"Ta hàng Hán, không hàng Tào. Khi biết tin đại ca, ta sẽ đi ngay.\"");
        self.q("sp4_1", "Hàng của nhà họ Mi", "mi_truc", "gather", "quang_dong", 20, 66, None, "side", &[],
            "Nhà ta cần đồng đúc tiền. Mỏ quanh sông Hoài còn nhiều.",
            "");
        self.q("sp4_2", "Lang kỵ Tịnh Châu", "tran_dang", "kill", "tinh_chau_lang_ky", 25, 72, None, "side", &[],
            "Kỵ binh Tịnh Châu của Lữ Bố cướp làng. Ta với ngươi lập công, ngày sau dễ nói chuyện với Tào công.",
            "");
        self.q("qd4_1", "Giữ bến Hoài", "truong_phi_tc", "kill", "thuy_tac_hoai_ha", 30, 62, None, "repeat", &[],
            "Thủy tặc lại đến! Lần này ta tỉnh, đi cùng ngươi!",
            "");
        self.q("qd4_2", "Tàn quân Hạ Bi", "quan_vu_tc", "kill", "ham_tran_doanh", 30, 78, None, "repeat", &[],
            "Tàn binh Hãm Trận còn lẩn trong đồng ngập. Dẹp nốt.",
            "");
        self.q("q5_01", "Kích binh Hà Bắc", "quan_vu_qd", "kill", "ha_bac_kich_binh", 30, 90, Some("q4_12"), "kill", &[],
            "Mười vạn quân Viên Thiệu đã vượt sông, vây Bạch Mã. Đẩy tiền quân của chúng lùi lại.",
            "Quân Hà Bắc đông nhưng loạn. Nhan Lương là tướng giữ tiền quân.");
        self.q("q5_02", "Nỏ Tiên Đăng", "quan_vu_qd", "kill", "tien_dang_no_thu", 30, 93, Some("q5_01"), "kill", &[],
            "Nỏ thủ Tiên Đăng bắn một loạt che kín trời. Phá đội nỏ, ta mới xông vào được.",
            "Đội nỏ tan rồi. Ta thấy cờ của Nhan Lương.");
        self.q("q5_03", "Trảm Nhan Lương", "quan_vu_qd", "kill", "nhan_luong", 1, 96, Some("q5_02"), "elite", &[("ruong_p4", 1)],
            "Ta phải trả ơn Tào công một lần, rồi mới đi được. Mở đường cho ta đến dưới cờ Nhan Lương.",
            "Giữa muôn quân lấy đầu thượng tướng, dễ như lấy đồ trong túi. Ơn đã trả một phần.");
        self.q("q5_04", "Kỵ binh Ô Hoàn", "quan_vu_qd", "kill", "o_hoan_ky", 30, 101, Some("q5_03"), "kill", &[],
            "Viên Thiệu mượn kỵ binh Ô Hoàn, vừa chạy vừa bắn. Đánh chúng ở bến Diên Tân.",
            "Kỵ Ô Hoàn rút về Bắc. Văn Sửu tự dẫn quân đến báo thù cho Nhan Lương.");
        self.q("q5_05", "Văn Sửu", "quan_vu_qd", "kill", "van_su", 1, 104, Some("q5_04"), "elite", &[("ruong_p4", 1)],
            "Văn Sửu ngang tài Nhan Lương. Lần này đánh xong, ơn Tào công ta trả đủ.",
            "Ơn đã trả đủ… Ngươi nghe chưa? Có tin đại ca ở bên Viên Thiệu!");
        self.q("q5_06", "Treo ấn gói vàng", "quan_vu_qd", "talk", "tao_thao_qd", 1, 106, Some("q5_05"), "talk", &[],
            "Ta treo ấn, gói vàng, xin từ biệt Tào công. Ngươi mang thư này đến cho ngài. Còn trận Quan Độ… ngươi giúp Văn Viễn đánh đến cùng, rồi đến Tân Dã tìm ta.",
            "Tào Tháo: \"Vân Trường đi thật sao… Người ta ai cũng có chủ của mình. Cho đi. Kẻ nào chặn đường, giết không tha.\"");
        self.q("q5_07", "Hứa Du hiến kế", "truong_lieu", "talk", "hua_du", 1, 107, Some("q5_06"), "talk", &[],
            "Có kẻ tự xưng là bạn cũ của Tào công, chân không giày chạy sang trại ta. Ngươi tiếp hắn xem sao.",
            "Hứa Du: \"Lương thảo mười vạn quân Viên đều chứa ở Ô Sào. Đốt Ô Sào, quân Viên tự tan.\"");
        self.q("q5_08", "Đốt Ô Sào", "truong_lieu", "kill", "hoa_cong_o_sao", 30, 108, Some("q5_07"), "kill", &[],
            "Lính giữ kho Ô Sào mang dầu, ném lửa vào kẻ đến gần. Hạ chúng, ta sẽ đốt kho.",
            "Lửa Ô Sào cháy đỏ cả trời! Quân Viên đói rồi.");
        self.q("q5_09", "Binh thư Viên gia", "tuan_du", "collect", "binh_thu_vien_gia", 12, 111, Some("q5_08"), "kill", &[("ruong_p4", 1)],
            "Mưu sĩ Viên gia có Điền Phong, Thư Thụ, kế nào cũng hay, chỉ tiếc chủ không nghe. Thu binh thư của chúng về đây.",
            "Điền Phong bảo đừng đánh, Viên Thiệu bỏ tù. Có mưu sĩ giỏi mà không dùng, thua là phải.");
        self.q("q5_10", "Gấu tuyết Bắc địa", "truong_lieu", "collect", "long_gau_tuyet", 12, 115, Some("q5_09"), "kill", &[],
            "Lên Bắc trời rét cắt da. Lấy lông gấu tuyết may áo cho quân, rồi mới đánh thành Nghiệp.",
            "Áo đủ ấm. Thành Nghiệp đã ở trước mặt.");
        self.q("q5_11", "Bốn đời tam công", "truong_lieu", "kill", "vien_thieu", 1, 118, Some("q5_10"), "boss", &[("ruong_p4", 2), ("manh_than_binh", 1)],
            "Viên Bản Sơ nhà bốn đời làm tam công, giờ chỉ còn thành Nghiệp. Hạ hắn, Hà Bắc yên.",
            "Tào Tháo: \"Bản Sơ ơi, thuở nhỏ chúng ta cùng nhau trộm cô dâu…\" — Trương Liêu: \"Vân Trường có thư: ngài đã gặp lại Lưu sứ quân ở Nhữ Nam, nay về Tân Dã.\"");
        self.q("sp5_1", "Đại kích sĩ", "truong_lieu", "kill", "dai_kich_si", 30, 100, None, "side", &[],
            "Đại kích sĩ của Viên cầm kích dài, đánh một phát bay ba người. Học cách tránh rồi hạ chúng.",
            "");
        self.q("sp5_2", "Quá ngũ quan", "quan_vu_qd", "gather", "quang_sat", 25, 105, None, "side", &[],
            "Đường qua năm cửa ải dài lắm. Đào sắt rèn thêm móng ngựa cho xe tẩu tẩu.",
            "");
        self.q("qd5_1", "Giữ Bạch Mã", "truong_lieu", "kill", "ha_bac_kich_binh", 30, 92, None, "repeat", &[],
            "Quân Hà Bắc lại kéo đến Bạch Mã. Đi với ta.",
            "");
        self.q("qd5_2", "Lửa Ô Sào", "tuan_du", "kill", "hoa_cong_o_sao", 30, 108, None, "repeat", &[],
            "Tàn quân Ô Sào còn giữ mấy kho nhỏ. Đốt nốt.",
            "");
        // ---- vùng 5 → 6, vùng 6, vùng 7 (sinh từ docs/KICH_BAN_NHIEM_VU.md)
        self.q("q5_12", "Đến Tân Dã", "truong_lieu", "talk", "luu_bi_td", 1, 120, Some("q5_11"), "talk", &[],
            "Ngươi giúp ta nhiều, ta không giữ. Đi Tân Dã đi, Vân Trường đang chờ.",
            "Lưu Bị: \"Ngươi còn sống! Ba anh em ta lại đoàn tụ… chỉ thiếu một người bày mưu.\"");
        self.q("q6_01", "Ngọa Long chưa dậy", "luu_bi_td", "talk", "dong_tu_long_trung", 1, 120, Some("q5_12"), "talk", &[],
            "Từ Thứ nói ở Long Trung có Ngọa Long, được người ấy thì được thiên hạ. Ta đã đến hai lần không gặp. Ngươi đi trước xem.",
            "Đồng tử: \"Tiên sinh đang ngủ trưa. Khách cứ đứng chờ.\" — Lưu Bị, sau khi về: \"Lần thứ ba, ta tự đứng chờ đến khi người dậy.\"");
        self.q("q6_02", "Long Trung đối", "luu_bi_td", "talk", "gia_cat_luong", 1, 121, Some("q6_01"), "talk", &[("ruong_p5", 1)],
            "Tuyết rơi cũng phải đi. Ngươi theo ta lần nữa.",
            "Gia Cát Lượng: \"Phía Bắc nhường Tào Tháo thiên thời, phía Đông nhường Tôn Quyền địa lợi, tướng quân chiếm nhân hòa: lấy Kinh Châu, rồi Ích Châu. Thế chân vạc sẽ thành.\"");
        self.q("q6_03", "Phóng hỏa Bác Vọng", "gia_cat_luong_td", "kill", "thanh_chau_binh", 30, 122, Some("q6_02"), "kill", &[],
            "Hạ Hầu Đôn dẫn mười vạn quân đến. Đường Bác Vọng hẹp, hai bên lau sậy khô. Dọn bớt quân tiền tiêu, chờ gió nổi.",
            "Quan Vũ: \"Thằng nhãi mới ra núi mà sai được cả ta…\"");
        self.q("q6_04", "Hạ Hầu Đôn", "gia_cat_luong_td", "kill", "ha_hau_don", 1, 126, Some("q6_03"), "elite", &[],
            "Lửa đã cháy. Hạ Hầu Đôn rút mũi tên ra, nuốt luôn con mắt, vẫn xông lên. Hạ được hắn, quân Tào phải lui.",
            "Quan Vũ: \"Khổng Minh quả thật là anh kiệt.\"");
        self.q("q6_05", "Dắt dân qua Trường Bản", "luu_bi_td", "kill", "ho_bao_ky", 30, 129, Some("q6_04"), "kill", &[],
            "Mười vạn dân theo ta, ngày đi chỉ mười dặm. Hổ Báo Kỵ của Tào đã đuổi kịp. Chặn chúng lại!",
            "Dân bỏ ta thì được, ta không bỏ dân.");
        self.q("q6_06", "Thất tiến thất xuất", "luu_bi_td", "talk", "trieu_van_truong_ban", 1, 131, Some("q6_05"), "talk", &[],
            "Phu nhân và A Đẩu lạc giữa loạn quân! Tử Long đã quay lại tìm. Ngươi vào trận giúp hắn.",
            "Triệu Vân: \"Ấu chúa đây! Bảy lần xông vào, bảy lần ra… Đường về nhờ ngươi mở!\"");
        self.q("q6_07", "Cầu Trường Bản", "truong_phi_td", "kill", "hua_chu", 1, 134, Some("q6_06"), "elite", &[("ruong_p5", 1)],
            "Ta đứng trên cầu, ngươi chặn Hứa Chử bên này. Hắn là hổ tướng của Tào, đừng khinh.",
            "Trương Phi: \"Ta là Trương Dực Đức đây! Kẻ nào dám ra quyết tử!\" — quân Tào lùi ba dặm, cầu đứt.");
        self.q("q6_08", "Thủy trại Giang Lăng", "gia_cat_luong_td", "kill", "cung_thu_chien_thuyen", 30, 137, Some("q6_07"), "kill", &[],
            "Tào Tháo chiếm Giang Lăng, có cả thủy quân Kinh Châu. Ta sang Đông Ngô thuyết Tôn Quyền. Ngươi đánh mạn thuyền phía Bắc, làm chúng rối.",
            "Đông Ngô đã chịu liên minh. Chu Công Cẩn lại muốn làm khó ta: mười ngày phải có mười vạn mũi tên.");
        self.q("q6_09", "Thuyền cỏ mượn tên", "gia_cat_luong_td", "collect", "mui_ten_tao", 20, 139, Some("q6_08"), "kill", &[],
            "Ba ngày là đủ. Đêm sương mù, ta cho thuyền cỏ đánh trống. Ngươi nhặt tên rơi trên thuyền giặc cho đủ số.",
            "Mười vạn mũi tên, đa tạ Thừa tướng đã gửi.");
        self.q("q6_10", "Giao long khuấy sông", "gia_cat_luong_td", "kill", "giao_long", 20, 141, Some("q6_09"), "kill", &[],
            "Dưới Trường Giang có giao long, thuyền ta bị lật mấy chiếc. Trừ chúng trước khi hỏa công.",
            "Sông đã yên. Chỉ còn thiếu một trận gió.");
        self.q("q6_11", "Mượn gió Đông", "gia_cat_luong_td", "talk", "that_tinh_dan", 1, 144, Some("q6_10"), "talk", &[],
            "Muốn phá Tào phải dùng lửa, mọi việc đã sẵn, chỉ thiếu gió Đông. Ngươi canh Thất Tinh Đàn cho ta.",
            "Gió Đông nổi rồi! Hoàng Cái, thả hỏa thuyền!");
        self.q("q6_12", "Hỏa thiêu Xích Bích", "gia_cat_luong_td", "kill", "tao_thao", 1, 147, Some("q6_11"), "boss", &[("ruong_p5", 2), ("manh_than_binh", 1)],
            "Bàng Thống đã khuyên Tào xích thuyền liền nhau. Một mồi lửa, tám mươi vạn quân thành tro. Lên kỳ hạm, đánh thẳng vào Tào Tháo!",
            "Tào Tháo chạy về đường Hoa Dung… Vân Trường, ta biết ngươi sẽ tha hắn. Ơn cũ rồi cũng phải trả.");
        self.q("q6_13", "Lưu Chương mời vào Thục", "gia_cat_luong_td", "talk", "bang_thong", 1, 150, Some("q6_12"), "talk", &[],
            "Lưu Chương ở Ích Châu mời chúa công vào đánh Trương Lỗ. Sĩ Nguyên đi cùng chúa công. Ngươi đến Gia Manh Quan gặp hắn.",
            "Bàng Thống: \"Ngọa Long, Phượng Sồ, được một người là đủ yên thiên hạ. Ta là Phượng Sồ đây.\"");
        self.q("sp6_1", "Thủy quân Kinh Châu", "tu_thu", "kill", "thuy_quan_kinh_chau", 30, 124, None, "side", &[],
            "Thủy quân Kinh Châu theo Thái Mạo hàng Tào. Đánh chúng trước khi chúng dạy Tào đánh thủy.",
            "");
        self.q("sp6_2", "Thiết liên binh", "gia_cat_luong_td", "kill", "thiet_lien_binh", 30, 133, None, "side", &[],
            "Bộ binh giáp xích của Tào đi đến đâu như tường đến đó. Tìm khe hở mà đánh.",
            "");
        self.q("qd6_1", "Hỏa thuyền cảm tử", "trieu_van_td", "kill", "hoa_thuyen_cam_tu", 25, 145, None, "repeat", &[],
            "Tàn quân Tào thả thuyền lửa ngược lại đốt ta. Chặn chúng trước khi cập bến.",
            "");
        self.q("qd6_2", "Hổ Báo Kỵ", "truong_phi_td", "kill", "ho_bao_ky", 30, 130, None, "repeat", &[],
            "Hổ Báo Kỵ còn lảng vảng ở Trường Bản. Lần này ta không để chúng thoát!",
            "");
        self.q("q7_01", "Quân Ích Châu trở mặt", "bang_thong", "kill", "ich_chau_binh", 30, 150, Some("q6_13"), "kill", &[],
            "Lưu Chương nghe lời gièm, đóng cửa ải với ta. Đã vậy thì đánh vào Thành Đô.",
            "Quân Thục yếu mà đất hiểm. Phải nhanh trước khi chúng giữ được ải.");
        self.q("q7_02", "Nỏ Lạc Thành", "bang_thong", "kill", "no_thu_lac_thanh", 30, 153, Some("q7_01"), "kill", &[],
            "Lạc Thành có nỏ thủ giữ trên thành. Ta đi đường tắt qua dốc núi phía Nam, ngươi đánh nỏ thủ phía Bắc cho ta.",
            "Chúa công thấy ngựa ta xấu, đổi cho ta con ngựa trắng của người… Đi thôi.");
        self.q("q7_03", "Phượng rơi", "gia_cat_luong_gm", "kill", "truong_nhiem", 1, 156, Some("q7_02"), "elite", &[("ruong_p6", 1)],
            "Sĩ Nguyên… trúng phục tên ở dốc Phượng Rơi. Trương Nhiệm tưởng người cưỡi ngựa trắng là chúa công. Báo thù cho Sĩ Nguyên.",
            "Trương Nhiệm thà chết không hàng. Kẻ trung như vậy, chôn cất cho tử tế. … Phượng Sồ ơi.");
        self.q("q7_04", "Vượt Ba Thục", "truong_phi_gm", "kill", "bao_den_ba_thuc", 25, 158, Some("q7_03"), "kill", &[],
            "Quân sư bảo ta đi đường Ba Thục, đừng hấp tấp. Rừng có báo đen rình người. Dọn đường cho quân ta.",
            "Ta bắt được lão tướng Nghiêm Nhan, lão chửi ta không sợ chết. Ta cởi trói, mời lão ngồi ghế trên. Ha! Ta cũng biết dùng mưu đấy!");
        self.q("q7_05", "Trăn gấm Thục Sơn", "truong_phi_gm", "collect", "da_tran_gam", 12, 162, Some("q7_04"), "kill", &[],
            "Trong rừng có trăn to quấn chết cả ngựa. Lấy da về làm yên ngựa cho kỵ binh vượt núi.",
            "Yên da trăn bền lắm, đi núi không trượt.");
        self.q("q7_06", "Thành Đô mở cửa", "gia_cat_luong_gm", "talk", "su_gia_luu_chuong", 1, 164, Some("q7_05"), "talk", &[("ruong_p6", 1)],
            "Thành Đô bị vây, Lưu Chương cho sứ giả ra. Ngươi tiếp hắn, nói chúa công không giết dân Thục.",
            "Sứ giả: \"Chúa ta nói: cha con ta ở Ích Châu hai mươi năm, chưa làm ơn gì cho dân, nay lại để dân chết vì ta… Mở cửa thành.\"");
        self.q("q7_07", "Hán Trung báo động", "phap_chinh", "kill", "nguy_binh_han_trung", 30, 166, Some("q7_06"), "kill", &[],
            "Tào Tháo đã lấy Hán Trung, Hạ Hầu Uyên đóng ở Định Quân Sơn. Hán Trung là cửa ngõ của Thục, không giữ thì mất cả Ích Châu.",
            "Quân Ngụy đã lùi về chân núi. Định Quân Sơn ở ngay trước mặt.");
        self.q("q7_08", "Phục binh trên núi", "hoang_trung", "kill", "phuc_binh_dinh_quan", 30, 169, Some("q7_07"), "kill", &[],
            "Người ta bảo ta già. Ta bảy mươi tuổi còn kéo được cung hai thạch. Dọn phục binh trên sườn núi, ta chiếm đỉnh núi đối diện.",
            "Đỉnh núi là của ta. Từ đây nhìn rõ trại Hạ Hầu Uyên.");
        self.q("q7_09", "Lấy nhàn chờ mệt", "hoang_trung", "kill", "ha_hau_uyen", 1, 172, Some("q7_08"), "elite", &[],
            "Pháp Chính phất cờ hồng là lúc quân Ngụy mệt nhất. Ta xông xuống, ngươi chặn kỵ binh của Hạ Hầu Uyên!",
            "Đầu Hạ Hầu Uyên đây! Ai bảo Hoàng Hán Thăng già?");
        self.q("q7_10", "Hổ Vệ Quân", "gia_cat_luong_gm", "kill", "ho_ve_quan", 30, 175, Some("q7_09"), "kill", &[],
            "Tào Tháo tự dẫn Hổ Vệ đến Hán Trung báo thù. Hổ Vệ là cận vệ của hắn, mỗi người địch mười.",
            "Cận vệ đã tan. Tào Tháo không còn chỗ dựa.");
        self.q("q7_11", "Gân gà", "gia_cat_luong_gm", "kill", "tao_thao_han_trung", 1, 178, Some("q7_10"), "boss", &[("ruong_p6", 2), ("manh_than_binh", 1)],
            "Tào Mạnh Đức đã già, đánh mãi không thắng, ăn không ngon, bỏ thì tiếc. Hạ hắn ở Hán Trung, giang sơn ba nước sẽ định.",
            "Tào Tháo: \"Gân gà… gân gà. Lui quân!\" — Gia Cát Lượng: \"Hán Trung đã về tay ta.\"");
        self.q("q7_12", "Hán Trung Vương", "luu_bi_gm", "talk", "luu_bi_gm", 1, 180, Some("q7_11"), "talk", &[],
            "Mọi người đều về Hán Trung, ta có lời muốn nói.",
            "Lưu Bị: \"Từ ngày ở Trác Quận đến nay đã ba mươi lăm năm. Hôm nay ta lên ngôi Hán Trung Vương, phong Quan, Trương, Triệu, Mã, Hoàng làm Ngũ Hổ Tướng. Còn ngươi, người vô danh ngày ấy trước bảng cáo thị… nay là Anh Hùng Tam Quốc.\"");
        self.q("sp7_1", "Mộ Phượng Sồ", "gia_cat_luong_gm", "gather", "thao_duoc", 20, 157, None, "side", &[],
            "Hái hoa cỏ Lạc Phượng Pha đặt lên mộ Sĩ Nguyên.",
            "");
        self.q("sp7_2", "Huyền Thiết Thục Sơn", "tho_ren_gm", "gather", "huyen_thiet", 10, 165, None, "side", &[],
            "Thục Sơn có sắt tốt nhất thiên hạ. Đào về, ta rèn binh khí Thiên Tướng.",
            "");
        self.q("qd7_1", "Giữ Định Quân Sơn", "hoang_trung", "kill", "nguy_binh_han_trung", 30, 167, None, "repeat", &[],
            "Quân Ngụy còn muốn lấy lại núi. Theo lão phu đi giữ!",
            "");
        self.q("qd7_2", "Tàn quân Hổ Vệ", "truong_phi_gm", "kill", "ho_ve_quan", 30, 176, None, "repeat", &[],
            "Hổ Vệ của Tào còn sót mấy toán. Đi săn thôi!",
            "");
        self.q("qd2_2", "Giữ yên Rừng Phù Chú", "quan_vu_qt", "kill", "quy_binh_phu_chu", 25, 25, None, "repeat", &[],
            "Bùa của chúng chưa cháy hết, quỷ binh lại dậy. Đi dẹp tiếp.", "Tốt. Nghỉ một chút rồi đi tiếp.");
    }
}
