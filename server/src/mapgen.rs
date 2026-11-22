//! World of Trác Quận — 5 zone maps (4800×3600 each, own coordinate space) connected by edge portals:
//!
//! ```text
//!                       [doi_bac]
//!                           │ (N)
//!  [trai_khan_vang] ─(W)─ [trac_quan] ─(E)─ [rung_dong]
//!                           │ (S)
//!                      [mo_da_nam]
//! ```
//! Town map in the middle; each zone map has one portal on the edge facing the town.
//! Everything here is deterministic (seeded) so the server, the client and docs/map_layout_*.svg agree.

use crate::data::{MapDef, NodeDef, NpcPos, Portal, Rect, Road, SpawnDef, Zone};
use rand::{rngs::StdRng, Rng, SeedableRng};
use std::f32::consts::TAU;

mod v2;
mod v3;
mod v4;
mod v5;
mod v6;
mod v7;
mod v8;
mod v9;
mod v10;
mod v11;
mod v12;
mod v13;
pub use v2::{HUB_ID as V2_HUB, NPCS as V2_NPCS};
pub use v3::{HUB_ID as V3_HUB, NPCS as V3_NPCS};
pub use v4::{HUB_ID as V4_HUB, NPCS as V4_NPCS};
pub use v5::{HUB_ID as V5_HUB, NPCS as V5_NPCS};
pub use v6::{HUB_ID as V6_HUB, NPCS as V6_NPCS};
pub use v7::{HUB_ID as V7_HUB, NPCS as V7_NPCS};

pub const W: f32 = 4800.0;
pub const H: f32 = 3600.0;
pub const TOWN_ID: &str = "trac_quan";
/// Walled town on the town map (safe zone).
pub const TOWN: Rect = [1300.0, 1000.0, 2200.0, 1600.0];
/// Plaza in front of Lưu Bị — login / respawn point.
pub const SPAWN: (f32, f32) = (2400.0, 1850.0);
/// Bump when the layout changes so saved positions are reset to the town plaza.
/// v3 = split into 5 zone maps.
pub const MAP_VER: u32 = 3;

/// Road widths (px): main 256, branch 160, trail 96. "street" = paved road inside town.
pub const W_MAIN: f32 = 256.0;
pub const W_BRANCH: f32 = 160.0;
pub const W_TRAIL: f32 = 96.0;

/// Portal gate (`prop_portal`, drawn front-on by the client): the trigger `rect` is the ground under the gate's
/// opening — the client scales the art so its opening is exactly `rect.w` wide and stands its base on `rect`'s bottom
/// edge. N/S gates are 200 wide; E/W gates (seen front-on at a side edge) are smaller, 120. All gates sit fully on
/// the map: the north one is inset so its ~440 px tall art is not cut by the top of the screen.
const P_SPAN: f32 = 200.0;
const P_SPAN_EW: f32 = 120.0;
const P_DEPTH: f32 = 90.0;
/// N gate base (bottom of the trigger) — the art is ≈ 2.2 × P_SPAN tall.
const P_N_BASE: f32 = 440.0;
/// E/W gate centre: this far in from the side edge.
const P_EW_IN: f32 = 165.0;

#[derive(Clone, Copy)]
enum Edge {
    North,
    South,
    East,
    West,
}

/// Trigger rect of the gate on `edge`.
fn gate_rect(edge: Edge) -> Rect {
    let (cx, cy) = (W / 2.0, H / 2.0);
    match edge {
        Edge::North => [cx - P_SPAN / 2.0, P_N_BASE - P_DEPTH, P_SPAN, P_DEPTH],
        Edge::South => [cx - P_SPAN / 2.0, H - P_DEPTH, P_SPAN, P_DEPTH],
        Edge::East => [W - P_EW_IN - P_SPAN_EW / 2.0, cy - P_DEPTH / 2.0, P_SPAN_EW, P_DEPTH],
        Edge::West => [P_EW_IN - P_SPAN_EW / 2.0, cy - P_DEPTH / 2.0, P_SPAN_EW, P_DEPTH],
    }
}

/// Where you appear when arriving through the gate on `edge`: in front of the gate (N), just north of the gate art (S)
/// or on the road beside the gate (E/W) — never inside the trigger.
fn arrival(edge: Edge) -> (f32, f32) {
    let (cx, cy) = (W / 2.0, H / 2.0);
    match edge {
        Edge::North => (cx, P_N_BASE + 140.0),
        Edge::South => (cx, H - 2.3 * P_SPAN - 70.0),
        Edge::East => (W - P_EW_IN - 260.0, cy),
        Edge::West => (P_EW_IN + 260.0, cy),
    }
}

/// Portal on `edge` of this map; you arrive at the gate on the opposite edge of `to` (all maps have the same size).
/// Cổng sang map Sử Ký (cấp tối thiểu để người mới không lạc vào map quái cấp cao).
fn sk_portal(edge: Edge, to: &str, label: &str, min_lv: u32) -> Portal {
    let mut p = portal(edge, to, &format!("{label} (cấp {min_lv}+)"));
    p.min_lv = min_lv;
    p
}

fn portal(edge: Edge, to: &str, label: &str) -> Portal {
    let opposite = match edge {
        Edge::North => Edge::South,
        Edge::South => Edge::North,
        Edge::East => Edge::West,
        Edge::West => Edge::East,
    };
    Portal { id: format!("to_{to}"), rect: gate_rect(edge), to: to.into(), to_pos: arrival(opposite), label: label.into(), min_lv: 0, need_quest: None }
}

/// Ground covered by the gate art above a portal trigger (kept clear of scattered props / nodes).
fn gate_art(r: &Rect) -> Rect {
    let w = r[2] * 2.6;
    let h = r[2] * 2.3;
    [r[0] + r[2] / 2.0 - w / 2.0, r[1] + r[3] - h, w, h + 40.0]
}

fn road(kind: &str, w: f32, pts: &[(f32, f32)]) -> Road {
    Road { kind: kind.into(), w, pts: pts.to_vec() }
}

fn main_road(pts: &[(f32, f32)]) -> Road {
    road("main", W_MAIN, pts)
}

fn branch(pts: &[(f32, f32)]) -> Road {
    road("branch", W_BRANCH, pts)
}

fn trail(pts: &[(f32, f32)]) -> Road {
    road("trail", W_TRAIL, pts)
}

fn sp(mon: &str, x: f32, y: f32, r: f32, count: u32) -> SpawnDef {
    SpawnDef { mon: mon.into(), x, y, r, count }
}

/// Organic closed polygon: an ellipse whose radius is perturbed by a few seeded sine harmonics.
fn blob(cx: f32, cy: f32, rx: f32, ry: f32, seed: u64, amp: f32) -> Vec<(f32, f32)> {
    let mut rng = StdRng::seed_from_u64(seed);
    let ph: Vec<f32> = (0..4).map(|_| rng.gen_range(0.0..TAU)).collect();
    let n = 40;
    let mut pts: Vec<(f32, f32)> = (0..n)
        .map(|i| {
            let a = TAU * i as f32 / n as f32;
            let mut k = 1.0;
            for (j, p) in ph.iter().enumerate() {
                let f = (j + 2) as f32;
                k += amp * 1.6 / f * (f * a + p).sin();
            }
            ((cx + a.cos() * rx * k).clamp(0.0, W).round(), (cy + a.sin() * ry * k).clamp(0.0, H).round())
        })
        .collect();
    // clamping to the map edge can produce repeated / collinear points — drop them (cleaner triangulation client-side)
    pts.dedup();
    let mut i = 0;
    while pts.len() > 3 && i < pts.len() {
        let (a, b, c) = (pts[(i + pts.len() - 1) % pts.len()], pts[i], pts[(i + 1) % pts.len()]);
        let cross = (b.0 - a.0) * (c.1 - b.1) - (b.1 - a.1) * (c.0 - b.0);
        if cross.abs() < 1e-3 {
            pts.remove(i);
        } else {
            i += 1;
        }
    }
    pts
}

fn bbox(pts: &[(f32, f32)]) -> Rect {
    let (mut x0, mut y0, mut x1, mut y1) = (f32::MAX, f32::MAX, f32::MIN, f32::MIN);
    for &(x, y) in pts {
        x0 = x0.min(x);
        y0 = y0.min(y);
        x1 = x1.max(x);
        y1 = y1.max(y);
    }
    [x0, y0, x1 - x0, y1 - y0]
}

/// Point-in-polygon (even-odd rule).
pub fn in_poly(pts: &[(f32, f32)], x: f32, y: f32) -> bool {
    let mut inside = false;
    let n = pts.len();
    let mut j = n.wrapping_sub(1);
    for i in 0..n {
        let (xi, yi) = pts[i];
        let (xj, yj) = pts[j];
        if (yi > y) != (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi {
            inside = !inside;
        }
        j = i;
    }
    inside
}

fn zone_rect(name: &str, ground: &str, rect: Rect) -> Zone {
    Zone { name: name.into(), rect, ground: ground.into(), poly: vec![] }
}

fn zone_blob(name: &str, ground: &str, pts: Vec<(f32, f32)>) -> Zone {
    Zone { name: name.into(), rect: bbox(&pts), ground: ground.into(), poly: pts }
}

/// A wavy line of cliff segments (wall kind `kind`: `cliff` on the hills, `mine_wall` in the mine) from x0 to x1
/// around `y`, leaving `gaps` (centre x, width) open. Neighbouring segments overlap so there are no accidental holes.
#[allow(clippy::too_many_arguments)]
fn cliff_band(kind: &'static str, x0: f32, x1: f32, y: f32, amp: f32, phase: f32, gaps: &[(f32, f32)]) -> Vec<(Rect, &'static str)> {
    let seg: f32 = 260.0;
    let mut v = vec![];
    let mut x = x0;
    while x < x1 {
        let w = seg.min(x1 - x);
        let blocked_gap = gaps.iter().any(|(g, gw)| x < g + gw / 2.0 && x + w > g - gw / 2.0);
        if !blocked_gap {
            let cx = x + w / 2.0;
            let yy = (y + amp * (cx * 0.004 + phase).sin()).round();
            v.push(([x, yy, w + 20.0, 60.0], kind));
        }
        x += seg;
    }
    v
}

/// x of a north→south polyline at height y.
fn line_x_at(pts: &[(f32, f32)], y: f32) -> f32 {
    for s in pts.windows(2) {
        let (a, b) = (s[0], s[1]);
        if (a.1 <= y && y <= b.1) || (b.1 <= y && y <= a.1) {
            let t = if (b.1 - a.1).abs() < 1e-3 { 0.0 } else { (y - a.1) / (b.1 - a.1) };
            return a.0 + (b.0 - a.0) * t;
        }
    }
    pts[0].0
}

/// Distance from point to segment.
pub fn seg_dist(px: f32, py: f32, a: (f32, f32), b: (f32, f32)) -> f32 {
    let (dx, dy) = (b.0 - a.0, b.1 - a.1);
    let l2 = dx * dx + dy * dy;
    let t = if l2 > 0.0 { (((px - a.0) * dx + (py - a.1) * dy) / l2).clamp(0.0, 1.0) } else { 0.0 };
    let (cx, cy) = (a.0 + dx * t, a.1 + dy * t);
    ((px - cx).powi(2) + (py - cy).powi(2)).sqrt()
}

pub fn poly_dist(px: f32, py: f32, pts: &[(f32, f32)]) -> f32 {
    pts.windows(2).map(|s| seg_dist(px, py, s[0], s[1])).fold(f32::MAX, f32::min)
}

fn in_r(r: &Rect, x: f32, y: f32, pad: f32) -> bool {
    x > r[0] - pad && x < r[0] + r[2] + pad && y > r[1] - pad && y < r[1] + r[3] + pad
}

/// Placement rule: (kind, area, count, optional polygon the point must be inside).
type Rule = (&'static str, Rect, usize, Option<Vec<(f32, f32)>>);

/// Everything a map is made of before deco/nodes are scattered.
struct Spec {
    id: &'static str,
    name: &'static str,
    seed: u64,
    grid: (i32, i32),
    region: u32,
    wall_skin: &'static str,
    spawn: (f32, f32),
    safe: Rect,
    zones: Vec<Zone>,
    walls: Vec<(Rect, &'static str)>,
    roads: Vec<Road>,
    water: Vec<Road>,
    bridges: Vec<Rect>,
    spawns: Vec<SpawnDef>,
    portals: Vec<Portal>,
    nodes: Vec<Rule>,
    /// (deco kind, area, count, min clearance, optional polygon)
    scatter: Vec<(&'static str, Rect, usize, f32, Option<Vec<(f32, f32)>>)>,
    furniture: Vec<(String, f32, f32)>,
}

impl Spec {
    fn new(id: &'static str, name: &'static str, seed: u64, grid: (i32, i32)) -> Spec {
        Spec {
            id,
            name,
            seed,
            grid,
            region: 1,
            wall_skin: "",
            spawn: (W / 2.0, H / 2.0),
            safe: [0.0, 0.0, 0.0, 0.0],
            zones: vec![],
            walls: vec![],
            roads: vec![],
            water: vec![],
            bridges: vec![],
            spawns: vec![],
            portals: vec![],
            nodes: vec![],
            scatter: vec![],
            furniture: vec![],
        }
    }

    /// Bridge across river `ri` at height y (spans the river with margin).
    fn bridge(&mut self, ri: usize, y: f32, h: f32) {
        let x = line_x_at(&self.water[ri].pts, y);
        self.bridges.push([(x - 170.0).round(), (y - h / 2.0).round(), 340.0, h]);
    }

    fn finish(self) -> MapDef {
        let Spec { id, name, seed, grid, region, wall_skin, spawn, safe, zones, walls, roads, water, bridges, spawns, portals, nodes: node_rules, scatter: scatter_rules, furniture } = self;
        let mut rng = StdRng::seed_from_u64(seed);
        // "free" = inside the map, not on walls, water, roads (with pad), the safe zone or a portal gate
        let free = |x: f32, y: f32, pad: f32| -> bool {
            if x < 60.0 || y < 60.0 || x > W - 60.0 || y > H - 60.0 {
                return false;
            }
            if walls.iter().any(|(w, _)| in_r(w, x, y, pad)) {
                return false;
            }
            if water.iter().any(|r| poly_dist(x, y, &r.pts) < r.w / 2.0 + pad) {
                return false;
            }
            if roads.iter().any(|r| poly_dist(x, y, &r.pts) < r.w / 2.0 + pad) {
                return false;
            }
            if portals.iter().any(|p| in_r(&p.rect, x, y, pad + 160.0) || in_r(&gate_art(&p.rect), x, y, pad)) {
                return false;
            }
            safe[2] <= 0.0 || !in_r(&safe, x, y, pad)
        };
        // ---------------- nodes
        let mut nodes: Vec<NodeDef> = vec![];
        for (kind, area, n, poly) in &node_rules {
            let mut placed = 0;
            let mut tries = 0;
            while placed < *n && tries < n * 300 {
                tries += 1;
                let x = rng.gen_range(area[0]..area[0] + area[2]);
                let y = rng.gen_range(area[1]..area[1] + area[3]);
                if poly.as_ref().map(|p| !in_poly(p, x, y)).unwrap_or(false) {
                    continue;
                }
                if !free(x, y, 50.0) || nodes.iter().any(|o| (o.x - x).abs() < 140.0 && (o.y - y).abs() < 140.0) {
                    continue;
                }
                let id = nodes.len() as u32 + 1;
                nodes.push(NodeDef { id, kind: kind.to_string(), x: x.round(), y: y.round() });
                placed += 1;
            }
            if placed < *n {
                eprintln!("[mapgen] {id}: chỉ đặt được {placed}/{n} node {kind}");
            }
        }
        // ---------------- deco
        let mut deco: Vec<(String, f32, f32)> = vec![];
        for (k, area, n, pad, poly) in &scatter_rules {
            // bớt cây: tán cây che quái / người chơi (farm AUTO, đánh xa cần nhìn thấy mục tiêu)
            let n = &if is_tree(k) { ((*n as f32) * TREE_DENSITY).round() as usize } else { *n };
            let mut placed = 0;
            let mut tries = 0;
            while placed < *n && tries < n * 60 {
                tries += 1;
                let x = rng.gen_range(area[0]..area[0] + area[2]);
                let y = rng.gen_range(area[1]..area[1] + area[3]);
                if poly.as_ref().map(|p| !in_poly(p, x, y)).unwrap_or(false) {
                    continue;
                }
                if !free(x, y, *pad) || nodes.iter().any(|o| (o.x - x).abs() < 70.0 && (o.y - y).abs() < 70.0) {
                    continue;
                }
                // lòng bãi quái là khoảng trống: cây / đá / bụi rải ngẫu nhiên không được che vào bãi (docs/SPAWN_ZONE.md)
                if occludes_camp(k, x, y, &spawns) {
                    continue;
                }
                deco.push((k.to_string(), x.round(), y.round()));
                placed += 1;
            }
        }
        // hand-placed props outside town must not sit on a road / wall / river / portal
        if safe[2] <= 0.0 {
            for (k, x, y) in &furniture {
                if !free(*x, *y, 0.0) {
                    eprintln!("[mapgen] {id}: {k} ({x}, {y}) nằm trên đường / tường / sông / cổng");
                }
            }
        }
        deco.extend(furniture);
        // camps: tents + fire + flag at each khan_vang / son_tac camp, boss command tents.
        // Lều + cờ dựng ở mép bắc bãi (vùng che của lều nằm phía sau = ngoài bãi), lửa trại nhỏ ở giữa —
        // lòng bãi thoáng, quái không núp sau lều (docs/SPAWN_ZONE.md).
        for s in &spawns {
            let (x, y) = (s.x, s.y);
            let rim = -(s.r * 0.85) - 24.0;
            let mut push = |k: &str, dx: f32, dy: f32| deco.push((k.to_string(), x + dx, y + dy));
            match s.mon.as_str() {
                "khan_vang" => {
                    push("tent", -s.r * 0.45, rim);
                    push("tent", s.r * 0.5, rim + 10.0);
                    push("fire", 0.0, 40.0);
                    push("flag", 20.0, rim - 6.0);
                }
                "son_tac" => {
                    push("bandit_tent", -s.r * 0.4, rim);
                    push("fire", 40.0, 30.0);
                }
                "trinh_vien_chi" => {
                    // the boss stands in front of his command tent
                    push("command_tent", 0.0, -230.0);
                    push("tent", -260.0, 260.0);
                    push("tent", 240.0, 280.0);
                    push("fire", 190.0, 70.0);
                    push("flag", -300.0, -40.0);
                }
                _ => {}
            }
        }
        let mut m = MapDef {
            id: id.into(),
            name: name.into(),
            w: W,
            h: H,
            spawn,
            safe,
            zones,
            walls: walls.iter().map(|(r, _)| *r).collect(),
            // fences running north–south use the vertical fence art (`prop_fence_v`)
            wall_kinds: walls.iter().map(|(r, k)| if *k == "fence" && r[3] > r[2] { "fence_v".to_string() } else { k.to_string() }).collect(),
            deco,
            nodes,
            roads,
            water,
            bridges,
            spawns,
            portals,
            lv_range: (0, 0),
            grid,
            region,
            wall_skin: wall_skin.into(),
            col: Default::default(),
            nav: Default::default(),
        };
        let npcs = npc_points(id);
        m.build_nav(&npcs);
        let removed = fix_reach(&mut m, &npcs);
        if removed > 0 {
            eprintln!("[mapgen] {id}: bỏ {removed} vật trang trí chắn đường tới cổng / NPC / node / trại");
        }
        m
    }
}

/// Points that must be reachable on foot from the map's spawn: (label, x, y, radius within which reaching is enough).
pub fn key_points(m: &MapDef, npcs: &[(f32, f32)]) -> Vec<(String, f32, f32, f32)> {
    let mut v = vec![("spawn".to_string(), m.spawn.0, m.spawn.1, 24.0)];
    for p in &m.portals {
        v.push((format!("portal {}", p.id), p.rect[0] + p.rect[2] / 2.0, p.rect[1] + p.rect[3] / 2.0, 48.0));
        for e in [Edge::North, Edge::South, Edge::East, Edge::West] {
            if gate_rect(e) == p.rect {
                let a = arrival(e);
                v.push((format!("arrival {}", p.id), a.0, a.1, 24.0));
            }
        }
    }
    for &(x, y) in npcs {
        v.push((format!("npc ({x},{y})"), x, y, 100.0));
    }
    for n in &m.nodes {
        v.push((format!("node {} {}", n.id, n.kind), n.x, n.y, 56.0));
    }
    for s in &m.spawns {
        v.push((format!("camp {} ({},{})", s.mon, s.x, s.y), s.x, s.y, s.r.clamp(60.0, 160.0)));
    }
    v
}

/// Make every key point reachable: where scattered deco (trees, rocks, logs, tents…) closes the way, find the route
/// on a walls-only grid and drop the deco props lying on it. Returns how many props were removed.
pub fn fix_reach(m: &mut MapDef, npcs: &[(f32, f32)]) -> usize {
    use crate::nav::{config, Collision, NavGrid, Obstacle, AGENT_R, T_GROUND, T_OBSTACLE};
    let mut removed = 0;
    // points that must themselves be free (monster camp centres = respawn points, spawn, arrivals)
    let mut hits = vec![];
    for (label, x, y, _) in key_points(m, npcs) {
        if label.starts_with("camp") || label.starts_with("spawn") || label.starts_with("arrival") {
            m.col.all_hits(x, y, 18.0, &mut hits);
        }
    }
    let drop: std::collections::HashSet<usize> = hits.iter().filter_map(|&i| m.col.obs[i].deco).collect();
    if !drop.is_empty() {
        removed += drop.len();
        let deco = std::mem::take(&mut m.deco);
        m.deco = deco.into_iter().enumerate().filter(|(i, _)| !drop.contains(i)).map(|(_, d)| d).collect();
        m.build_nav(npcs);
    }
    for _ in 0..8 {
        let s = m.nav.cell_of(m.spawn.0, m.spawn.1);
        let reach = m.nav.flood(s);
        let bad: Vec<(String, f32, f32, f32)> = key_points(m, npcs).into_iter().filter(|k| !m.nav.reach_near(&reach, k.1, k.2, k.3)).collect();
        if bad.is_empty() {
            break;
        }
        // walls / water / NPC only (no deco)
        let base_obs: Vec<Obstacle> = m.col.obs.iter().filter(|o| o.deco.is_none()).map(|o| Obstacle { kind: o.kind.clone(), shape: o.shape.clone(), deco: None }).collect();
        let base_col = Collision::new(m.w, m.h, base_obs);
        let base = NavGrid::build(m.w, m.h, config().cell, |x, y| {
            if m.blocked_by_edge_or_water(x, y, AGENT_R) || base_col.hits(x, y, AGENT_R) {
                (T_OBSTACLE, None)
            } else {
                (T_GROUND, None)
            }
        });
        let mut drop: std::collections::HashSet<usize> = Default::default();
        for (label, x, y, _) in &bad {
            let Some(g) = base.nearest_walkable(base.cell_of(*x, *y), 6, &|_| true) else {
                eprintln!("[mapgen] {}: {label} không tới được kể cả khi bỏ vật trang trí", m.id);
                continue;
            };
            let (cells, ok) = base.astar(s, g, usize::MAX, &|_| false);
            if !ok {
                eprintln!("[mapgen] {}: {label} không tới được kể cả khi bỏ vật trang trí", m.id);
                continue;
            }
            for c in cells {
                let (cx, cy) = base.centre(c);
                hits.clear();
                m.col.all_hits(cx, cy, AGENT_R + 12.0, &mut hits);
                drop.extend(hits.iter().filter_map(|&i| m.col.obs[i].deco));
            }
        }
        if drop.is_empty() {
            break;
        }
        removed += drop.len();
        let deco = std::mem::take(&mut m.deco);
        m.deco = deco.into_iter().enumerate().filter(|(i, _)| !drop.contains(i)).map(|(_, d)| d).collect();
        m.build_nav(npcs);
    }
    removed
}

// ====================================================================== Thành Trác Quận

/// NPC positions in the town map (all around the plaza / streets).
pub fn npc_positions() -> Vec<NpcPos> {
    vec![
        ("luu_bi", 2290.0, 1740.0),
        ("truong_phi", 2510.0, 1740.0),
        ("quan_vu", 1640.0, 1760.0),
        ("tap_hoa", 3200.0, 1370.0),
        ("tho_ren", 1600.0, 1370.0),
        ("ma_phu", 3200.0, 2260.0),
        ("thu_kho", 1600.0, 2260.0),
        ("thuong_nhan", 2790.0, 1330.0),
        ("bang_hoi", 2010.0, 1330.0),
        ("tram_dich", 2700.0, 1960.0),
    ]
}

/// NPC standing points on map `id` (solid for collision / reach checks).
pub fn npc_points(id: &str) -> Vec<(f32, f32)> {
    let mut v: Vec<(f32, f32)> = if id == TOWN_ID { npc_positions().iter().map(|n| (n.1, n.2)).collect() } else { vec![] };
    v.extend(v2::NPCS.iter().filter(|n| n.map == id).map(|n| (n.x, n.y)));
    v.extend(v3::NPCS.iter().filter(|n| n.map == id).map(|n| (n.x, n.y)));
    v.extend(v4::NPCS.iter().filter(|n| n.map == id).map(|n| (n.x, n.y)));
    v.extend(v5::NPCS.iter().filter(|n| n.map == id).map(|n| (n.x, n.y)));
    v.extend(v6::NPCS.iter().filter(|n| n.map == id).map(|n| (n.x, n.y)));
    v.extend(v7::NPCS.iter().filter(|n| n.map == id).map(|n| (n.x, n.y)));
    v
}

/// Width of the doorway of `prop_gate` (112 px in the image) at the N/S gate scale 1.25 (client deco "gate").
pub const GATE_DOOR: f32 = 140.0;
/// Thickness of the E/W town walls = width of the `prop_wall_town_v` strip.
const TV: f32 = 112.0;
/// Town buildings are drawn at 1.2× the artist's size (client scales each prop to its rect width).
const BUILDING_SCALE: f32 = 1.2;

/// (prop, base width px in the image = widest opaque run in the bottom 32 rows, collision depth in world px).
/// Depth ≈ 80% of the drawn height (image height × BUILDING_SCALE): the body / roof blocks too, nobody walks behind a house.
/// Keep in sync with the PNGs in client/assets/sprites (the client measures the same base width at runtime).
const PROP_BASE: [(&str, f32, f32); 11] = [
    ("wall_corner", 194.0 / BUILDING_SCALE, 50.0),
    ("forge", 158.0, 220.0),
    ("shop", 194.0, 178.0),
    ("warehouse", 236.0, 172.0),
    ("stable", 331.0, 180.0),
    ("guild_hall", 335.0, 300.0),
    ("house_1", 197.0, 168.0),
    ("house_2", 204.0, 128.0),
    ("house_3", 176.0, 200.0),
    ("market_stall", 83.0, 40.0),
    ("notice_board", 53.0, 20.0),
];

/// Collision rect of a building prop standing with its base centred on x and its bottom edge on `bottom`.
fn building(kind: &str, x: f32, bottom: f32) -> Rect {
    let (_, bw, depth) = PROP_BASE.iter().find(|p| p.0 == kind).copied().unwrap_or(("", 200.0, 90.0));
    let w = (bw * BUILDING_SCALE).round();
    [(x - w / 2.0).round(), bottom - depth, w, depth]
}

/// Town buildings: (prop, centre x, bottom y). NPCs (npc_positions) stand ~50 px in front of their building.
const TOWN_BUILDINGS: &[(&str, f32, f32)] = &[
    // NW: Thợ rèn + Bang hội
    ("forge", 1600.0, 1320.0),
    ("guild_hall", 2010.0, 1290.0),
    ("house_2", 1700.0, 1600.0),
    ("house_1", 2000.0, 1600.0),
    // NE: Thương nhân (3 sạp) + Tạp hóa
    ("market_stall", 2680.0, 1290.0),
    ("market_stall", 2790.0, 1290.0),
    ("market_stall", 2900.0, 1290.0),
    ("shop", 3200.0, 1320.0),
    ("house_3", 2700.0, 1600.0),
    ("house_1", 3100.0, 1600.0),
    // SW: Thủ kho
    ("warehouse", 1600.0, 2210.0),
    ("house_3", 2050.0, 2210.0),
    ("house_2", 1560.0, 2500.0),
    ("house_1", 2050.0, 2500.0),
    // SE: Mã phu
    ("stable", 3200.0, 2210.0),
    ("house_2", 2750.0, 2210.0),
    ("house_3", 2780.0, 2500.0),
    ("house_1", 3240.0, 2500.0),
];

fn trac_quan() -> MapDef {
    let mut s = Spec::new(TOWN_ID, "Thành Trác Quận", 184_0001, (1, 1));
    s.spawn = SPAWN;
    s.safe = TOWN;
    let ne_wood = blob(4250.0, 380.0, 650.0, 420.0, 11, 0.22);
    let sw_wood = blob(520.0, 3240.0, 650.0, 420.0, 12, 0.22);
    let nw_hill = blob(470.0, 420.0, 560.0, 380.0, 13, 0.22);
    let se_meadow = blob(4200.0, 3150.0, 700.0, 480.0, 14, 0.2);
    s.zones = vec![
        zone_rect("Đồng cỏ Trác Quận", "grass", [0.0, 0.0, W, H]),
        zone_blob("Gò Đá", "hill", nw_hill.clone()),
        zone_blob("Rừng Thưa", "forest", ne_wood.clone()),
        zone_blob("Rừng Thưa", "forest", sw_wood.clone()),
        zone_blob("Bãi Cỏ Nam", "grass", se_meadow),
        zone_rect("Thành Trác Quận", "town", TOWN),
    ];
    // ---- town walls with 4 gates. Each gate is the `prop_gate` deco (client) over a gap in the wall;
    // the wall collision runs up to the door edges so only the doorway (N/S) / the street (E/W) is open.
    let (tx, ty, tw, th) = (TOWN[0], TOWN[1], TOWN[2], TOWN[3]);
    let t = 40.0;
    let (cx, cy) = (tx + tw / 2.0, ty + th / 2.0);
    let door = GATE_DOOR / 2.0;
    let side = W_MAIN / 2.0;
    let mut walls: Vec<(Rect, &'static str)> = vec![
        ([tx, ty, cx - door - tx, t], "town_wall"),
        ([cx + door, ty, tx + tw - cx - door, t], "town_wall"),
        ([tx, ty + th - t, cx - door - tx, t], "town_wall"),
        ([cx + door, ty + th - t, tx + tw - cx - door, t], "town_wall"),
        // E/W walls: `prop_wall_town_v` strip (112 px) centred on the corner towers, from under the N towers to the S wall
        ([tx + t / 2.0 - TV / 2.0, ty + t, TV, cy - side - ty - t], "town_wall"),
        ([tx + t / 2.0 - TV / 2.0, cy + side, TV, ty + th - cy - side], "town_wall"),
        ([tx + tw - t / 2.0 - TV / 2.0, ty + t, TV, cy - side - ty - t], "town_wall"),
        ([tx + tw - t / 2.0 - TV / 2.0, cy + side, TV, ty + th - cy - side], "town_wall"),
    ];
    // corner towers (`prop_wall_corner`): base centred on the corner, bottom 1 px below the wall so it sorts in front
    for (x, y) in [(tx + t / 2.0, ty + t), (tx + tw - t / 2.0, ty + t), (tx + t / 2.0, ty + th), (tx + tw - t / 2.0, ty + th)] {
        walls.push((building("wall_corner", x, y + 1.0), "wall_corner"));
    }
    // buildings: one prop each (wall kind = prop name). Rect = the prop's base at BUILDING_SCALE,
    // bottom edge = where the sprite stands; each special building faces its NPC (NPC just south of it).
    for (kind, x, bottom) in TOWN_BUILDINGS {
        walls.push((building(kind, *x, *bottom), kind));
    }
    for r in [[800.0, 900.0, 110.0, 90.0], [3950.0, 2950.0, 120.0, 80.0], [4100.0, 1150.0, 100.0, 100.0], [700.0, 2550.0, 120.0, 80.0]] {
        walls.push((r, "rock"));
    }
    s.walls = walls;
    s.roads = vec![
        road("street", W_MAIN, &[(2400.0, 1000.0), (2400.0, 2600.0)]),
        road("street", W_MAIN, &[(1300.0, 1800.0), (3500.0, 1800.0)]),
        main_road(&[(2400.0, 1000.0), (2380.0, 600.0), (2430.0, 250.0), (2400.0, 0.0)]),
        main_road(&[(2400.0, 2600.0), (2420.0, 3000.0), (2370.0, 3350.0), (2400.0, 3600.0)]),
        main_road(&[(3500.0, 1800.0), (3900.0, 1780.0), (4350.0, 1830.0), (4800.0, 1800.0)]),
        main_road(&[(1300.0, 1800.0), (900.0, 1820.0), (450.0, 1770.0), (0.0, 1800.0)]),
        trail(&[(2380.0, 600.0), (1900.0, 500.0), (1500.0, 420.0)]),
        trail(&[(2430.0, 400.0), (2900.0, 470.0), (3300.0, 420.0)]),
        trail(&[(2420.0, 3000.0), (1900.0, 3120.0), (1500.0, 3200.0)]),
        trail(&[(2400.0, 3150.0), (2900.0, 3150.0), (3300.0, 3200.0)]),
    ];
    s.portals = vec![
        portal(Edge::North, "doi_bac", "Đồi Bắc"),
        portal(Edge::South, "mo_da_nam", "Mỏ Đá Nam"),
        portal(Edge::East, "rung_dong", "Rừng Đông"),
        portal(Edge::West, "trai_khan_vang", "Doanh trại Khăn Vàng"),
    ];
    // Thỏ Rừng lv1 — 12 camps in the grass ring around the walls
    s.spawns = vec![
        sp("tho_rung", 560.0, 450.0, 200.0, 4),
        sp("tho_rung", 1500.0, 420.0, 200.0, 4),
        sp("tho_rung", 3300.0, 420.0, 200.0, 4),
        sp("tho_rung", 4250.0, 460.0, 200.0, 4),
        sp("tho_rung", 450.0, 1150.0, 200.0, 4),
        sp("tho_rung", 4350.0, 1150.0, 200.0, 4),
        sp("tho_rung", 450.0, 2450.0, 200.0, 4),
        sp("tho_rung", 4350.0, 2450.0, 200.0, 4),
        sp("tho_rung", 560.0, 3150.0, 200.0, 4),
        sp("tho_rung", 1500.0, 3200.0, 200.0, 4),
        sp("tho_rung", 3300.0, 3200.0, 200.0, 5),
        sp("tho_rung", 4250.0, 3150.0, 200.0, 5),
    ];
    let all = [0.0, 0.0, W, H];
    s.nodes = vec![
        ("thao_duoc", all, 6, None),
        ("cay", bbox(&ne_wood), 2, Some(ne_wood.clone())),
        ("cay", bbox(&sw_wood), 2, Some(sw_wood.clone())),
    ];
    s.scatter = vec![
        // cụm rừng thưa, nửa đào nửa thông, cách nhau xa → không che kín quái
        ("tree", bbox(&ne_wood), 16, 100.0, Some(ne_wood.clone())),
        ("pine", bbox(&ne_wood), 12, 100.0, Some(ne_wood.clone())),
        ("tree", bbox(&sw_wood), 16, 100.0, Some(sw_wood.clone())),
        ("pine", bbox(&sw_wood), 12, 100.0, Some(sw_wood.clone())),
        ("rock", bbox(&nw_hill), 40, 40.0, Some(nw_hill)),
        ("tree", all, 25, 100.0, None),
        ("pine", all, 20, 100.0, None),
        ("rock", all, 25, 40.0, None),
        ("bush", bbox(&ne_wood), 18, 40.0, Some(ne_wood)),
        ("bush", bbox(&sw_wood), 18, 40.0, Some(sw_wood)),
    ];
    // town furniture: well + notice board on the plaza, lanterns along the streets, the 4 gate props
    s.furniture.push(("well".into(), 2620.0, 1620.0));
    s.furniture.push(("tram_dich".into(), 2840.0, 1990.0));
    s.furniture.push(("notice_board".into(), 2170.0, 1650.0));
    for (x, y) in [
        (2245.0, 1520.0), (2555.0, 1520.0), (2245.0, 2080.0), (2555.0, 2080.0),
        (1700.0, 1650.0), (3100.0, 1650.0), (1700.0, 1950.0), (3100.0, 1950.0),
        (2245.0, 1250.0), (2555.0, 1250.0), (2245.0, 2400.0), (2555.0, 2400.0),
    ] {
        s.furniture.push(("lantern".into(), x, y));
    }
    // gates: deco y = wall bottom + 1 so the gate sorts in front of the wall it sits on
    s.furniture.push(("gate".into(), cx, ty + t + 1.0));
    s.furniture.push(("gate".into(), cx, ty + th + 1.0));
    s.furniture.push(("gate_side".into(), tx + t / 2.0, cy + side + 1.0));
    s.furniture.push(("gate_side".into(), tx + tw - t / 2.0, cy + side + 1.0));
    s.finish()
}

// ====================================================================== Rừng Đông (portal W → town)

fn rung_dong() -> MapDef {
    let mut s = Spec::new("rung_dong", "Rừng Đông", 184_0002, (2, 1));
    s.spawn = arrival(Edge::West);
    let edge = blob(380.0, 1800.0, 760.0, 1350.0, 21, 0.18);
    let glade = blob(3250.0, 3250.0, 520.0, 330.0, 22, 0.25);
    let peach = blob(3000.0, 450.0, 600.0, 360.0, 23, 0.25);
    s.zones = vec![
        zone_rect("Rừng Đông", "forest", [0.0, 0.0, W, H]),
        zone_blob("Bìa Rừng", "grass", edge.clone()),
        zone_blob("Bãi Đá Suối", "hill", glade),
        zone_blob("Rừng Đào", "forest", peach),
    ];
    s.water = vec![road(
        "river",
        200.0,
        &[(2000.0, 0.0), (1950.0, 500.0), (2050.0, 1100.0), (1980.0, 1800.0), (2060.0, 2400.0), (1960.0, 3000.0), (2020.0, 3600.0)],
    )];
    s.bridge(0, 700.0, 200.0);
    s.bridge(0, 1800.0, 290.0);
    s.bridge(0, 2900.0, 200.0);
    s.roads = vec![
        main_road(&[(0.0, 1800.0), (600.0, 1770.0), (1300.0, 1830.0), (1980.0, 1800.0), (2700.0, 1780.0), (3300.0, 1800.0)]),
        branch(&[(3300.0, 1800.0), (3800.0, 1860.0), (4300.0, 1800.0)]),
        trail(&[(1300.0, 1830.0), (1250.0, 1100.0), (1550.0, 760.0), (1983.0, 700.0), (2500.0, 760.0), (2700.0, 1000.0)]),
        trail(&[(2500.0, 760.0), (3300.0, 620.0), (3900.0, 800.0)]),
        trail(&[(1300.0, 1830.0), (1220.0, 2550.0), (1550.0, 2850.0), (1977.0, 2900.0), (2500.0, 2850.0), (2700.0, 2600.0)]),
        trail(&[(2500.0, 2850.0), (3300.0, 3000.0), (3900.0, 2800.0)]),
    ];
    s.walls = vec![
        ([3000.0, 1300.0, 120.0, 80.0], "rock"),
        ([3600.0, 2300.0, 100.0, 100.0], "rock"),
        ([4400.0, 600.0, 100.0, 100.0], "rock"),
        ([2600.0, 3300.0, 120.0, 90.0], "rock"),
        ([4500.0, 2600.0, 110.0, 90.0], "rock"),
    ];
    s.portals = vec![portal(Edge::West, TOWN_ID, "Thành Trác Quận")];
    s.spawns = vec![
        // a few rabbits at the forest edge, wolves deeper — denser on the far side of the river
        sp("tho_rung", 420.0, 1200.0, 240.0, 4),
        sp("tho_rung", 450.0, 2400.0, 240.0, 4),
        sp("lon_rung", 550.0, 430.0, 220.0, 5),
        sp("lon_rung", 550.0, 3170.0, 220.0, 5),
        sp("gau_nau", 4420.0, 420.0, 260.0, 3),
        sp("gau_nau", 4420.0, 3180.0, 260.0, 3),
        sp("soi_xam", 1050.0, 950.0, 300.0, 8),
        sp("soi_xam", 1050.0, 2650.0, 300.0, 8),
        sp("soi_xam", 2700.0, 1050.0, 320.0, 9),
        sp("soi_xam", 2700.0, 2550.0, 320.0, 9),
        sp("soi_xam", 3300.0, 1800.0, 350.0, 10),
        sp("soi_xam", 3900.0, 850.0, 350.0, 9),
        sp("soi_xam", 3900.0, 2750.0, 350.0, 9),
        sp("soi_xam", 4300.0, 1800.0, 320.0, 8),
    ];
    s.nodes = vec![
        ("cay", [100.0, 100.0, 1750.0, 3400.0], 8, None),
        ("cay", [2200.0, 100.0, 2500.0, 3400.0], 24, None),
        ("thao_duoc", [100.0, 100.0, 1750.0, 3400.0], 8, Some(edge.clone())),
        ("thao_duoc", [2200.0, 100.0, 2500.0, 3400.0], 14, None),
        ("cay_co_thu", [3900.0, 150.0, 800.0, 3300.0], 4, None),
        ("linh_chi", [3700.0, 150.0, 1000.0, 3300.0], 4, None),
    ];
    s.scatter = vec![
        // thưa hơn + nửa là thông xanh (đỡ rối mắt, quái không bị tán đào hồng che kín)
        ("tree", [0.0, 0.0, W, H], 70, 100.0, None),
        ("pine", [0.0, 0.0, W, H], 60, 100.0, None),
        ("tree", bbox(&edge), 15, 90.0, Some(edge.clone())),
        ("rock", [0.0, 0.0, W, H], 30, 40.0, None),
        ("bush", [0.0, 0.0, W, H], 170, 40.0, None),
        ("bush", bbox(&edge), 20, 40.0, Some(edge)),
        ("log", [0.0, 0.0, W, H], 45, 50.0, None),
    ];
    s.finish()
}

// ====================================================================== Đồi Bắc (portal S → town)

fn doi_bac() -> MapDef {
    let mut s = Spec::new("doi_bac", "Đồi Bắc", 184_0003, (1, 0));
    s.spawn = arrival(Edge::South);
    let foot = blob(2400.0, 3330.0, 1400.0, 480.0, 31, 0.18);
    let fort = blob(2400.0, 430.0, 720.0, 430.0, 32, 0.15);
    s.zones = vec![
        zone_rect("Đồi Bắc", "hill", [0.0, 0.0, W, H]),
        zone_blob("Chân Đồi", "grass", foot.clone()),
        zone_blob("Sơn Trại", "camp", fort),
    ];
    let main = [(2400.0, 3600.0), (2380.0, 3000.0), (2450.0, 2350.0), (2400.0, 1700.0), (2350.0, 1100.0), (2400.0, 600.0)];
    s.roads = vec![
        main_road(&main),
        branch(&[(2450.0, 2350.0), (1600.0, 2150.0), (900.0, 1850.0)]),
        branch(&[(2450.0, 2350.0), (3200.0, 2150.0), (3900.0, 1850.0), (4800.0, 1800.0)]),
        trail(&[(2350.0, 1100.0), (1900.0, 950.0), (1500.0, 850.0)]),
        trail(&[(2350.0, 1100.0), (2800.0, 950.0), (3300.0, 850.0)]),
        trail(&[(2380.0, 3000.0), (1800.0, 2950.0), (1300.0, 2950.0)]),
        trail(&[(2380.0, 3000.0), (2950.0, 2950.0), (3500.0, 2950.0)]),
    ];
    // two wavy cliff lines across the hills; the main road climbs through a pass in each
    let mut walls = cliff_band("cliff", 150.0, 4650.0, 2600.0, 30.0, 0.3, &[(line_x_at(&main, 2600.0), 340.0)]);
    walls.extend(cliff_band("cliff", 150.0, 4650.0, 1350.0, 30.0, 1.7, &[(line_x_at(&main, 1350.0), 340.0)]));
    // bandit fort (gap in the south fence for the road)
    walls.extend([
        ([2000.0, 150.0, 800.0, 30.0], "fence"),
        ([2000.0, 150.0, 30.0, 580.0], "fence"),
        ([2770.0, 150.0, 30.0, 580.0], "fence"),
        ([2000.0, 700.0, 270.0, 30.0], "fence"),
        ([2530.0, 700.0, 270.0, 30.0], "fence"),
        // palisades & boulders
        ([600.0, 1600.0, 300.0, 30.0], "fence"),
        ([3950.0, 2100.0, 300.0, 30.0], "fence"),
        ([1000.0, 500.0, 120.0, 90.0], "rock"),
        ([3800.0, 450.0, 120.0, 90.0], "rock"),
        ([300.0, 2300.0, 100.0, 100.0], "rock"),
        ([4400.0, 3000.0, 120.0, 80.0], "rock"),
    ]);
    s.walls = walls;
    s.portals = vec![portal(Edge::South, TOWN_ID, "Thành Trác Quận"), sk_portal(Edge::East, "dich_kinh", "Dịch Kinh", 25)];
    s.spawns = vec![
        sp("son_tac", 1300.0, 2950.0, 280.0, 6),
        sp("son_tac", 3500.0, 2950.0, 280.0, 6),
        sp("son_tac", 900.0, 1850.0, 320.0, 9),
        sp("son_tac", 3900.0, 1850.0, 320.0, 9),
        sp("son_tac", 1500.0, 850.0, 320.0, 9),
        sp("son_tac", 3300.0, 850.0, 320.0, 9),
        sp("son_tac", 2400.0, 430.0, 240.0, 12),
        sp("son_tac_dau_muc", 2400.0, 330.0, 0.0, 1),
    ];
    let upper = [150.0, 150.0, 4500.0, 2350.0];
    s.nodes = vec![
        ("quang_sat", upper, 8, None),
        ("quang_dong", upper, 4, None),
        ("thao_duoc", bbox(&foot), 6, Some(foot.clone())),
    ];
    s.scatter = vec![
        ("rock", [0.0, 0.0, W, H], 170, 40.0, None),
        ("pine", [0.0, 0.0, W, H], 45, 90.0, None),
        // peach trees only on the grassy foothills, pines up the hills
        ("tree", bbox(&foot), 10, 90.0, Some(foot.clone())),
        ("pine", bbox(&foot), 8, 90.0, Some(foot)),
    ];
    s.finish()
}

// ====================================================================== Mỏ Đá Nam (portal N → town)

fn mo_da_nam() -> MapDef {
    let mut s = Spec::new("mo_da_nam", "Mỏ Đá Nam", 184_0004, (1, 2));
    s.spawn = arrival(Edge::North);
    let mouth = blob(2400.0, 260.0, 1400.0, 460.0, 41, 0.18);
    let west_rock = blob(700.0, 2900.0, 650.0, 520.0, 42, 0.25);
    let east_rock = blob(4150.0, 2950.0, 620.0, 500.0, 43, 0.25);
    s.zones = vec![
        zone_rect("Mỏ Đá Nam", "mine", [0.0, 0.0, W, H]),
        zone_blob("Cửa Mỏ", "grass", mouth.clone()),
        zone_blob("Vách Tây", "hill", west_rock),
        zone_blob("Vách Đông", "hill", east_rock),
    ];
    let main = [(2400.0, 0.0), (2420.0, 600.0), (2350.0, 1200.0), (2400.0, 1800.0), (2450.0, 2500.0), (2400.0, 3150.0)];
    s.roads = vec![
        main_road(&main),
        trail(&[(2420.0, 600.0), (1800.0, 650.0), (1300.0, 750.0)]),
        trail(&[(2420.0, 600.0), (3000.0, 650.0), (3500.0, 750.0)]),
        branch(&[(2400.0, 1800.0), (1700.0, 1850.0), (1100.0, 1800.0)]),
        branch(&[(2400.0, 1800.0), (3100.0, 1850.0), (3700.0, 1800.0)]),
        trail(&[(2450.0, 2500.0), (2000.0, 2700.0), (1600.0, 2850.0)]),
        trail(&[(2450.0, 2500.0), (2850.0, 2700.0), (3200.0, 2850.0)]),
    ];
    let mut walls = cliff_band("mine_wall", 150.0, 4650.0, 1300.0, 30.0, 0.9, &[(line_x_at(&main, 1300.0), 340.0)]);
    walls.extend(cliff_band("mine_wall", 150.0, 4650.0, 2350.0, 30.0, 2.4, &[(line_x_at(&main, 2350.0), 340.0)]));
    walls.extend([
        ([700.0, 400.0, 120.0, 90.0], "rock"),
        ([4000.0, 350.0, 120.0, 90.0], "rock"),
        ([1700.0, 1600.0, 100.0, 100.0], "rock"),
        ([3300.0, 2050.0, 150.0, 80.0], "rock"),
        ([2000.0, 3350.0, 300.0, 60.0], "rock"),
        ([2900.0, 3300.0, 200.0, 70.0], "rock"),
    ]);
    s.walls = walls;
    s.portals = vec![portal(Edge::North, TOWN_ID, "Thành Trác Quận")];
    s.spawns = vec![
        // wolves around the mine mouth, bandits in the pits below
        sp("soi_xam", 1300.0, 750.0, 300.0, 10),
        sp("soi_xam", 3500.0, 750.0, 300.0, 10),
        sp("son_tac", 1100.0, 1800.0, 320.0, 8),
        sp("son_tac", 3700.0, 1800.0, 320.0, 8),
        sp("son_tac", 1600.0, 2850.0, 320.0, 8),
        sp("son_tac", 3200.0, 2850.0, 320.0, 8),
        sp("son_tac", 2400.0, 3250.0, 260.0, 8),
    ];
    let entry = [150.0, 150.0, 4500.0, 1050.0];
    let deep = [150.0, 1450.0, 4500.0, 2000.0];
    s.nodes = vec![
        ("quang_sat", entry, 10, None),
        ("quang_sat", deep, 18, None),
        ("quang_dong", entry, 6, None),
        ("quang_dong", deep, 14, None),
        ("mach_ngoc", [300.0, 2750.0, 4200.0, 750.0], 4, None),
    ];
    s.scatter = vec![
        ("rock", [0.0, 0.0, W, H], 220, 40.0, None),
        ("pine", bbox(&mouth), 25, 90.0, Some(mouth.clone())),
        ("tree", bbox(&mouth), 10, 90.0, Some(mouth)),
        ("minecart", deep, 6, 70.0, None),
        ("minecart", entry, 3, 70.0, None),
    ];
    // cave mouths set into the south face of the two cliff lines (deco only — the cliff above still blocks),
    // each with a mine cart parked beside it
    for (x, y) in [(1500.0, 1530.0), (3450.0, 2580.0)] {
        s.furniture.push(("cave".into(), x, y));
        s.furniture.push(("minecart".into(), x + 230.0, y + 20.0));
    }
    s.finish()
}

// ====================================================================== Doanh trại Khăn Vàng (portal E → town)

/// Fenced command tent area in the far south-west corner (gate on its east side).
pub const HQ: Rect = [150.0, 2450.0, 1000.0, 1000.0];

fn trai_khan_vang() -> MapDef {
    let mut s = Spec::new("trai_khan_vang", "Doanh trại Khăn Vàng", 184_0005, (0, 1));
    s.spawn = arrival(Edge::East);
    let outside = blob(4380.0, 1800.0, 700.0, 1350.0, 51, 0.18);
    let burnt = blob(1700.0, 350.0, 650.0, 330.0, 52, 0.25);
    s.zones = vec![
        zone_rect("Doanh trại Khăn Vàng", "camp", [0.0, 0.0, W, H]),
        zone_blob("Ngoài Trại", "grass", outside.clone()),
        zone_blob("Rừng Cháy", "forest", burnt.clone()),
        zone_rect("Lều Chỉ Huy", "camp", HQ),
    ];
    s.roads = vec![
        main_road(&[
            (4800.0, 1800.0), (4100.0, 1830.0), (3400.0, 1770.0), (2700.0, 1830.0), (2000.0, 1900.0),
            (1500.0, 2300.0), (1350.0, 2850.0), (1120.0, 2930.0), (800.0, 2950.0),
        ]),
        branch(&[(3400.0, 1770.0), (3300.0, 1200.0), (3100.0, 900.0)]),
        branch(&[(3400.0, 1770.0), (3300.0, 2300.0), (3100.0, 2700.0)]),
        branch(&[(2000.0, 1900.0), (2100.0, 1300.0), (2300.0, 1000.0)]),
        branch(&[(2000.0, 1900.0), (2200.0, 2400.0), (2300.0, 2700.0)]),
        trail(&[(2300.0, 1000.0), (1800.0, 950.0), (1300.0, 900.0)]),
        trail(&[(2000.0, 1900.0), (1500.0, 1650.0), (600.0, 1500.0)]),
    ];
    let (hx, hy, hw, hh) = (HQ[0], HQ[1], HQ[2], HQ[3]);
    s.walls = vec![
        // command tent palisade (gate y 2780..3080 on the east side)
        ([hx, hy, hw, 30.0], "fence"),
        ([hx, hy + hh - 30.0, hw, 30.0], "fence"),
        ([hx, hy, 30.0, hh], "fence"),
        ([hx + hw - 30.0, hy, 30.0, 330.0], "fence"),
        ([hx + hw - 30.0, 3080.0, 30.0, hy + hh - 3080.0], "fence"),
        // camp palisades
        ([2700.0, 650.0, 30.0, 300.0], "fence"),
        ([2700.0, 2650.0, 30.0, 300.0], "fence"),
        ([1100.0, 1280.0, 400.0, 30.0], "fence"),
        ([1950.0, 2950.0, 300.0, 30.0], "fence"),
        ([3700.0, 1250.0, 30.0, 300.0], "fence"),
        ([3700.0, 2150.0, 30.0, 300.0], "fence"),
        ([400.0, 700.0, 120.0, 90.0], "rock"),
        ([2600.0, 3300.0, 150.0, 80.0], "rock"),
    ];
    s.portals = vec![portal(Edge::East, TOWN_ID, "Thành Trác Quận")];
    s.spawns = vec![
        sp("khan_vang", 4000.0, 1000.0, 300.0, 8),
        sp("khan_vang", 4000.0, 2600.0, 300.0, 8),
        // hai cánh doanh (bắc / nam đường lớn): Khăn Vàng + Kỵ Binh Khăn Vàng (Sử Ký 184 "Kỵ binh hai cánh": diệt 15)
        sp("khan_vang", 3100.0, 900.0, 350.0, 7),
        sp("khan_vang", 3100.0, 2700.0, 350.0, 7),
        sp("khan_vang_ky_binh", 3100.0, 900.0, 350.0, 4),
        sp("khan_vang_ky_binh", 3100.0, 2700.0, 350.0, 4),
        sp("khan_vang", 2300.0, 1000.0, 380.0, 12),
        sp("khan_vang", 2300.0, 2700.0, 380.0, 12),
        sp("khan_vang", 1300.0, 900.0, 300.0, 12),
        sp("khan_vang", 1500.0, 1650.0, 320.0, 12),
        sp("khan_vang", 600.0, 1500.0, 300.0, 12),
        sp("khan_vang", 1700.0, 3150.0, 300.0, 12),
        sp("khan_vang_phu_thuy", 2300.0, 1000.0, 300.0, 4),
        sp("khan_vang_phu_thuy", 2300.0, 2700.0, 300.0, 4),
        sp("khan_vang_phu_thuy", 1500.0, 1650.0, 250.0, 4),
        sp("khan_vang_ky_binh", 2700.0, 1830.0, 0.0, 1),
        // boss inside the command tent area
        sp("trinh_vien_chi", 600.0, 2950.0, 0.0, 1),
    ];
    s.nodes = vec![("huyen_thiet", [150.0, 150.0, 1700.0, 2150.0], 4, None)];
    s.scatter = vec![
        // "Rừng Cháy": burnt trees (`prop_tree_burnt`)
        ("tree_burnt", bbox(&burnt), 28, 90.0, Some(burnt.clone())),
        ("tree", bbox(&outside), 15, 90.0, Some(outside)),
        ("tree", [0.0, 0.0, W, H], 20, 90.0, None),
        ("rock", [0.0, 0.0, W, H], 60, 40.0, None),
    ];
    s.furniture = vec![("flag".into(), hx + hw, 2770.0), ("flag".into(), hx + hw, 3090.0), ("fire".into(), 280.0, 2640.0)];
    let mut m = s.finish();
    // the map-wide tree rule may land inside "Rừng Cháy" → burn those too
    for d in m.deco.iter_mut() {
        if d.0 == "tree" && in_poly(&burnt, d.1, d.2) {
            d.0 = "tree_burnt".into();
        }
    }
    m.build_nav(&[]);
    fix_reach(&mut m, &[]);
    m
}

/// All maps; index 0 is the town (login / respawn map).
pub fn build_all() -> Vec<MapDef> {
    let mut v = vec![trac_quan(), rung_dong(), doi_bac(), mo_da_nam(), trai_khan_vang()];
    v.extend(v2::maps());
    v.extend(v3::maps());
    v.extend(v4::maps());
    v.extend(v5::maps());
    v.extend(v6::maps());
    v.extend(v7::maps());
    v.extend(v8::maps());
    v.extend(v9::maps());
    v.extend(v10::maps());
    v.extend(v11::maps());
    v.extend(v12::maps());
    v.extend(v13::maps());
    for m in v.iter_mut() {
        balance_spawns(m);
        unhide_camps(m);
    }
    v
}

// ------------------------------------------------------------------ bãi quái (spawn zone) — docs/SPAWN_ZONE.md

/// Vai trò map khi cân bằng bãi quái.
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Role {
    /// Trác Quận: thành khởi đầu, vòng bãi Thỏ Rừng cấp 1 quanh tường cho người mới.
    Start,
    /// Map trung tâm vùng (an toàn, NPC, hồi sinh): 2–4 bãi nhỏ ở góc xa.
    City,
    /// Map farm / vượt ải thường.
    Farm,
    /// Map farm đặc biệt (đại doanh địch): dày quái.
    Special,
}

pub fn map_role(id: &str) -> Role {
    if id == TOWN_ID {
        Role::Start
    } else if [V2_HUB, V3_HUB, V4_HUB, V5_HUB, V6_HUB, V7_HUB].contains(&id) {
        Role::City
    } else if id == "trai_khan_vang" {
        Role::Special
    } else {
        Role::Farm
    }
}

/// Tổng quái khai báo (= số quái tồn tại đồng thời tối đa mỗi kênh) theo vai trò.
pub fn role_total(r: Role) -> (u32, u32) {
    match r {
        Role::Start => (35, 60),
        Role::City => (0, 20),
        Role::Farm => (50, 100),
        Role::Special => (100, 125),
    }
}

/// Phần lòng bãi (lưới 40 px trong 85% bán kính) quái mọc được và nhìn thấy (`MapDef::spawn_ok`).
pub fn visible_frac(m: &MapDef, x: f32, y: f32, r: f32) -> f32 {
    let r = r * 0.85;
    let (mut n, mut ok) = (0u32, 0u32);
    let mut yy = y - r;
    while yy <= y + r {
        let mut xx = x - r;
        while xx <= x + r {
            if (xx - x).powi(2) + (yy - y).powi(2) <= r * r {
                n += 1;
                ok += m.spawn_ok(xx, yy, 12.0) as u32;
            }
            xx += 40.0;
        }
        yy += 40.0;
    }
    if n == 0 { 1.0 } else { ok as f32 / n as f32 }
}

pub const VISIBLE_MIN: f32 = 0.6;

/// Bãi đứng cạnh công trình đặt tay (bến, kho lương, nhà…) hay điểm khai thác mà lòng bãi < 60% nhìn thấy được:
/// dời tâm tối đa 320 px tới chỗ thoáng nhất, không đè bãi khác, đi bộ tới được.
fn unhide_camps(m: &mut MapDef) {
    let reach = m.nav.flood(m.nav.cell_of(m.spawn.0, m.spawn.1));
    for i in 0..m.spawns.len() {
        let s = &m.spawns[i];
        if !is_pack(s) || visible_frac(m, s.x, s.y, s.r) >= VISIBLE_MIN {
            continue;
        }
        let (ox, oy, r) = (s.x, s.y, s.r);
        let mut best: Option<(f32, f32, f32)> = None;
        for ring in 1..=8 {
            let d = ring as f32 * 40.0;
            for k in 0..(ring * 6) {
                let a = k as f32 * TAU / (ring * 6) as f32;
                let (x, y) = (ox + a.cos() * d, oy + a.sin() * d);
                if x < r || y < r || x > m.w - r || y > m.h - r || m.blocked(x, y, 40.0) || m.in_safe(x, y) || !m.nav.reach_near(&reach, x, y, 60.0) {
                    continue;
                }
                let clear = m.spawns.iter().enumerate().all(|(j, o)| {
                    j == i || o.r <= 0.0 || (o.x - ox).abs() < 1.0 && (o.y - oy).abs() < 1.0 || ((o.x - x).powi(2) + (o.y - y).powi(2)).sqrt() >= o.r + r
                });
                if !clear {
                    continue;
                }
                let v = visible_frac(m, x, y, r);
                if best.map_or(true, |b| v > b.2 + 0.02) {
                    best = Some((x, y, v));
                }
            }
            if best.map_or(false, |b| b.2 >= VISIBLE_MIN + 0.1) {
                break;
            }
        }
        if let Some((x, y, v)) = best.filter(|b| b.2 > visible_frac(m, ox, oy, r)) {
            // bãi trộn cùng tâm (Khăn Vàng + Phù Thủy) dời theo
            for o in m.spawns.iter_mut().filter(|o| (o.x - ox).abs() < 1.0 && (o.y - oy).abs() < 1.0) {
                o.x = x.round();
                o.y = y.round();
            }
            if v < VISIBLE_MIN {
                eprintln!("[mapgen] {}: bãi ({ox}, {oy}) chỉ nhìn thấy {:.0}% sau khi dời", m.id, v * 100.0);
            }
        }
    }
}

/// Tỉ lệ giữ lại cây rải ngẫu nhiên (scatter) so với số khai báo trong từng map — chỉnh ở đây để thưa / dày rừng.
pub const TREE_DENSITY: f32 = 0.6;

/// Prop có tán cây (che nhân vật đứng phía sau).
pub fn is_tree(k: &str) -> bool {
    ["tree", "pine", "willow", "bamboo", "vines", "ancient"].iter().any(|t| k.contains(t))
}

/// Vùng che của prop `k` đặt tại (x,y) đè vào lòng (85% bán kính) một bãi quái.
fn occludes_camp(k: &str, x: f32, y: f32, spawns: &[SpawnDef]) -> bool {
    let Some([w, h, pad]) = crate::data::occlude().get(k) else { return false };
    let (x0, x1, y0, y1) = (x - w / 2.0 - pad, x + w / 2.0 + pad, y - h + 30.0 - pad, y + pad);
    spawns.iter().filter(|s| s.r > 0.0).any(|s| {
        let (cx, cy) = (s.x.clamp(x0, x1), s.y.clamp(y0, y1));
        (cx - s.x).powi(2) + (cy - s.y).powi(2) < (s.r * 0.85).powi(2)
    })
}

/// Bãi thường (không phải boss / tinh anh đứng một mình ở tâm, r = 0).
pub fn is_pack(s: &SpawnDef) -> bool {
    s.r > 0.0 && s.count >= 3
}

pub const CAMP_MIN: u32 = 6;
pub const NEW_CAMP_R: f32 = 280.0;
/// Khe hở tối thiểu giữa mép hai bãi (để mỗi bãi có chỗ farm riêng + đường đi giữa các bãi).
pub const CAMP_GAP: f32 = 200.0;
/// Khoảng trống lớn trên map farm: chỗ đặt được bãi mới mà mép bãi gần nhất còn cách ≥ mức này → lấp (`fill_gaps`).
pub const GAP_FILL: f32 = 450.0;

/// Khe hở từ mép bãi bán kính `r` đặt ở (x,y) tới mép bãi / boss gần nhất (boss, tướng đứng một mình tính như bãi r 150).
fn camp_gap(m: &MapDef, x: f32, y: f32, r: f32) -> f32 {
    m.spawns.iter().map(|s| ((s.x - x).powi(2) + (s.y - y).powi(2)).sqrt() - s.r.max(150.0) - r).fold(f32::MAX, f32::min)
}

/// Chỗ đặt bãi bán kính `r` thoáng nhất trên map (xa mép các bãi khác nhất, lưới 100 px, cách mép map ≥ 400) thoả
/// `camp_spot_ok` (tránh `avoid` ≥ 600). Trả (x, y, khe hở tới mép bãi gần nhất — âm là đè bãi khác).
pub fn open_spot(m: &MapDef, r: f32, avoid: &[(f32, f32)], reach: &[bool]) -> Option<(f32, f32, f32)> {
    let mut best: Option<(f32, f32, f32)> = None;
    let mut y = 400.0;
    while y <= m.h - 400.0 {
        let mut x = 400.0;
        while x <= m.w - 400.0 {
            // khe hở trước (rẻ), kiểm tra chỗ đặt (đắt: chặn / che khuất) sau
            let gap = camp_gap(m, x, y, r);
            if best.map_or(true, |b| gap > b.2) && camp_spot_ok(m, x, y, r, avoid, reach) {
                best = Some((x, y, gap));
            }
            x += 100.0;
        }
        y += 100.0;
    }
    best
}

/// Map farm còn khoảng trống lớn (khe hở ≥ GAP_FILL): thêm bãi CAMP_MIN con, r 280 — loại quái của bãi gốc gần nhất
/// trong `native` (quái thường vốn có của map: đúng cấp, đúng vùng — thủy quái cạnh sông…) — tới khi hết khoảng trống
/// hoặc chạm trần tổng quái của vai trò. Trả số bãi đã thêm.
pub fn fill_gaps(m: &mut MapDef, native: &[(String, f32, f32)], avoid: &[(f32, f32)]) -> usize {
    if map_role(&m.id) != Role::Farm || native.is_empty() {
        return 0;
    }
    let max = role_total(Role::Farm).1;
    let reach = m.nav.flood(m.nav.cell_of(m.spawn.0, m.spawn.1));
    let mut added = 0;
    while m.spawns.iter().map(|s| s.count).sum::<u32>() + CAMP_MIN <= max {
        let Some((x, y, gap)) = open_spot(m, NEW_CAMP_R, avoid, &reach) else { break };
        if gap < GAP_FILL {
            break;
        }
        let d = |n: &(String, f32, f32)| (n.1 - x).powi(2) + (n.2 - y).powi(2);
        let mon = native.iter().min_by(|a, b| d(a).total_cmp(&d(b))).unwrap().0.clone();
        m.spawns.push(SpawnDef { mon, x, y, r: NEW_CAMP_R, count: CAMP_MIN });
        added += 1;
    }
    added
}

/// Map farm thiếu quái: nâng bãi 4–5 con lên 6, rồi thêm bãi (quái chính của map, 6–8 con, r 280)
/// vào chỗ trống xa các bãi khác nhất — không chắn, không trong thành / cổng / điểm vào / NPC, đi bộ tới được.
fn balance_spawns(m: &mut MapDef) {
    if map_role(&m.id) != Role::Farm {
        return;
    }
    for s in m.spawns.iter_mut() {
        if is_pack(s) && (4..CAMP_MIN).contains(&s.count) {
            s.count = CAMP_MIN;
        }
    }
    let total = |m: &MapDef| m.spawns.iter().map(|s| s.count).sum::<u32>();
    let min = role_total(Role::Farm).0;
    if total(m) >= min {
        return;
    }
    let mut by_mon: Vec<(String, u32)> = vec![];
    for s in m.spawns.iter().filter(|s| is_pack(s)) {
        match by_mon.iter_mut().find(|e| e.0 == s.mon) {
            Some(e) => e.1 += s.count,
            None => by_mon.push((s.mon.clone(), s.count)),
        }
    }
    let Some(main) = by_mon.iter().max_by_key(|e| e.1).map(|e| e.0.clone()) else { return };
    let npcs = npc_points(&m.id);
    let reach = m.nav.flood(m.nav.cell_of(m.spawn.0, m.spawn.1));
    while total(m) < min {
        let r = NEW_CAMP_R;
        let Some((x, y, _)) = open_spot(m, r, &npcs, &reach).filter(|b| b.2 >= CAMP_GAP + 50.0) else {
            eprintln!("[mapgen] {}: không còn chỗ trống cho bãi quái mới ({} con)", m.id, total(m));
            break;
        };
        let count = (min - total(m)).clamp(CAMP_MIN, 8);
        m.spawns.push(SpawnDef { mon: main.clone(), x, y, r, count });
    }
}

fn camp_spot_ok(m: &MapDef, x: f32, y: f32, r: f32, npcs: &[(f32, f32)], reach: &[bool]) -> bool {
    let far = |px: f32, py: f32, d: f32| (px - x).powi(2) + (py - y).powi(2) >= d * d;
    if m.blocked(x, y, 40.0) || m.in_safe(x, y) || !m.nav.reach_near(reach, x, y, 60.0) {
        return false;
    }
    // dải "Khu phố" Sử Ký (district.rs) nới ở mép Nam: phố có nhà, NPC — không đặt bãi trong / sát nó
    let pad = r + 150.0;
    if m.zones.iter().any(|z| z.name == "Khu phố" && x > z.rect[0] - pad && x < z.rect[0] + z.rect[2] + pad && y > z.rect[1] - pad && y < z.rect[1] + z.rect[3] + pad) {
        return false;
    }
    if !far(m.spawn.0, m.spawn.1, 700.0) || !npcs.iter().all(|n| far(n.0, n.1, 600.0)) {
        return false;
    }
    for p in &m.portals {
        if !far(p.rect[0] + p.rect[2] / 2.0, p.rect[1] + p.rect[3] / 2.0, 650.0) || !far(p.to_pos.0, p.to_pos.1, 650.0) {
            return false;
        }
    }
    // vùng farm thoáng: ≥ 12/16 điểm trên vòng 0,7r không bị chặn / không trong thành
    let free = (0..16)
        .filter(|i| {
            let a = *i as f32 * TAU / 16.0;
            let (px, py) = (x + a.cos() * r * 0.7, y + a.sin() * r * 0.7);
            !m.blocked(px, py, 16.0) && !m.in_safe(px, py) && m.portal_at(px, py).is_none()
        })
        .count();
    if free < 12 {
        return false;
    }
    // lòng bãi nhìn thấy được (không nằm giữa rừng / sau đá / sát nhà): ≥ 60% điểm lưới 64 px đạt spawn_ok
    let rr = r * 0.85;
    let (mut n, mut ok) = (0, 0);
    let mut yy = y - rr;
    while yy <= y + rr {
        let mut xx = x - rr;
        while xx <= x + rr {
            if (xx - x).powi(2) + (yy - y).powi(2) <= rr * rr {
                n += 1;
                ok += m.spawn_ok(xx, yy, 12.0) as u32;
            }
            xx += 64.0;
        }
        yy += 64.0;
    }
    ok * 10 >= n * 6
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_key_point_reachable_from_spawn_on_every_map() {
        let t0 = std::time::Instant::now();
        let maps = build_all();
        println!("build_all (with nav) {:?}", t0.elapsed());
        for m in &maps {
            let npcs = npc_points(&m.id);
            assert!(!m.blocked(m.spawn.0, m.spawn.1, 14.0), "{}: spawn blocked", m.id);
            let reach = m.nav.flood(m.nav.cell_of(m.spawn.0, m.spawn.1));
            let walk = m.nav.cost.iter().filter(|c| **c > 0).count();
            let solid = m.col.obs.iter().filter(|o| o.deco.is_some()).count();
            println!("{}: grid {}x{} walkable {} reachable {} deco obstacles {}", m.id, m.nav.gw, m.nav.gh, walk, reach.iter().filter(|r| **r).count(), solid);
            for (label, x, y, rad) in key_points(m, &npcs) {
                assert!(m.nav.reach_near(&reach, x, y, rad), "{}: {label} unreachable from spawn", m.id);
            }
        }
        // every portal's destination is free on the target map
        for m in &maps {
            for p in &m.portals {
                let d = maps.iter().find(|d| d.id == p.to).unwrap();
                assert!(!d.blocked(p.to_pos.0, p.to_pos.1, 14.0), "{} → {}: to_pos blocked", m.id, p.to);
            }
        }
    }

    #[test]
    fn deco_footprints_block_and_canopy_does_not() {
        let maps = build_all();
        let m = maps.iter().find(|m| m.id == "rung_dong").unwrap();
        let (_, x, y) = m.deco.iter().find(|d| d.0 == "tree").cloned().unwrap();
        assert!(m.blocked(x, y - 8.0, 14.0), "tree trunk must block");
        // 70 px above the trunk is canopy only (unless another prop is there)
        let above = (x, y - 70.0);
        if !m.col.obs.iter().any(|o| o.shape.hits(above.0, above.1, 14.0)) {
            assert!(!m.blocked(above.0, above.1, 14.0));
        }
    }
}


#[cfg(test)]
mod spawn_rules {
    use super::*;

    /// Quy tắc bãi quái (docs/SPAWN_ZONE.md) trên mọi map. In bảng thống kê khi chạy với --nocapture.
    #[test]
    fn spawn_zone_rules() {
        let mut bad = vec![];
        for m in build_all() {
            let role = map_role(&m.id);
            let (lo, hi) = role_total(role);
            let total: u32 = m.spawns.iter().map(|s| s.count).sum();
            let packs: Vec<&SpawnDef> = m.spawns.iter().filter(|s| is_pack(s)).collect();
            let mut sec = [false; 9];
            for s in &packs {
                sec[((s.y / m.h * 3.0) as usize).min(2) * 3 + ((s.x / m.w * 3.0) as usize).min(2)] = true;
            }
            let sectors = sec.iter().filter(|x| **x).count();
            println!("{:<22} {:<8} bãi {:>2} quái {:>3} ô {}/9", m.id, format!("{role:?}"), packs.len(), total, sectors);
            if total < lo || total > hi {
                bad.push(format!("{}: {:?} có {} quái, cần {}–{}", m.id, role, total, lo, hi));
            }
            if role == Role::City && !(2..=4).contains(&packs.len()) {
                bad.push(format!("{}: map thành cần 2–4 bãi, có {}", m.id, packs.len()));
            }
            // không dồn một góc: các bãi trải ra ít nhất 1/3 chiều rộng hoặc chiều cao map
            if packs.len() >= 2 {
                let (x0, x1) = packs.iter().fold((f32::MAX, f32::MIN), |a, s| (a.0.min(s.x), a.1.max(s.x)));
                let (y0, y1) = packs.iter().fold((f32::MAX, f32::MIN), |a, s| (a.0.min(s.y), a.1.max(s.y)));
                if x1 - x0 < m.w / 3.0 && y1 - y0 < m.h / 3.0 {
                    bad.push(format!("{}: các bãi dồn một góc", m.id));
                }
            }
            for (i, a) in packs.iter().enumerate() {
                // lòng bãi nhìn thấy được: không nằm giữa rừng, sau đá / nhà / lều (assets/occlude.json)
                let vis = visible_frac(&m, a.x, a.y, a.r);
                if vis < VISIBLE_MIN {
                    bad.push(format!("{}: bãi {} ({}, {}) chỉ {:.0}% nhìn thấy được", m.id, a.mon, a.x, a.y, vis * 100.0));
                }
                // đủ chỗ cho AoE lớn nhất (bán kính 200) khi bãi đông
                if role != Role::City && role != Role::Start && a.count >= CAMP_MIN && a.r < 220.0 {
                    bad.push(format!("{}: bãi {} ({}, {}) r {} < 220", m.id, a.mon, a.x, a.y, a.r));
                }
                // nhóm ≤ 3 con (Gấu Nâu…) là nhóm quái trâu / tinh anh có chủ ý, không tính
                if role == Role::Farm && (4..CAMP_MIN).contains(&a.count) {
                    bad.push(format!("{}: bãi {} ({}, {}) chỉ {} con", m.id, a.mon, a.x, a.y, a.count));
                }
                for b in &packs[i + 1..] {
                    let d = ((a.x - b.x).powi(2) + (a.y - b.y).powi(2)).sqrt();
                    // bãi trộn cùng tâm (Khăn Vàng + Phù Thủy) là cố ý
                    if d > 1.0 && d < a.r + b.r {
                        bad.push(format!("{}: bãi {} ({}, {}) đè bãi {} ({}, {})", m.id, a.mon, a.x, a.y, b.mon, b.x, b.y));
                    }
                }
            }
        }
        assert!(bad.is_empty(), "vi phạm quy tắc bãi quái:\n{}", bad.join("\n"));
    }
}
