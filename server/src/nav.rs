//! Navigation: collision shapes (ground footprint only, configured in `assets/collision.json`), a static
//! per-map navigation grid, A* (8-dir, no corner cutting, terrain cost) and line-of-sight path smoothing.
//!
//! Coordinates: everything here is in WORLD units (the same space as `MapDef`, entities and snapshots).
//! world → cell: `NavGrid::cell_of`; cell → world (centre): `NavGrid::centre`. The client converts world ↔ screen
//! with its camera only; nav never sees screen coordinates.

use serde_json::{json, Value};
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap};
use std::sync::OnceLock;

/// Player body radius (same as world::PLAYER_R). The nav grid is built for this radius.
pub const AGENT_R: f32 = 10.0;
/// Cost units (×10) per cell step for each terrain.
pub const COST_ROAD: u8 = 10;
pub const COST_GROUND: u8 = 12;

/// Terrain type of a nav cell.
pub const T_GROUND: u8 = 0;
pub const T_ROAD: u8 = 1;
pub const T_BRIDGE: u8 = 2;
pub const T_WATER: u8 = 3;
pub const T_OBSTACLE: u8 = 4;
pub const T_FORBIDDEN: u8 = 5;
pub const T_EDGE: u8 = 6;

// ------------------------------------------------------------------ shapes

#[derive(Clone, Debug, PartialEq)]
pub enum Shape {
    Circle { x: f32, y: f32, r: f32 },
    /// Axis-aligned box [x0, y0] .. [x1, y1].
    Box { x0: f32, y0: f32, x1: f32, y1: f32 },
    /// Convex or concave polygon (even-odd); `bb` = bounding box (x0, y0, x1, y1).
    Poly { pts: Vec<(f32, f32)>, bb: [f32; 4] },
}

fn seg_dist2(px: f32, py: f32, a: (f32, f32), b: (f32, f32)) -> f32 {
    let (dx, dy) = (b.0 - a.0, b.1 - a.1);
    let l2 = dx * dx + dy * dy;
    let t = if l2 > 0.0 { (((px - a.0) * dx + (py - a.1) * dy) / l2).clamp(0.0, 1.0) } else { 0.0 };
    let (cx, cy) = (a.0 + dx * t - px, a.1 + dy * t - py);
    cx * cx + cy * cy
}

impl Shape {
    pub fn rect(r: &[f32; 4]) -> Shape {
        Shape::Box { x0: r[0], y0: r[1], x1: r[0] + r[2], y1: r[1] + r[3] }
    }

    pub fn bbox(&self) -> [f32; 4] {
        match self {
            Shape::Circle { x, y, r } => [x - r, y - r, x + r, y + r],
            Shape::Box { x0, y0, x1, y1 } => [*x0, *y0, *x1, *y1],
            Shape::Poly { bb, .. } => *bb,
        }
    }

    /// Does a circle of radius `r` at (x, y) overlap this shape? (Box uses the same "grown rect" rule as the old
    /// wall check so existing walls behave exactly as before.)
    pub fn hits(&self, x: f32, y: f32, r: f32) -> bool {
        match self {
            Shape::Circle { x: cx, y: cy, r: cr } => {
                let rr = cr + r;
                (x - cx) * (x - cx) + (y - cy) * (y - cy) < rr * rr
            }
            Shape::Box { x0, y0, x1, y1 } => x > x0 - r && x < x1 + r && y > y0 - r && y < y1 + r,
            Shape::Poly { pts, bb } => {
                if x < bb[0] - r || x > bb[2] + r || y < bb[1] - r || y > bb[3] + r {
                    return false;
                }
                if crate::mapgen::in_poly(pts, x, y) {
                    return true;
                }
                let n = pts.len();
                (0..n).any(|i| seg_dist2(x, y, pts[i], pts[(i + 1) % n]) < r * r)
            }
        }
    }

    /// Compact JSON for the client: ["c",x,y,r] | ["b",x,y,w,h] | ["p",x0,y0,x1,y1,...].
    pub fn json(&self) -> Value {
        match self {
            Shape::Circle { x, y, r } => json!(["c", x, y, r]),
            Shape::Box { x0, y0, x1, y1 } => json!(["b", x0, y0, x1 - x0, y1 - y0]),
            Shape::Poly { pts, .. } => {
                let mut v = vec![json!("p")];
                for (x, y) in pts {
                    v.push(json!(x));
                    v.push(json!(y));
                }
                Value::Array(v)
            }
        }
    }
}

/// Shape template from collision.json, placed relative to a deco origin (centre of the sprite's bottom edge).
#[derive(Clone, Debug)]
pub enum ShapeDef {
    None,
    Circle { r: f32, dx: f32, dy: f32 },
    Box { w: f32, h: f32, dx: f32, dy: f32 },
    Poly(Vec<(f32, f32)>),
}

impl ShapeDef {
    fn parse(v: &Value) -> ShapeDef {
        let f = |k: &str| v[k].as_f64().unwrap_or(0.0) as f32;
        match v["shape"].as_str().unwrap_or("none") {
            "circle" => ShapeDef::Circle { r: f("r"), dx: f("dx"), dy: f("dy") },
            "box" => ShapeDef::Box { w: f("w"), h: f("h"), dx: f("dx"), dy: f("dy") },
            "poly" => ShapeDef::Poly(
                v["pts"]
                    .as_array()
                    .map(|a| a.iter().map(|p| (p[0].as_f64().unwrap_or(0.0) as f32, p[1].as_f64().unwrap_or(0.0) as f32)).collect())
                    .unwrap_or_default(),
            ),
            _ => ShapeDef::None,
        }
    }

    pub fn place(&self, x: f32, y: f32) -> Option<Shape> {
        match self {
            ShapeDef::None => None,
            ShapeDef::Circle { r, dx, dy } => Some(Shape::Circle { x: x + dx, y: y + dy, r: *r }),
            ShapeDef::Box { w, h, dx, dy } => {
                let (cx, by) = (x + dx, y + dy);
                Some(Shape::Box { x0: cx - w / 2.0, y0: by - h, x1: cx + w / 2.0, y1: by })
            }
            ShapeDef::Poly(rel) if rel.len() >= 3 => {
                let pts: Vec<(f32, f32)> = rel.iter().map(|(a, b)| (x + a, y + b)).collect();
                let mut bb = [f32::MAX, f32::MAX, f32::MIN, f32::MIN];
                for &(px, py) in &pts {
                    bb = [bb[0].min(px), bb[1].min(py), bb[2].max(px), bb[3].max(py)];
                }
                Some(Shape::Poly { pts, bb })
            }
            ShapeDef::Poly(_) => None,
        }
    }
}

pub struct Config {
    pub cell: f32,
    pub npc: ShapeDef,
    pub props: HashMap<String, ShapeDef>,
    pub forbidden: HashMap<String, Vec<[f32; 4]>>,
}

/// Collision table (parsed once from the embedded `assets/collision.json`).
pub fn config() -> &'static Config {
    static C: OnceLock<Config> = OnceLock::new();
    C.get_or_init(|| {
        let v: Value = serde_json::from_str(include_str!("../assets/collision.json")).expect("assets/collision.json");
        let props = v["props"].as_object().map(|o| o.iter().map(|(k, d)| (k.clone(), ShapeDef::parse(d))).collect()).unwrap_or_default();
        let forbidden = v["forbidden"]
            .as_object()
            .map(|o| {
                o.iter()
                    .filter_map(|(k, l)| {
                        let rects: Vec<[f32; 4]> = l
                            .as_array()?
                            .iter()
                            .filter_map(|r| {
                                let a = r.as_array()?;
                                let g = |i: usize| a.get(i).and_then(|x| x.as_f64()).unwrap_or(0.0) as f32;
                                Some([g(0), g(1), g(2), g(3)])
                            })
                            .collect();
                        Some((k.clone(), rects))
                    })
                    .collect()
            })
            .unwrap_or_default();
        Config { cell: v["nav_cell"].as_f64().unwrap_or(32.0) as f32, npc: ShapeDef::parse(&v["npc"]), props, forbidden }
    })
}

// ------------------------------------------------------------------ collision set (static obstacles)

pub struct Obstacle {
    /// wall kind (`town_wall`, `house_1`, `rock`…), deco kind (`tree`…) or `npc`.
    pub kind: String,
    pub shape: Shape,
    /// Index into `MapDef.deco` when the obstacle comes from a deco prop.
    pub deco: Option<usize>,
}

const BUCKET: f32 = 128.0;

/// Static obstacles bucketed on a 128-unit grid: `hits` only tests the few shapes near the point.
#[derive(Default)]
pub struct Collision {
    pub obs: Vec<Obstacle>,
    bw: i32,
    bh: i32,
    cells: Vec<Vec<u32>>,
}

impl Collision {
    pub fn new(w: f32, h: f32, obs: Vec<Obstacle>) -> Collision {
        let (bw, bh) = ((w / BUCKET).ceil() as i32 + 1, (h / BUCKET).ceil() as i32 + 1);
        let mut cells = vec![Vec::new(); (bw * bh) as usize];
        for (i, o) in obs.iter().enumerate() {
            let b = o.shape.bbox();
            let (x0, y0) = (((b[0] / BUCKET).floor() as i32).clamp(0, bw - 1), ((b[1] / BUCKET).floor() as i32).clamp(0, bh - 1));
            let (x1, y1) = (((b[2] / BUCKET).floor() as i32).clamp(0, bw - 1), ((b[3] / BUCKET).floor() as i32).clamp(0, bh - 1));
            for y in y0..=y1 {
                for x in x0..=x1 {
                    cells[(y * bw + x) as usize].push(i as u32);
                }
            }
        }
        Collision { obs, bw, bh, cells }
    }

    /// Index of the first obstacle a circle (x, y, r) overlaps.
    /// Có vật loại `kind` (vd "npc") nằm trong bán kính `d` quanh (x, y) không — chỉ xét các ô lưới lân cận.
    pub fn kind_near(&self, kind: &str, x: f32, y: f32, d: f32) -> bool {
        if self.bw == 0 {
            return false;
        }
        let x0 = (((x - d) / BUCKET).floor() as i32).clamp(0, self.bw - 1);
        let x1 = (((x + d) / BUCKET).floor() as i32).clamp(0, self.bw - 1);
        let y0 = (((y - d) / BUCKET).floor() as i32).clamp(0, self.bh - 1);
        let y1 = (((y + d) / BUCKET).floor() as i32).clamp(0, self.bh - 1);
        for by in y0..=y1 {
            for bx in x0..=x1 {
                for &i in &self.cells[(by * self.bw + bx) as usize] {
                    let o = &self.obs[i as usize];
                    if o.kind == kind && o.shape.hits(x, y, d) {
                        return true;
                    }
                }
            }
        }
        false
    }

    pub fn first_hit(&self, x: f32, y: f32, r: f32) -> Option<usize> {
        if self.bw == 0 {
            return None;
        }
        let x0 = (((x - r) / BUCKET).floor() as i32).clamp(0, self.bw - 1);
        let x1 = (((x + r) / BUCKET).floor() as i32).clamp(0, self.bw - 1);
        let y0 = (((y - r) / BUCKET).floor() as i32).clamp(0, self.bh - 1);
        let y1 = (((y + r) / BUCKET).floor() as i32).clamp(0, self.bh - 1);
        for by in y0..=y1 {
            for bx in x0..=x1 {
                for &i in &self.cells[(by * self.bw + bx) as usize] {
                    if self.obs[i as usize].shape.hits(x, y, r) {
                        return Some(i as usize);
                    }
                }
            }
        }
        None
    }

    pub fn hits(&self, x: f32, y: f32, r: f32) -> bool {
        self.first_hit(x, y, r).is_some()
    }

    /// Centre of the round obstacle (circle / polygon) a circle (x, y, r) overlaps — for tangent sliding.
    pub fn round_at(&self, x: f32, y: f32, r: f32) -> Option<(f32, f32)> {
        let i = self.first_hit(x, y, r)?;
        match &self.obs[i].shape {
            Shape::Circle { x, y, .. } => Some((*x, *y)),
            Shape::Poly { bb, .. } => Some(((bb[0] + bb[2]) / 2.0, (bb[1] + bb[3]) / 2.0)),
            Shape::Box { .. } => None,
        }
    }

    /// Every obstacle a circle (x, y, r) overlaps (appended to `out`, may repeat).
    pub fn all_hits(&self, x: f32, y: f32, r: f32, out: &mut Vec<usize>) {
        if self.bw == 0 {
            return;
        }
        let x0 = (((x - r) / BUCKET).floor() as i32).clamp(0, self.bw - 1);
        let x1 = (((x + r) / BUCKET).floor() as i32).clamp(0, self.bw - 1);
        let y0 = (((y - r) / BUCKET).floor() as i32).clamp(0, self.bh - 1);
        let y1 = (((y + r) / BUCKET).floor() as i32).clamp(0, self.bh - 1);
        for by in y0..=y1 {
            for bx in x0..=x1 {
                for &i in &self.cells[(by * self.bw + bx) as usize] {
                    if self.obs[i as usize].shape.hits(x, y, r) {
                        out.push(i as usize);
                    }
                }
            }
        }
    }

    pub fn json(&self) -> Value {
        Value::Array(self.obs.iter().map(|o| json!([o.kind, o.shape.json()])).collect())
    }
}

// ------------------------------------------------------------------ movement with sliding

/// Move (x, y) by `amount` along the unit direction (dx, dy), sliding along obstacles instead of stopping dead:
/// full step → the axis step with the larger component → the other axis → ±45° deflection (70 %, +45° first so the
/// choice is stable tick to tick = no jitter) → for round obstacles (tree trunk, rock, NPC) walk the tangent around
/// it (`round_at` gives the centre of the round obstacle at a point). A flat wall hit head-on stops you (no drifting
/// sideways). `blocked(x, y)` is the collision test. The client (world.gd `_move`) mirrors this for prediction.
pub fn slide(
    x: f32,
    y: f32,
    dx: f32,
    dy: f32,
    amount: f32,
    blocked: &dyn Fn(f32, f32) -> bool,
    round_at: &dyn Fn(f32, f32) -> Option<(f32, f32)>,
) -> (f32, f32, bool) {
    let (fx, fy) = (x + dx * amount, y + dy * amount);
    if !blocked(fx, fy) {
        return (fx, fy, true);
    }
    let major_x = dx.abs() >= dy.abs();
    let tries = if major_x { [(dx, 0.0), (0.0, dy)] } else { [(0.0, dy), (dx, 0.0)] };
    for (ax, ay) in tries {
        if ax.abs() + ay.abs() > 0.01 {
            let (nx, ny) = (x + ax * amount, y + ay * amount);
            if !blocked(nx, ny) {
                return (nx, ny, true);
            }
        }
    }
    let h = std::f32::consts::FRAC_1_SQRT_2;
    for sgn in [1.0f32, -1.0] {
        let (rx, ry) = (dx * h - dy * sgn * h, dx * sgn * h + dy * h);
        let (nx, ny) = (x + rx * amount * 0.9, y + ry * amount * 0.9);
        if !blocked(nx, ny) {
            return (nx, ny, true);
        }
    }
    if let Some((cx, cy)) = round_at(fx, fy) {
        let (ox, oy) = (x - cx, y - cy);
        let l = (ox * ox + oy * oy).sqrt();
        if l > 0.01 {
            // tangents (−oy, ox) / (oy, −ox): take the one closer to the wanted direction (+ side on a tie)
            let (t1x, t1y) = (-oy / l, ox / l);
            let side = if t1x * dx + t1y * dy >= -1e-3 { 1.0 } else { -1.0 };
            let (tx, ty) = (t1x * side, t1y * side);
            // only when the tangent still makes some progress (never walk backwards around it)
            if tx * dx + ty * dy > -0.2 {
                let (nx, ny) = (x + tx * amount * 0.95, y + ty * amount * 0.95);
                if !blocked(nx, ny) {
                    return (nx, ny, true);
                }
            }
        }
    }
    (x, y, false)
}

// ------------------------------------------------------------------ navigation grid

/// Static per-map grid. 4800×3600 at 32 units → 150×113 = 16 950 cells × 4 bytes ≈ 68 KB per map.
#[derive(Default)]
pub struct NavGrid {
    pub cell: f32,
    pub gw: i32,
    pub gh: i32,
    /// Step cost ×10 (0 = not walkable).
    pub cost: Vec<u8>,
    pub terrain: Vec<u8>,
    /// Obstacle index + 1 that blocks the cell (0 = none).
    pub obstacle: Vec<u16>,
}

pub type Cell = (i32, i32);

impl NavGrid {
    /// `classify(x, y)` → (terrain, obstacle idx) for a cell centre. Walkability = terrain ground/road/bridge.
    pub fn build(w: f32, h: f32, cell: f32, classify: impl Fn(f32, f32) -> (u8, Option<usize>)) -> NavGrid {
        let (gw, gh) = ((w / cell).ceil() as i32, (h / cell).ceil() as i32);
        let n = (gw * gh) as usize;
        let mut g = NavGrid { cell, gw, gh, cost: vec![0; n], terrain: vec![T_EDGE; n], obstacle: vec![0; n] };
        for cy in 0..gh {
            for cx in 0..gw {
                let i = (cy * gw + cx) as usize;
                let (x, y) = g.centre((cx, cy));
                let (t, o) = classify(x, y);
                g.terrain[i] = t;
                g.obstacle[i] = o.map(|o| (o + 1).min(u16::MAX as usize) as u16).unwrap_or(0);
                g.cost[i] = match t {
                    T_ROAD | T_BRIDGE => COST_ROAD,
                    T_GROUND => COST_GROUND,
                    _ => 0,
                };
            }
        }
        g
    }

    #[inline]
    pub fn idx(&self, c: Cell) -> usize {
        (c.1 * self.gw + c.0) as usize
    }
    #[inline]
    pub fn inside(&self, c: Cell) -> bool {
        c.0 >= 0 && c.1 >= 0 && c.0 < self.gw && c.1 < self.gh
    }
    #[inline]
    pub fn walkable(&self, c: Cell) -> bool {
        self.inside(c) && self.cost[self.idx(c)] > 0
    }
    pub fn cell_of(&self, x: f32, y: f32) -> Cell {
        (((x / self.cell).floor() as i32).clamp(0, self.gw - 1), ((y / self.cell).floor() as i32).clamp(0, self.gh - 1))
    }
    pub fn centre(&self, c: Cell) -> (f32, f32) {
        ((c.0 as f32 + 0.5) * self.cell, (c.1 as f32 + 0.5) * self.cell)
    }
    pub fn walkable_at(&self, x: f32, y: f32) -> bool {
        x >= 0.0 && y >= 0.0 && self.walkable(self.cell_of(x, y))
    }

    /// Nearest walkable cell (ring search, up to `max_r` cells away), optionally also passing `ok`.
    pub fn nearest_walkable(&self, c: Cell, max_r: i32, ok: &dyn Fn(Cell) -> bool) -> Option<Cell> {
        if self.walkable(c) && ok(c) {
            return Some(c);
        }
        for r in 1..=max_r {
            let mut best: Option<(Cell, i32)> = None;
            for dy in -r..=r {
                for dx in -r..=r {
                    if dx.abs() != r && dy.abs() != r {
                        continue;
                    }
                    let q = (c.0 + dx, c.1 + dy);
                    if self.walkable(q) && ok(q) {
                        let d = dx * dx + dy * dy;
                        if best.map(|b| d < b.1).unwrap_or(true) {
                            best = Some((q, d));
                        }
                    }
                }
            }
            if let Some(b) = best {
                return Some(b.0);
            }
        }
        None
    }

    /// A* (8 directions, diagonal only when both orthogonal neighbours are free = no corner cutting, terrain cost,
    /// octile heuristic). At most `budget` node expansions. `extra_block` lets callers forbid more cells (monsters:
    /// the safe zone). Returns (cells from start to end, reached goal?). When the goal is unreachable / budget runs
    /// out the path ends at the expanded cell closest to the goal (never empty if `s` is walkable).
    pub fn astar(&self, s: Cell, g: Cell, budget: usize, extra_block: &dyn Fn(Cell) -> bool) -> (Vec<Cell>, bool) {
        let free = |c: Cell| self.walkable(c) && !extra_block(c);
        if !free(s) {
            return (vec![], false);
        }
        let n = (self.gw * self.gh) as usize;
        let mut gcost = vec![u32::MAX; n];
        let mut parent = vec![u32::MAX; n];
        let h = |c: Cell| -> u32 {
            let (dx, dy) = ((c.0 - g.0).unsigned_abs(), (c.1 - g.1).unsigned_abs());
            let (lo, hi) = (dx.min(dy), dx.max(dy));
            (COST_ROAD as u32) * (hi - lo) + 14 * lo
        };
        let mut open = BinaryHeap::new();
        let si = self.idx(s);
        gcost[si] = 0;
        parent[si] = si as u32;
        open.push(Reverse((h(s), 0u32, si as u32)));
        let mut best = (h(s), si);
        let mut expanded = 0;
        let mut reached = false;
        while let Some(Reverse((_, gc, ci))) = open.pop() {
            let ci = ci as usize;
            if gc > gcost[ci] {
                continue;
            }
            let c = ((ci as i32) % self.gw, (ci as i32) / self.gw);
            let hc = h(c);
            if hc < best.0 {
                best = (hc, ci);
            }
            if c == g {
                reached = true;
                best = (0, ci);
                break;
            }
            expanded += 1;
            if expanded > budget {
                break;
            }
            for (dx, dy) in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)] {
                let q = (c.0 + dx, c.1 + dy);
                if !free(q) {
                    continue;
                }
                let diag = dx != 0 && dy != 0;
                if diag && (!free((c.0 + dx, c.1)) || !free((c.0, c.1 + dy))) {
                    continue;
                }
                let qi = self.idx(q);
                let step = self.cost[qi] as u32;
                let ng = gc + if diag { step * 14 / 10 } else { step };
                if ng < gcost[qi] {
                    gcost[qi] = ng;
                    parent[qi] = ci as u32;
                    open.push(Reverse((ng + h(q), ng, qi as u32)));
                }
            }
        }
        let mut out = vec![];
        let mut c = best.1;
        loop {
            out.push(((c as i32) % self.gw, (c as i32) / self.gw));
            if c == si {
                break;
            }
            c = parent[c] as usize;
        }
        out.reverse();
        (out, reached)
    }

    /// Line of sight on the grid: every cell touched by a corridor of half-width `half` around the segment is walkable.
    pub fn los(&self, a: (f32, f32), b: (f32, f32), half: f32, extra_block: &dyn Fn(Cell) -> bool) -> bool {
        let (dx, dy) = (b.0 - a.0, b.1 - a.1);
        let len = (dx * dx + dy * dy).sqrt();
        let steps = (len / (self.cell * 0.25)).ceil().max(1.0) as i32;
        let (nx, ny) = if len > 0.0 { (-dy / len * half, dx / len * half) } else { (0.0, 0.0) };
        let mut last = (-1, -1, -1);
        for i in 0..=steps {
            let t = i as f32 / steps as f32;
            let (x, y) = (a.0 + dx * t, a.1 + dy * t);
            for (k, (ox, oy)) in [(0.0, 0.0), (nx, ny), (-nx, -ny)].iter().enumerate() {
                let c = self.cell_of(x + ox, y + oy);
                if (k as i32, c.0, c.1) == last {
                    continue;
                }
                if !self.walkable(c) || extra_block(c) {
                    return false;
                }
                if k == 0 {
                    last = (0, c.0, c.1);
                }
            }
        }
        true
    }

    /// Greedy string-pulling: keep a waypoint only where the straight corridor to a later one is blocked.
    pub fn smooth(&self, pts: &[(f32, f32)], extra_block: &dyn Fn(Cell) -> bool) -> Vec<(f32, f32)> {
        if pts.len() <= 2 {
            return pts.to_vec();
        }
        let mut out = vec![pts[0]];
        let mut i = 0;
        while i < pts.len() - 1 {
            let mut j = pts.len() - 1;
            while j > i + 1 && !self.los(pts[i], pts[j], AGENT_R * 0.7, extra_block) {
                j -= 1;
            }
            out.push(pts[j]);
            i = j;
        }
        out
    }

    /// World-space path from `from` to `to`: blocked target → nearest walkable cell; A* (budget) + smoothing.
    /// Returns waypoints (excluding `from`), the goal actually used, and whether the goal was reached.
    pub fn find_path(&self, from: (f32, f32), to: (f32, f32), budget: usize, extra_block: &dyn Fn(Cell) -> bool) -> PathResult {
        let ok = |c: Cell| !extra_block(c);
        let none = PathResult { pts: vec![], goal: from, reached: false, adjusted: false };
        let Some(s) = self.nearest_walkable(self.cell_of(from.0, from.1), 6, &ok) else { return none };
        let gc0 = self.cell_of(to.0, to.1);
        let target_free = self.walkable(gc0) && !extra_block(gc0);
        let Some(g) = self.nearest_walkable(gc0, 16, &ok) else { return none };
        let goal = if target_free { to } else { self.centre(g) };
        if self.los(from, goal, AGENT_R * 0.7, extra_block) {
            return PathResult { pts: vec![goal], goal, reached: true, adjusted: !target_free };
        }
        let (cells, reached) = self.astar(s, g, budget, extra_block);
        if cells.is_empty() {
            return none;
        }
        let mut pts: Vec<(f32, f32)> = cells.iter().map(|c| self.centre(*c)).collect();
        pts[0] = from;
        if reached {
            *pts.last_mut().unwrap() = goal;
        }
        let mut out = self.smooth(&pts, extra_block);
        out.remove(0);
        let end = out.last().copied().unwrap_or(from);
        PathResult { pts: out, goal: if reached { goal } else { end }, reached, adjusted: !target_free || !reached }
    }

    /// Cells reachable from `s` (8-dir, no corner cutting).
    pub fn flood(&self, s: Cell) -> Vec<bool> {
        let mut seen = vec![false; (self.gw * self.gh) as usize];
        if !self.walkable(s) {
            return seen;
        }
        let mut q = std::collections::VecDeque::from([s]);
        seen[self.idx(s)] = true;
        while let Some(c) = q.pop_front() {
            for (dx, dy) in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)] {
                let n = (c.0 + dx, c.1 + dy);
                if !self.walkable(n) || seen[self.idx(n)] {
                    continue;
                }
                if dx != 0 && dy != 0 && (!self.walkable((c.0 + dx, c.1)) || !self.walkable((c.0, c.1 + dy))) {
                    continue;
                }
                seen[self.idx(n)] = true;
                q.push_back(n);
            }
        }
        seen
    }

    /// Is some cell within `rad` of (x, y) marked in `reach`?
    pub fn reach_near(&self, reach: &[bool], x: f32, y: f32, rad: f32) -> bool {
        let c = self.cell_of(x, y);
        let k = (rad / self.cell).ceil() as i32;
        for dy in -k..=k {
            for dx in -k..=k {
                let q = (c.0 + dx, c.1 + dy);
                if !self.inside(q) || !reach[self.idx(q)] {
                    continue;
                }
                let (qx, qy) = self.centre(q);
                if (qx - x).powi(2) + (qy - y).powi(2) <= rad * rad {
                    return true;
                }
            }
        }
        false
    }

    /// Run-length encoding for the client: per cell one char — x blocked/edge, w water, f forbidden, g ground,
    /// r road, b bridge; runs written as `<count><char>` (count omitted when 1), row-major.
    pub fn rle(&self) -> String {
        let ch = |t: u8| match t {
            T_GROUND => 'g',
            T_ROAD => 'r',
            T_BRIDGE => 'b',
            T_WATER => 'w',
            T_FORBIDDEN => 'f',
            _ => 'x',
        };
        let mut s = String::new();
        let mut run = 0usize;
        let mut cur = ' ';
        for &t in &self.terrain {
            let c = ch(t);
            if c == cur {
                run += 1;
                continue;
            }
            if run > 0 {
                if run > 1 {
                    s.push_str(&run.to_string());
                }
                s.push(cur);
            }
            cur = c;
            run = 1;
        }
        if run > 1 {
            s.push_str(&run.to_string());
        }
        if run > 0 {
            s.push(cur);
        }
        s
    }

    pub fn json(&self) -> Value {
        json!({"cell": self.cell, "w": self.gw, "h": self.gh, "rle": self.rle(), "cost": {"g": COST_GROUND, "r": COST_ROAD, "b": COST_ROAD}})
    }
}

pub struct PathResult {
    /// Waypoints after `from` (smoothed). Empty = no path.
    pub pts: Vec<(f32, f32)>,
    /// Goal used (= requested target, or the nearest walkable point when that was blocked / unreachable).
    pub goal: (f32, f32),
    pub reached: bool,
    /// True when the target had to be replaced (blocked or unreachable).
    pub adjusted: bool,
}

#[cfg(test)]
mod tests {
    use super::*;

    /// 20×20 cells of 32, a vertical wall at column 10 from row 0 to 15 (gap at the bottom).
    fn wall_grid() -> (NavGrid, Collision) {
        let col = Collision::new(640.0, 640.0, vec![Obstacle { kind: "wall".into(), shape: Shape::rect(&[320.0, 0.0, 32.0, 480.0]), deco: None }]);
        let g = NavGrid::build(640.0, 640.0, 32.0, |x, y| match col.first_hit(x, y, AGENT_R) {
            Some(i) => (T_OBSTACLE, Some(i)),
            None => (T_GROUND, None),
        });
        (g, col)
    }

    #[test]
    fn shapes_hit_footprint_only() {
        let c = Shape::Circle { x: 100.0, y: 100.0, r: 18.0 };
        assert!(c.hits(100.0, 120.0, 14.0));
        assert!(!c.hits(100.0, 140.0, 14.0));
        let p = ShapeDef::Poly(vec![(-40.0, -4.0), (0.0, -38.0), (40.0, -4.0), (0.0, 2.0)]).place(500.0, 500.0).unwrap();
        assert!(p.hits(500.0, 490.0, 0.0));
        assert!(p.hits(500.0, 510.0, 14.0)); // just below the base, within radius
        assert!(!p.hits(500.0, 440.0, 14.0)); // the sprite (canopy) above the footprint is not solid
        let b = ShapeDef::Box { w: 90.0, h: 24.0, dx: 0.0, dy: -2.0 }.place(0.0, 100.0).unwrap();
        assert_eq!(b, Shape::Box { x0: -45.0, y0: 74.0, x1: 45.0, y1: 98.0 });
    }

    #[test]
    fn config_parses() {
        let c = config();
        assert!(c.cell >= 16.0);
        // cây / nhà: box phủ cả thân + tán (tools/gen_collision_body.py) — không đi ra sau được
        assert!(matches!(c.props.get("tree"), Some(ShapeDef::Box { h, .. }) if *h > 60.0));
        assert!(matches!(c.props.get("bush"), Some(ShapeDef::None)));
    }

    #[test]
    fn astar_goes_around_wall_without_corner_cutting() {
        let (g, col) = wall_grid();
        let (cells, ok) = g.astar(g.cell_of(100.0, 100.0), g.cell_of(540.0, 100.0), 10_000, &|_| false);
        assert!(ok);
        // must pass under the wall (rows ≥ 15)
        assert!(cells.iter().any(|c| c.1 >= 15));
        for w in cells.windows(2) {
            let (a, b) = (w[0], w[1]);
            assert!((a.0 - b.0).abs() <= 1 && (a.1 - b.1).abs() <= 1);
            if a.0 != b.0 && a.1 != b.1 {
                assert!(g.walkable((b.0, a.1)) && g.walkable((a.0, b.1)), "corner cut at {a:?}->{b:?}");
            }
            let (x, y) = g.centre(b);
            assert!(!col.hits(x, y, AGENT_R));
        }
    }

    #[test]
    fn smoothing_reduces_waypoints_and_keeps_clearance() {
        let (g, col) = wall_grid();
        let r = g.find_path((100.0, 100.0), (540.0, 100.0), 10_000, &|_| false);
        assert!(r.reached);
        let (cells, _) = g.astar(g.cell_of(100.0, 100.0), g.cell_of(540.0, 100.0), 10_000, &|_| false);
        assert!(r.pts.len() < cells.len() / 3, "smoothed {} vs raw {}", r.pts.len(), cells.len());
        // walk the polyline: never inside the wall
        let mut prev = (100.0, 100.0);
        for &p in &r.pts {
            for i in 0..=50 {
                let t = i as f32 / 50.0;
                let (x, y) = (prev.0 + (p.0 - prev.0) * t, prev.1 + (p.1 - prev.1) * t);
                assert!(!col.hits(x, y, AGENT_R * 0.5), "segment crosses the wall at ({x},{y})");
            }
            prev = p;
        }
        // open ground: straight line, one waypoint
        let r2 = g.find_path((100.0, 100.0), (100.0, 500.0), 10_000, &|_| false);
        assert_eq!(r2.pts, vec![(100.0, 500.0)]);
    }

    #[test]
    fn blocked_target_snaps_to_nearest_walkable() {
        let (g, _) = wall_grid();
        let r = g.find_path((100.0, 100.0), (336.0, 200.0), 10_000, &|_| false);
        assert!(r.adjusted && r.reached);
        assert!(g.walkable_at(r.goal.0, r.goal.1));
        assert!((r.goal.0 - 336.0).abs() < 64.0 && (r.goal.1 - 200.0).abs() < 64.0);
    }

    #[test]
    fn unreachable_goal_returns_partial_path_within_budget() {
        // closed box around (500,100)
        let walls = [[440.0, 40.0, 140.0, 20.0], [440.0, 160.0, 140.0, 20.0], [440.0, 40.0, 20.0, 140.0], [560.0, 40.0, 20.0, 140.0]];
        let col = Collision::new(640.0, 640.0, walls.iter().map(|r| Obstacle { kind: "w".into(), shape: Shape::rect(r), deco: None }).collect());
        let g = NavGrid::build(640.0, 640.0, 32.0, |x, y| if col.hits(x, y, AGENT_R) { (T_OBSTACLE, None) } else { (T_GROUND, None) });
        let (cells, ok) = g.astar(g.cell_of(100.0, 500.0), g.cell_of(510.0, 110.0), 50_000, &|_| false);
        assert!(!ok && !cells.is_empty());
        let (cells2, ok2) = g.astar(g.cell_of(100.0, 500.0), g.cell_of(600.0, 600.0), 5, &|_| false);
        assert!(!ok2 && !cells2.is_empty()); // budget exhausted → best partial
    }

    #[test]
    fn slide_never_enters_and_slides_past_tree() {
        let tree = Shape::Circle { x: 200.0, y: 200.0, r: 18.0 };
        let blocked = |x: f32, y: f32| tree.hits(x, y, AGENT_R);
        let round = |x: f32, y: f32| if tree.hits(x, y, AGENT_R) { Some((200.0, 200.0)) } else { None };
        // walk head-on (+x) into the trunk: deflects and gets past instead of stopping dead
        let (mut x, mut y) = (120.0, 200.0);
        let mut stuck = 0;
        for _ in 0..60 {
            let (nx, ny, moved) = slide(x, y, 1.0, 0.0, 10.0, &blocked, &round);
            assert!(!blocked(nx, ny));
            if !moved {
                stuck += 1;
            }
            x = nx;
            y = ny;
        }
        assert_eq!(stuck, 0);
        assert!(x > 260.0, "slid past the trunk, x = {x}");
        // diagonal into a wall: slides along it
        let wall = Shape::rect(&[300.0, 0.0, 40.0, 600.0]);
        let wb = |x: f32, y: f32| wall.hits(x, y, AGENT_R);
        let (mut x, mut y) = (280.0, 300.0);
        for _ in 0..10 {
            let r = slide(x, y, 0.7071, 0.7071, 10.0, &wb, &|_, _| None);
            x = r.0;
            y = r.1;
        }
        assert!(x < 300.0 - AGENT_R + 0.01 && y > 360.0);
        // flat wall head-on: stops, no sideways drift
        let (mut x, mut y) = (250.0, 300.0);
        for _ in 0..20 {
            let r = slide(x, y, 1.0, 0.0, 10.0, &wb, &|_, _| None);
            x = r.0;
            y = r.1;
        }
        assert!(!wb(x, y) && x > 280.0 && (y - 300.0).abs() < 8.0, "pressed against the wall at ({x},{y})");
    }

    #[test]
    fn rle_roundtrip_len() {
        let (g, _) = wall_grid();
        let s = g.rle();
        let mut n = 0usize;
        let mut num = String::new();
        for ch in s.chars() {
            if ch.is_ascii_digit() {
                num.push(ch);
            } else {
                n += if num.is_empty() { 1 } else { num.parse::<usize>().unwrap() };
                num.clear();
            }
        }
        assert_eq!(n, (g.gw * g.gh) as usize);
    }
}
