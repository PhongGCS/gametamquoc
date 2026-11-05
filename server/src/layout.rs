//! `tamquoc-server --dump-layout <out.svg>` — map layout at 1/10 scale for the artist
//! (zones, roads with true widths, river + bridges, walls, NPCs, monster camps, nodes, boss, grid every 800px).

use crate::data::Data;
use std::fmt::Write;

const S: f32 = 0.1; // scale
const LEGEND_W: f32 = 300.0;

fn ground_color(g: &str) -> &'static str {
    match g {
        "forest" => "#5E8F45",
        "hill" => "#A89A7E",
        "mine" => "#8C8579",
        "camp" => "#C8A866",
        "town" => "#B7AFA0",
        _ => "#7DB35A",
    }
}

fn node_color(k: &str) -> &'static str {
    match k {
        "quang_sat" => "#9AA3AD",
        "quang_dong" => "#C9873A",
        "cay" => "#2E6B2E",
        "thao_duoc" => "#B36BFF",
        "cay_co_thu" => "#0F4D1F",
        "mach_ngoc" => "#2E8B57",
        "huyen_thiet" => "#3A2A4A",
        "linh_chi" => "#C2321F",
        _ => "#000",
    }
}

fn wall_color(k: &str) -> &'static str {
    match k {
        "town_wall" => "#5A3A22",
        "house" => "#4F6B7A",
        "cliff" => "#6E6A62",
        "fence" => "#8A5A34",
        _ => "#6E6A62",
    }
}

fn esc(s: &str) -> String {
    s.replace('&', "&amp;").replace('<', "&lt;").replace('>', "&gt;")
}

pub fn svg(d: &Data) -> String {
    let m = &d.map;
    let (w, h) = (m.w * S, m.h * S);
    let mut o = String::new();
    let tw = w + LEGEND_W;
    let _ = writeln!(
        o,
        r#"<svg xmlns="http://www.w3.org/2000/svg" width="{tw}" height="{h}" viewBox="0 0 {tw} {h}" font-family="Be Vietnam Pro, Arial, sans-serif">"#
    );
    let _ = writeln!(o, r##"<rect x="0" y="0" width="{tw}" height="{h}" fill="#F4EEDF"/>"##);
    // base grass + zones
    let _ = writeln!(o, r#"<rect x="0" y="0" width="{w}" height="{h}" fill="{}"/>"#, ground_color("grass"));
    for z in m.zones.iter().rev() {
        let r = z.rect;
        let _ = writeln!(
            o,
            r#"<rect x="{}" y="{}" width="{}" height="{}" fill="{}" opacity="0.95"/>"#,
            r[0] * S,
            r[1] * S,
            r[2] * S,
            r[3] * S,
            ground_color(&z.ground)
        );
    }
    // grid every 800px
    let mut gx = 0.0;
    while gx <= m.w {
        let _ = writeln!(o, r##"<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="#000" stroke-opacity="0.15" stroke-width="0.6"/>"##, x = gx * S);
        let _ = writeln!(o, r##"<text x="{}" y="9" font-size="7" fill="#000" fill-opacity="0.55">{}</text>"##, gx * S + 2.0, gx as i32);
        gx += 800.0;
    }
    let mut gy = 0.0;
    while gy <= m.h {
        let _ = writeln!(o, r##"<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="#000" stroke-opacity="0.15" stroke-width="0.6"/>"##, y = gy * S);
        if gy > 0.0 {
            let _ = writeln!(o, r##"<text x="2" y="{}" font-size="7" fill="#000" fill-opacity="0.55">{}</text>"##, gy * S - 2.0, gy as i32);
        }
        gy += 800.0;
    }
    let pts = |v: &[(f32, f32)]| v.iter().map(|(x, y)| format!("{},{}", x * S, y * S)).collect::<Vec<_>>().join(" ");
    // water
    for r in &m.water {
        let _ = writeln!(o, r##"<polyline points="{}" fill="none" stroke="#2A7FA8" stroke-width="{}" stroke-linecap="round" stroke-linejoin="round"/>"##, pts(&r.pts), (r.w + 24.0) * S);
        let _ = writeln!(o, r##"<polyline points="{}" fill="none" stroke="#4FA3C7" stroke-width="{}" stroke-linecap="round" stroke-linejoin="round"/>"##, pts(&r.pts), r.w * S);
    }
    // roads (edge then fill)
    for r in &m.roads {
        let (fill, edge) = if r.kind == "street" { ("#B7AFA0", "#8C8579") } else { ("#C9A66B", "#6B4A22") };
        let _ = writeln!(o, r#"<polyline points="{}" fill="none" stroke="{edge}" stroke-width="{}" stroke-linecap="round" stroke-linejoin="round"/>"#, pts(&r.pts), (r.w + 16.0) * S);
        let _ = writeln!(o, r#"<polyline points="{}" fill="none" stroke="{fill}" stroke-width="{}" stroke-linecap="round" stroke-linejoin="round"/>"#, pts(&r.pts), r.w * S);
    }
    // bridges
    for b in &m.bridges {
        let _ = writeln!(o, r##"<rect x="{}" y="{}" width="{}" height="{}" fill="#8A5A34" stroke="#2A1A12" stroke-width="0.8"/>"##, b[0] * S, b[1] * S, b[2] * S, b[3] * S);
    }
    // walls
    for (r, k) in m.walls.iter().zip(m.wall_kinds.iter()) {
        let _ = writeln!(o, r##"<rect x="{}" y="{}" width="{}" height="{}" fill="{}" stroke="#2A1A12" stroke-width="0.5"/>"##, r[0] * S, r[1] * S, r[2] * S, r[3] * S, wall_color(k));
    }
    // monster camps
    for sp in &d.spawns {
        let md = &d.monsters[&sp.mon];
        let col = if md.boss { "#E5352B" } else { "#B8322A" };
        let r = (sp.r.max(120.0)) * S;
        let _ = writeln!(o, r#"<circle cx="{}" cy="{}" r="{r}" fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-width="0.8" stroke-dasharray="3 2"/>"#, sp.x * S, sp.y * S);
        let label = if md.boss { format!("BOSS {} lv{}", md.name, md.lv) } else { format!("{} lv{} ×{}", md.name, md.lv, sp.count) };
        let _ = writeln!(o, r##"<text x="{}" y="{}" font-size="{}" text-anchor="middle" fill="#2A1A12" font-weight="bold">{}</text>"##, sp.x * S, sp.y * S + 2.5, if md.boss { 8 } else { 6 }, esc(&label));
    }
    // nodes
    for n in &m.nodes {
        let rare = d.node_kinds.get(&n.kind).map(|k| k.rare).unwrap_or(false);
        let (x, y) = (n.x * S, n.y * S);
        if rare {
            let _ = writeln!(o, r##"<circle cx="{x}" cy="{y}" r="3.6" fill="{}" stroke="#FFD34D" stroke-width="1.4"/>"##, node_color(&n.kind));
        } else {
            let _ = writeln!(o, r##"<rect x="{}" y="{}" width="4" height="4" fill="{}" stroke="#2A1A12" stroke-width="0.4"/>"##, x - 2.0, y - 2.0, node_color(&n.kind));
        }
    }
    // npcs
    for n in &d.npcs {
        let _ = writeln!(o, r##"<circle cx="{}" cy="{}" r="3" fill="#FFD34D" stroke="#2A1A12" stroke-width="0.8"/>"##, n.x * S, n.y * S);
        let _ = writeln!(o, r##"<text x="{}" y="{}" font-size="5.5" text-anchor="middle" fill="#2A1A12">{}</text>"##, n.x * S, n.y * S - 4.5, esc(&n.name));
    }
    // spawn point
    let _ = writeln!(o, r##"<circle cx="{}" cy="{}" r="4" fill="#FFFFFF" stroke="#E5352B" stroke-width="1.5"/>"##, m.spawn.0 * S, m.spawn.1 * S);
    // zone names
    for z in &m.zones {
        let r = z.rect;
        let (cx, cy) = ((r[0] + r[2] / 2.0) * S, (r[1] + 160.0) * S + if z.ground == "town" { 0.0 } else { 6.0 });
        let _ = writeln!(o, r##"<text x="{cx}" y="{cy}" font-size="12" text-anchor="middle" font-weight="bold" fill="#2A1A12" fill-opacity="0.75">{}</text>"##, esc(&z.name));
    }
    let _ = writeln!(o, r##"<rect x="0" y="0" width="{w}" height="{h}" fill="none" stroke="#2A1A12" stroke-width="2"/>"##);

    // ---------------- legend
    let lx = w + 14.0;
    let mut ly = 22.0;
    let _ = writeln!(o, r##"<text x="{lx}" y="{ly}" font-size="14" font-weight="bold" fill="#2A1A12">{} — {}×{} px</text>"##, esc(&m.name), m.w, m.h);
    ly += 16.0;
    let _ = writeln!(o, r##"<text x="{lx}" y="{ly}" font-size="9" fill="#2A1A12">Tỉ lệ 1/10 · lưới 800px · xuất từ dữ liệu server</text>"##);
    ly += 18.0;
    let item = |o: &mut String, ly: &mut f32, sw: &str, label: &str| {
        let _ = writeln!(o, "{}", sw.replace("{x}", &lx.to_string()).replace("{y}", &(*ly - 8.0).to_string()));
        let _ = writeln!(o, r##"<text x="{}" y="{}" font-size="9" fill="#2A1A12">{}</text>"##, lx + 26.0, *ly, esc(label));
        *ly += 14.0;
    };
    for (g, label) in [
        ("town", "Thành (sân lát đá, vùng an toàn)"),
        ("grass", "Đồng cỏ"),
        ("forest", "Rừng Đông"),
        ("hill", "Đồi Bắc"),
        ("mine", "Mỏ Đá Nam"),
        ("camp", "Doanh trại Khăn Vàng"),
    ] {
        item(&mut o, &mut ly, &format!(r##"<rect x="{{x}}" y="{{y}}" width="20" height="10" fill="{}" stroke="#2A1A12" stroke-width="0.5"/>"##, ground_color(g)), label);
    }
    item(&mut o, &mut ly, r##"<rect x="{x}" y="{y}" width="20" height="10" fill="#4FA3C7"/>"##, "Suối (không qua được, trừ cầu)");
    item(&mut o, &mut ly, r##"<rect x="{x}" y="{y}" width="20" height="10" fill="#8A5A34" stroke="#2A1A12" stroke-width="0.5"/>"##, "Cầu");
    item(&mut o, &mut ly, r##"<rect x="{x}" y="{y}" width="20" height="10" fill="#C9A66B" stroke="#6B4A22" stroke-width="1"/>"##, "Đường: chính 256 · nhánh 160 · mòn 96 px");
    item(&mut o, &mut ly, r##"<rect x="{x}" y="{y}" width="20" height="10" fill="#B7AFA0" stroke="#8C8579" stroke-width="1"/>"##, "Phố trong thành 256 px");
    for (k, label) in [("town_wall", "Tường thành"), ("house", "Nhà"), ("cliff", "Vách đá / đá lớn"), ("fence", "Hàng rào gỗ")] {
        item(&mut o, &mut ly, &format!(r##"<rect x="{{x}}" y="{{y}}" width="20" height="10" fill="{}" stroke="#2A1A12" stroke-width="0.5"/>"##, wall_color(k)), label);
    }
    item(&mut o, &mut ly, r##"<rect x="{x}" y="{y}" width="20" height="10" fill="#B8322A" fill-opacity="0.15" stroke="#B8322A" stroke-dasharray="3 2"/>"##, "Trại quái (tên, cấp, số lượng)");
    item(&mut o, &mut ly, r##"<rect x="{x}" y="{y}" width="10" height="10" fill="#FFD34D" stroke="#2A1A12"/>"##, "NPC");
    item(&mut o, &mut ly, r##"<rect x="{x}" y="{y}" width="10" height="10" fill="#FFFFFF" stroke="#E5352B" stroke-width="1.5"/>"##, "Điểm xuất hiện");
    ly += 6.0;
    let _ = writeln!(o, r##"<text x="{lx}" y="{ly}" font-size="10" font-weight="bold" fill="#2A1A12">Điểm khai thác</text>"##);
    ly += 14.0;
    let mut kinds: Vec<_> = d.node_kinds.values().collect();
    kinds.sort_by_key(|k| (k.rare, k.id.clone()));
    for k in kinds {
        let n = m.nodes.iter().filter(|n| n.kind == k.id).count();
        let sw = if k.rare {
            format!(r##"<rect x="{{x}}" y="{{y}}" width="10" height="10" rx="5" fill="{}" stroke="#FFD34D" stroke-width="1.6"/>"##, node_color(&k.id))
        } else {
            format!(r##"<rect x="{{x}}" y="{{y}}" width="10" height="10" fill="{}" stroke="#2A1A12" stroke-width="0.5"/>"##, node_color(&k.id))
        };
        item(&mut o, &mut ly, &sw, &format!("{} ({}) ×{}{}", k.name, k.id, n, if k.rare { " — quý" } else { "" }));
    }
    let _ = writeln!(o, "</svg>");
    o
}
