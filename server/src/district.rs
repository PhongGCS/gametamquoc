//! Khu phố NPC Sử Ký: map có nhiều NPC Sử Ký đặt tự động được NỚI RỘNG về phía Nam (thêm dải "Khu phố"), mỗi
//! NPC quan trọng (tướng, quan, mưu sĩ…) đứng trước cửa một căn nhà riêng, NPC thường (dân, lính…) đứng ở
//! đường phố giữa các nhà — không dồn vào giữa khu an toàn.
//!
//! Dải khu phố: hàng nhà (nhà có va chạm cả thân) + đường phố ngang trước mỗi hàng, phố dọc ở `cx` nối lên map cũ
//! (bắc cầu nếu qua sông). Cổng Nam (nếu có) dời xuống mép mới; mọi cổng ở map khác dẫn tới mép Nam map này
//! (to_pos) dời theo. Dùng chung cho mọi năm: su_ky.rs xin chỗ (`Slots::take`) cho NPC không có dòng đặt tay.

use crate::data::{Data, Road, Zone};

pub const COL_STEP: f32 = 330.0;
pub const ROW_STEP: f32 = 500.0;
const X0: f32 = 330.0;
const TOP_GAP: f32 = 330.0;
const BOTTOM_PAD: f32 = 330.0;
/// Bề rộng phố dọc nối lên map cũ (= đường lớn), không đặt nhà trong khoảng ±SKIP quanh nó.
const SKIP: f32 = 300.0;
const HOUSES: [&str; 4] = ["house_1", "xinye_house", "house_3", "house_2"];

#[derive(Default)]
pub struct Slots {
    /// (x, y, quan trọng?, đã dùng)
    pub v: Vec<(f32, f32, bool, bool)>,
}

impl Slots {
    /// Chỗ trống đầu tiên đúng loại (quan trọng → trước cửa nhà; thường → ngoài phố), hết thì lấy loại kia.
    pub fn take(&mut self, important: bool) -> Option<(f32, f32)> {
        let i = self.v.iter().position(|s| !s.3 && s.2 == important).or_else(|| self.v.iter().position(|s| !s.3))?;
        self.v[i].3 = true;
        Some((self.v[i].0, self.v[i].1))
    }
}

fn cols(w: f32, cx: f32) -> Vec<f32> {
    let mut v = vec![];
    let mut x = X0;
    while x < w - X0 + 1.0 {
        if (x - cx).abs() > SKIP {
            v.push(x);
        }
        x += COL_STEP;
    }
    v
}

/// Nới map `mi` để có ≥ n_imp chỗ trước nhà và ≥ n_com chỗ ngoài phố. Trả các chỗ (toạ độ chân NPC).
pub fn build(d: &mut Data, mi: usize, n_imp: usize, n_com: usize) -> Slots {
    let (w, old_h) = (d.maps[mi].w, d.maps[mi].h);
    let id = d.maps[mi].id.clone();
    // phố dọc: x có đường tới được từ điểm vào map ở gần mép Nam cũ (ưu tiên giữa map, nơi có cổng Nam)
    let south_portal = d.maps[mi].portals.iter().position(|p| p.rect[1] > old_h - 200.0);
    let reach = {
        let m = &d.maps[mi];
        m.nav.flood(m.nav.cell_of(m.spawn.0, m.spawn.1))
    };
    let cand = [w / 2.0, w / 2.0 - 800.0, w / 2.0 + 800.0, w / 2.0 - 1600.0, w / 2.0 + 1600.0, 600.0, w - 600.0];
    let water_at = |x: f32, y: f32| d.maps[mi].water.iter().any(|r| crate::mapgen::poly_dist(x, y, &r.pts) < r.w / 2.0 + 20.0);
    let cx = if south_portal.is_some() {
        w / 2.0
    } else {
        *cand
            .iter()
            .find(|&&x| {
                // điểm nối: dưới sông (nếu có) phải tới được, hoặc bắc cầu được ngay phía trên
                (old_h as i32 - 1300..old_h as i32 - 150).step_by(30).any(|y| !water_at(x, y as f32) && d.maps[mi].nav.reach_near(&reach, x, y as f32, 60.0))
            })
            .unwrap_or(&cand[0])
    };
    let xs = cols(w, cx);
    let per = xs.len().max(1);
    let rows = n_imp.div_ceil(per).max(n_com.div_ceil(per)).max(1);
    let y0 = old_h + TOP_GAP;
    let new_h = (y0 + (rows - 1) as f32 * ROW_STEP + 150.0 + BOTTOM_PAD).round();
    let dh = new_h - old_h;
    let m = &mut d.maps[mi];
    m.h = new_h;
    for z in m.zones.iter_mut() {
        if z.poly.is_empty() && z.rect[1] <= 0.0 && z.rect[3] >= old_h {
            z.rect[3] = new_h;
        }
    }
    // sông chảy ra mép Nam cũ chảy tiếp tới mép mới (không cụt giữa khu phố)
    for r in m.water.iter_mut() {
        if let Some(&(x, y)) = r.pts.last() {
            if y >= old_h - 1.0 {
                r.pts.push((x, new_h));
            }
        }
        if let Some(&(x, y)) = r.pts.first() {
            if y >= old_h - 1.0 {
                r.pts.insert(0, (x, new_h));
            }
        }
    }
    let district = [0.0, old_h, w, dh];
    m.zones.push(Zone { name: "Khu phố".into(), rect: district, ground: "town".into(), poly: vec![] });
    // phố dọc + cầu khi cắt sông ở đoạn sát mép cũ
    let mut ys: Vec<f32> = vec![];
    for y in (old_h as i32 - 1300..old_h as i32).step_by(10) {
        if m.water.iter().any(|r| crate::mapgen::poly_dist(cx, y as f32, &r.pts) < r.w / 2.0 + 30.0) {
            ys.push(y as f32);
        }
    }
    if let (Some(a), Some(b)) = (ys.first(), ys.last()) {
        m.bridges.push([cx - 170.0, a - 40.0, 340.0, b - a + 80.0]);
    }
    let top = if ys.is_empty() { old_h - 300.0 } else { ys[0] - 120.0 };
    m.roads.push(Road { kind: "main".into(), w: 256.0, pts: vec![(cx, top), (cx, new_h)] });
    // dọn đồ trang trí / đá chắn trên phố dọc (không đụng tường thành)
    m.deco.retain(|(_, x, y)| !((x - cx).abs() < 170.0 && *y > top - 60.0));
    let mut k = 0;
    while k < m.walls.len() {
        let r = m.walls[k];
        let kind = m.wall_kinds.get(k).cloned().unwrap_or_default();
        let hit = r[0] < cx + 140.0 && r[0] + r[2] > cx - 140.0 && r[1] + r[3] > top;
        if hit && matches!(kind.as_str(), "rock" | "cliff" | "fence" | "fence_v") {
            m.walls.remove(k);
            m.wall_kinds.remove(k);
        } else {
            k += 1;
        }
    }
    // hàng nhà + phố ngang
    let mut slots = Slots::default();
    for r in 0..rows {
        let yb = y0 + r as f32 * ROW_STEP;
        let street = yb + 150.0;
        m.roads.push(Road { kind: "street".into(), w: 160.0, pts: vec![(0.0, street), (w, street)] });
        // phố ngang cắt sông (sông chảy tiếp xuống khu phố) → cầu
        let wet = |x: f32| m.water.iter().any(|rv| crate::mapgen::poly_dist(x, street, &rv.pts) < rv.w / 2.0 + 30.0);
        let mut x = 0.0;
        while x < w {
            if wet(x) {
                let x0 = x;
                while x < w && wet(x) {
                    x += 10.0;
                }
                m.bridges.push([x0 - 40.0, street - 100.0, x - x0 + 80.0, 200.0]);
            }
            x += 10.0;
        }
        for (c, &x) in xs.iter().enumerate() {
            let house = HOUSES[(c + r) % HOUSES.len()];
            m.deco.push((house.into(), x, yb));
            slots.v.push((x, yb + 52.0, true, false));
            // dân / lính đứng ngoài phố, giữa hai nhà
            let sx = x + COL_STEP / 2.0;
            if sx < w - 150.0 && (sx - cx).abs() > 150.0 {
                slots.v.push((sx, street, false, false));
            }
        }
        if r % 2 == 0 {
            m.deco.push(("lantern".into(), cx - 170.0, street - 70.0));
            m.deco.push(("lantern".into(), cx + 170.0, street - 70.0));
        }
    }
    // cổng Nam dời xuống mép mới; cổng ở map khác dẫn tới mép Nam map này dời theo
    if let Some(pi) = south_portal {
        m.portals[pi].rect[1] += dh;
    }
    if m.spawn.1 > old_h - 700.0 && south_portal.is_some() {
        m.spawn.1 += dh;
    }
    if m.safe[2] <= 0.0 {
        m.safe = district;
    }
    let npcs = crate::mapgen::npc_points(&id);
    m.build_nav(&npcs);
    for (j, o) in d.maps.iter_mut().enumerate() {
        if j == mi {
            continue;
        }
        for p in o.portals.iter_mut().filter(|p| p.to == id && p.to_pos.1 > old_h - 800.0) {
            p.to_pos.1 += dh;
        }
    }
    slots
}
