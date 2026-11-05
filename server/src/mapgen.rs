//! Map 1 "Trác Quận" — 9600×7200. Layout: town in the centre, 4 zones around it, a river with
//! bridges between town and the east forest, roads as polylines with real widths.
//! Everything here is deterministic (seeded) so the server, the client and docs/map_layout.svg agree.

use crate::data::{MapDef, NodeDef, NpcPos, Rect, Road, SpawnDef, Zone};
use rand::{rngs::StdRng, Rng, SeedableRng};

pub const W: f32 = 9600.0;
pub const H: f32 = 7200.0;
pub const TOWN: Rect = [3700.0, 2800.0, 2200.0, 1600.0];
pub const SPAWN: (f32, f32) = (4800.0, 3650.0);
/// Bump when the layout changes so saved positions are reset to spawn.
pub const MAP_VER: u32 = 2;

/// Road widths (px): main 256, branch 160, trail 96. "street" = paved road inside town.
pub const W_MAIN: f32 = 256.0;
pub const W_BRANCH: f32 = 160.0;
pub const W_TRAIL: f32 = 96.0;

fn road(kind: &str, w: f32, pts: &[(f32, f32)]) -> Road {
    Road { kind: kind.into(), w, pts: pts.to_vec() }
}

pub fn roads() -> Vec<Road> {
    vec![
        // streets inside town (paved)
        road("street", W_MAIN, &[(4800.0, 2800.0), (4800.0, 4400.0)]),
        road("street", W_MAIN, &[(3700.0, 3600.0), (5900.0, 3600.0)]),
        // main roads from the 4 gates
        road("main", W_MAIN, &[(4800.0, 2800.0), (4800.0, 2200.0), (4750.0, 1500.0), (4800.0, 800.0)]),
        road("main", W_MAIN, &[(4800.0, 4400.0), (4800.0, 5000.0), (4850.0, 5800.0), (4800.0, 6600.0)]),
        road("main", W_MAIN, &[(5900.0, 3600.0), (6600.0, 3600.0), (7300.0, 3550.0), (8100.0, 3600.0), (9000.0, 3600.0)]),
        road("main", W_MAIN, &[(3700.0, 3600.0), (3000.0, 3600.0), (2200.0, 3650.0), (1400.0, 3600.0), (900.0, 3600.0)]),
        // branch roads to the camps
        road("branch", W_BRANCH, &[(4800.0, 2200.0), (4000.0, 1800.0), (3700.0, 1000.0)]),
        road("branch", W_BRANCH, &[(4800.0, 2200.0), (5600.0, 1800.0), (5900.0, 1000.0)]),
        road("branch", W_BRANCH, &[(4800.0, 5000.0), (4000.0, 5400.0), (3900.0, 6200.0)]),
        road("branch", W_BRANCH, &[(4800.0, 5000.0), (5600.0, 5400.0), (5800.0, 6200.0)]),
        road("branch", W_BRANCH, &[(7300.0, 3550.0), (7600.0, 2800.0), (8200.0, 2000.0)]),
        road("branch", W_BRANCH, &[(7300.0, 3550.0), (7600.0, 4400.0), (8200.0, 5200.0)]),
        road("branch", W_BRANCH, &[(3000.0, 3600.0), (2700.0, 2800.0), (1900.0, 2000.0), (1000.0, 1200.0)]),
        road("branch", W_BRANCH, &[(3000.0, 3600.0), (2700.0, 4400.0), (1900.0, 5200.0), (1000.0, 6000.0)]),
        // trails
        road("trail", W_TRAIL, &[(3700.0, 1000.0), (3000.0, 700.0), (2300.0, 900.0)]),
        road("trail", W_TRAIL, &[(5900.0, 1000.0), (6300.0, 1500.0), (6950.0, 1480.0), (7600.0, 1200.0), (8200.0, 2000.0)]),
        road("trail", W_TRAIL, &[(5800.0, 6200.0), (6300.0, 5700.0), (6950.0, 5600.0), (7600.0, 5600.0), (8200.0, 5200.0)]),
        road("trail", W_TRAIL, &[(8200.0, 2000.0), (8800.0, 1000.0)]),
        road("trail", W_TRAIL, &[(8200.0, 5200.0), (8800.0, 6300.0)]),
        road("trail", W_TRAIL, &[(3900.0, 6200.0), (3000.0, 6600.0), (2200.0, 6400.0)]),
        road("trail", W_TRAIL, &[(4800.0, 800.0), (4800.0, 300.0)]),
    ]
}

pub fn water() -> Vec<Road> {
    vec![road(
        "river",
        200.0,
        &[
            (6900.0, 0.0),
            (6850.0, 800.0),
            (6950.0, 1500.0),
            (6800.0, 2400.0),
            (6900.0, 3550.0),
            (6750.0, 4600.0),
            (6950.0, 5600.0),
            (6850.0, 6400.0),
            (6900.0, 7200.0),
        ],
    )]
}

/// Bridges: rectangles where the river can be crossed.
pub fn bridges() -> Vec<Rect> {
    vec![
        [6740.0, 3430.0, 320.0, 290.0], // main east road
        [6800.0, 1380.0, 300.0, 200.0], // north trail
        [6800.0, 5500.0, 300.0, 200.0], // south trail
    ]
}

pub fn zones() -> Vec<Zone> {
    let z = |name: &str, rect: Rect, ground: &str| Zone { name: name.into(), rect, ground: ground.into() };
    vec![
        z("Thành Trác Quận", TOWN, "town"),
        z("Đồi Bắc", [3300.0, 0.0, 3000.0, 2540.0], "hill"),
        z("Mỏ Đá Nam", [3300.0, 4740.0, 3000.0, 2460.0], "mine"),
        z("Rừng Đông", [6300.0, 0.0, 3300.0, 7200.0], "forest"),
        z("Doanh trại Khăn Vàng", [0.0, 0.0, 3300.0, 7200.0], "camp"),
    ]
}

/// (wall rect, kind) — kind is a hint for renderers: town_wall / house / cliff / fence / rock.
pub fn walls() -> Vec<(Rect, &'static str)> {
    let mut v: Vec<(Rect, &'static str)> = vec![];
    let (tx, ty, tw, th) = (TOWN[0], TOWN[1], TOWN[2], TOWN[3]);
    let gate = W_MAIN; // gate opening
    let t = 40.0;
    let half_w = (tw - gate) / 2.0;
    let half_h = (th - gate) / 2.0;
    // town walls with 4 gates
    v.push(([tx, ty, half_w, t], "town_wall"));
    v.push(([tx + half_w + gate, ty, half_w, t], "town_wall"));
    v.push(([tx, ty + th - t, half_w, t], "town_wall"));
    v.push(([tx + half_w + gate, ty + th - t, half_w, t], "town_wall"));
    v.push(([tx, ty, t, half_h], "town_wall"));
    v.push(([tx, ty + half_h + gate, t, half_h], "town_wall"));
    v.push(([tx + tw - t, ty, t, half_h], "town_wall"));
    v.push(([tx + tw - t, ty + half_h + gate, t, half_h], "town_wall"));
    // houses inside town (forge NW, shop NE, storage SW, stable SE, guild hall, market hall, 2 homes)
    for r in [
        [3850.0, 2930.0, 300.0, 180.0],
        [5450.0, 2930.0, 300.0, 180.0],
        [3850.0, 4120.0, 300.0, 180.0],
        [5450.0, 4120.0, 300.0, 180.0],
        [4250.0, 2900.0, 320.0, 170.0],
        [5030.0, 2900.0, 320.0, 170.0],
        [4250.0, 4170.0, 320.0, 170.0],
        [5030.0, 4170.0, 320.0, 170.0],
    ] {
        v.push((r, "house"));
    }
    // north hill cliffs with a pass for the main road; south mine cliffs likewise
    v.push(([3300.0, 2480.0, 1350.0, 60.0], "cliff"));
    v.push(([4950.0, 2480.0, 1350.0, 60.0], "cliff"));
    v.push(([3300.0, 4740.0, 1350.0, 60.0], "cliff"));
    v.push(([4950.0, 4740.0, 1350.0, 60.0], "cliff"));
    // boss fort (opening on the east side where the west road enters)
    v.push(([200.0, 3100.0, 800.0, 40.0], "fence"));
    v.push(([200.0, 4060.0, 800.0, 40.0], "fence"));
    v.push(([200.0, 3100.0, 40.0, 1000.0], "fence"));
    v.push(([960.0, 3100.0, 40.0, 350.0], "fence"));
    v.push(([960.0, 3750.0, 40.0, 350.0], "fence"));
    // bandit fort in the north (gap for the trail)
    v.push(([4400.0, 600.0, 280.0, 30.0], "fence"));
    v.push(([4920.0, 600.0, 280.0, 30.0], "fence"));
    // Yellow Turban palisades
    v.push(([1700.0, 1700.0, 30.0, 300.0], "fence"));
    v.push(([2100.0, 5300.0, 30.0, 300.0], "fence"));
    v.push(([1300.0, 3150.0, 400.0, 30.0], "fence"));
    v.push(([1300.0, 4100.0, 400.0, 30.0], "fence"));
    // rocks / cliffs in forest and mine
    for r in [
        [8000.0, 2950.0, 120.0, 80.0],
        [8500.0, 4300.0, 100.0, 100.0],
        [7800.0, 6400.0, 120.0, 90.0],
        [8900.0, 1500.0, 100.0, 100.0],
        [3500.0, 5600.0, 200.0, 80.0],
        [6000.0, 5900.0, 150.0, 80.0],
        [4300.0, 7000.0, 300.0, 60.0],
    ] {
        v.push((r, "rock"));
    }
    v
}

pub fn spawns() -> Vec<SpawnDef> {
    let sp = |mon: &str, x: f32, y: f32, r: f32, count: u32| SpawnDef { mon: mon.into(), x, y, r, count };
    vec![
        // Thỏ Rừng lv1 — grass right outside the gates
        sp("tho_rung", 6150.0, 3150.0, 250.0, 10),
        sp("tho_rung", 6150.0, 4050.0, 250.0, 10),
        sp("tho_rung", 4200.0, 2660.0, 150.0, 6),
        sp("tho_rung", 3500.0, 3200.0, 180.0, 8),
        sp("tho_rung", 3500.0, 4000.0, 180.0, 8),
        sp("tho_rung", 5300.0, 4580.0, 120.0, 6),
        // Sói Xám lv3 — forest, both sides of the river; mine entrance
        sp("soi_xam", 6500.0, 2200.0, 300.0, 10),
        sp("soi_xam", 6500.0, 5000.0, 300.0, 10),
        sp("soi_xam", 7600.0, 2800.0, 400.0, 12),
        sp("soi_xam", 7600.0, 4400.0, 400.0, 12),
        sp("soi_xam", 8200.0, 2000.0, 450.0, 12),
        sp("soi_xam", 8200.0, 5200.0, 450.0, 12),
        sp("soi_xam", 8800.0, 3600.0, 450.0, 14),
        sp("soi_xam", 4000.0, 5400.0, 350.0, 8),
        sp("soi_xam", 5600.0, 5400.0, 350.0, 8),
        // Sơn Tặc lv5 — north hill and deep mine
        sp("son_tac", 3700.0, 1000.0, 400.0, 12),
        sp("son_tac", 5900.0, 1000.0, 400.0, 12),
        sp("son_tac", 4800.0, 1500.0, 400.0, 12),
        sp("son_tac", 4800.0, 380.0, 300.0, 10),
        sp("son_tac", 6000.0, 2100.0, 300.0, 8),
        sp("son_tac", 3900.0, 6200.0, 400.0, 12),
        sp("son_tac", 5800.0, 6200.0, 400.0, 12),
        sp("son_tac", 4800.0, 6750.0, 350.0, 10),
        // Lính Khăn Vàng lv8 — the west camp, deeper = denser
        sp("khan_vang", 2700.0, 2800.0, 400.0, 12),
        sp("khan_vang", 2700.0, 4400.0, 400.0, 12),
        sp("khan_vang", 1900.0, 2000.0, 450.0, 12),
        sp("khan_vang", 1900.0, 5200.0, 450.0, 12),
        sp("khan_vang", 1500.0, 2900.0, 300.0, 10),
        sp("khan_vang", 1500.0, 4300.0, 300.0, 10),
        sp("khan_vang", 1000.0, 1200.0, 400.0, 12),
        sp("khan_vang", 1000.0, 6000.0, 400.0, 12),
        sp("khan_vang", 2300.0, 900.0, 300.0, 8),
        sp("khan_vang", 2200.0, 6400.0, 300.0, 8),
        // Boss in the fort deep west
        sp("trinh_vien_chi", 500.0, 3600.0, 0.0, 1),
    ]
}

pub fn npc_positions() -> Vec<NpcPos> {
    vec![
        ("luu_bi", 4690.0, 3540.0),
        ("truong_phi", 4910.0, 3540.0),
        ("quan_vu", 3860.0, 3560.0),
        ("tap_hoa", 5600.0, 3170.0),
        ("tho_ren", 4000.0, 3170.0),
        ("ma_phu", 5600.0, 4060.0),
        ("thu_kho", 4000.0, 4060.0),
        ("thuong_nhan", 5190.0, 3130.0),
        ("bang_hoi", 4410.0, 3130.0),
    ]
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

/// Builds the whole map (deco + nodes are scattered deterministically).
pub fn build() -> MapDef {
    let walls_k = walls();
    let roads = roads();
    let water = water();
    let bridges = bridges();
    let zones = zones();
    let mut rng = StdRng::seed_from_u64(184_0001);

    // "free" = not on walls, water, roads (with pad), not in town
    let free = |x: f32, y: f32, pad: f32| -> bool {
        if x < 60.0 || y < 60.0 || x > W - 60.0 || y > H - 60.0 {
            return false;
        }
        if walls_k.iter().any(|(w, _)| in_r(w, x, y, pad)) {
            return false;
        }
        if water.iter().any(|r| poly_dist(x, y, &r.pts) < r.w / 2.0 + pad) {
            return false;
        }
        if roads.iter().any(|r| poly_dist(x, y, &r.pts) < r.w / 2.0 + pad) {
            return false;
        }
        !in_r(&TOWN, x, y, pad)
    };

    // ---------------- nodes
    let mut nodes: Vec<NodeDef> = vec![];
    let place_nodes = |kind: &str, area: Rect, n: usize, nodes: &mut Vec<NodeDef>, rng: &mut StdRng| {
        let mut placed = 0;
        let mut tries = 0;
        while placed < n && tries < n * 200 {
            tries += 1;
            let x = rng.gen_range(area[0]..area[0] + area[2]);
            let y = rng.gen_range(area[1]..area[1] + area[3]);
            if !free(x, y, 50.0) || nodes.iter().any(|o| (o.x - x).abs() < 140.0 && (o.y - y).abs() < 140.0) {
                continue;
            }
            let id = nodes.len() as u32 + 1;
            nodes.push(NodeDef { id, kind: kind.into(), x: x.round(), y: y.round() });
            placed += 1;
        }
    };
    let mine = [3400.0, 4850.0, 2800.0, 2250.0];
    let forest_w = [6350.0, 300.0, 400.0, 6600.0];
    let forest_e = [7050.0, 300.0, 2400.0, 6600.0];
    place_nodes("quang_sat", mine, 36, &mut nodes, &mut rng);
    place_nodes("quang_dong", mine, 24, &mut nodes, &mut rng);
    place_nodes("cay", forest_w, 10, &mut nodes, &mut rng);
    place_nodes("cay", forest_e, 26, &mut nodes, &mut rng);
    place_nodes("thao_duoc", forest_w, 8, &mut nodes, &mut rng);
    place_nodes("thao_duoc", forest_e, 20, &mut nodes, &mut rng);
    place_nodes("thao_duoc", [5950.0, 2700.0, 340.0, 1900.0], 6, &mut nodes, &mut rng); // grass east of town
    // rare nodes, deep in zones
    place_nodes("cay_co_thu", [8700.0, 600.0, 800.0, 6000.0], 4, &mut nodes, &mut rng);
    place_nodes("mach_ngoc", [3500.0, 6650.0, 2600.0, 450.0], 4, &mut nodes, &mut rng);
    place_nodes("huyen_thiet", [2200.0, 600.0, 900.0, 6000.0], 4, &mut nodes, &mut rng);
    place_nodes("linh_chi", [8200.0, 600.0, 1300.0, 6000.0], 4, &mut nodes, &mut rng);

    // ---------------- deco
    let mut deco: Vec<(String, f32, f32)> = vec![];
    let scatter = |k: &str, area: Rect, n: usize, pad: f32, deco: &mut Vec<(String, f32, f32)>, rng: &mut StdRng| {
        let mut placed = 0;
        let mut tries = 0;
        while placed < n && tries < n * 60 {
            tries += 1;
            let x = rng.gen_range(area[0]..area[0] + area[2]);
            let y = rng.gen_range(area[1]..area[1] + area[3]);
            if !free(x, y, pad) || nodes.iter().any(|o| (o.x - x).abs() < 70.0 && (o.y - y).abs() < 70.0) {
                continue;
            }
            deco.push((k.to_string(), x.round(), y.round()));
            placed += 1;
        }
    };
    // forest (dense), grass outskirts, camp edges
    scatter("tree", [6300.0, 0.0, 3300.0, 7200.0], 520, 50.0, &mut deco, &mut rng);
    scatter("tree", [3300.0, 2540.0, 3000.0, 2200.0], 50, 60.0, &mut deco, &mut rng);
    scatter("tree", [0.0, 0.0, 3300.0, 7200.0], 90, 60.0, &mut deco, &mut rng);
    scatter("tree", [3300.0, 0.0, 3000.0, 2500.0], 50, 60.0, &mut deco, &mut rng);
    scatter("rock", [3300.0, 0.0, 3000.0, 2500.0], 130, 40.0, &mut deco, &mut rng);
    scatter("rock", [3300.0, 4800.0, 3000.0, 2400.0], 130, 40.0, &mut deco, &mut rng);
    scatter("rock", [0.0, 0.0, 3300.0, 7200.0], 50, 40.0, &mut deco, &mut rng);
    // town furniture
    let mut push = |k: &str, x: f32, y: f32| deco.push((k.to_string(), x, y));
    push("well", 4800.0, 3330.0);
    for (x, y) in [
        (4560.0, 3330.0), (5040.0, 3330.0), (4560.0, 3880.0), (5040.0, 3880.0),
        (3800.0, 3420.0), (3800.0, 3780.0), (5800.0, 3420.0), (5800.0, 3780.0),
        (4620.0, 2900.0), (4980.0, 2900.0), (4620.0, 4300.0), (4980.0, 4300.0),
        (4300.0, 3600.0), (5300.0, 3600.0),
    ] {
        push("lantern", x, y);
    }
    // camps: tents + fire + flag at each khan_vang / son_tac camp centre
    for s in spawns() {
        let (x, y) = (s.x, s.y);
        match s.mon.as_str() {
            "khan_vang" => {
                push("tent", x - 110.0, y - 60.0);
                push("tent", x + 120.0, y - 40.0);
                push("fire", x, y + 40.0);
                push("flag", x + 30.0, y - 150.0);
            }
            "son_tac" => {
                push("tent", x - 100.0, y - 50.0);
                push("fire", x + 40.0, y + 30.0);
            }
            "trinh_vien_chi" => {
                push("tent", x - 80.0, y - 220.0);
                push("tent", x + 120.0, y - 200.0);
                push("tent", x - 60.0, y + 260.0);
                push("fire", x + 150.0, y + 60.0);
                push("flag", 960.0, 3420.0);
                push("flag", 960.0, 3780.0);
            }
            _ => {}
        }
    }

    MapDef {
        id: "trac_quan".into(),
        name: "Trác Quận".into(),
        w: W,
        h: H,
        spawn: SPAWN,
        safe: TOWN,
        zones,
        walls: walls_k.iter().map(|(r, _)| *r).collect(),
        wall_kinds: walls_k.iter().map(|(_, k)| k.to_string()).collect(),
        deco,
        nodes,
        roads,
        water,
        bridges,
    }
}
