//! Integration test bot: `cargo run --bin bot -- ws://127.0.0.1:7777`
//! Creates characters, walks (grid path-finding around the map's walls), casts, does quest q1, shop, gather,
//! market, chat, kills a monster and goes through the town's east portal to Rừng Đông and back.
//! Everything positional (map size, walls, NPCs, nodes, portals) comes from `welcome` / `map_change`. Exit code 1 on failure.

/// Bán kính thân người chơi (= world::PLAYER_R trên server).
const BODY_R: f64 = 10.0;
use futures_util::{SinkExt, StreamExt};
use serde_json::{json, Value};
use std::time::{Duration, Instant};
use tokio::net::TcpStream;
use tokio_tungstenite::{connect_async, tungstenite::Message, MaybeTlsStream, WebSocketStream};

type Ws = WebSocketStream<MaybeTlsStream<TcpStream>>;

struct Bot {
    ws: Ws,
    id: u64,
    me: Value,
    defs: Value,
    map: Value,
    statics: std::collections::HashMap<u64, Value>,
    dynamic: std::collections::HashMap<u64, Value>,
    pos: (f64, f64),
    ents: Vec<Value>,
    toasts: Vec<String>,
    msgs: Vec<Value>,
    snaps: u32,
    /// Static obstacles of the current map: (kind, shape) from `map.obstacles`.
    obs: Vec<(String, Shape)>,
    /// Own positions from every snapshot (pathfinding checks).
    trail: Vec<(f64, f64)>,
    /// Monster positions seen inside an obstacle footprint / total monster samples.
    mon_inside: u32,
    mon_samples: u32,
}

#[derive(Clone, Debug)]
enum Shape {
    Circle(f64, f64, f64),
    Box(f64, f64, f64, f64),
    Poly(Vec<(f64, f64)>),
}

impl Shape {
    fn hits(&self, p: (f64, f64), r: f64) -> bool {
        match self {
            Shape::Circle(x, y, cr) => dist(p, (*x, *y)) < cr + r,
            Shape::Box(x, y, w, h) => p.0 > x - r && p.0 < x + w + r && p.1 > y - r && p.1 < y + h + r,
            Shape::Poly(pts) => {
                let n = pts.len();
                let mut inside = false;
                let mut j = n - 1;
                for i in 0..n {
                    let (a, b) = (pts[i], pts[j]);
                    if (a.1 > p.1) != (b.1 > p.1) && p.0 < (b.0 - a.0) * (p.1 - a.1) / (b.1 - a.1) + a.0 {
                        inside = !inside;
                    }
                    j = i;
                }
                inside || (0..n).any(|i| seg_dist(p, pts[i], pts[(i + 1) % n]) < r)
            }
        }
    }
    fn centre(&self) -> (f64, f64) {
        match self {
            Shape::Circle(x, y, _) => (*x, *y),
            Shape::Box(x, y, w, h) => (x + w / 2.0, y + h / 2.0),
            Shape::Poly(pts) => (pts.iter().map(|p| p.0).sum::<f64>() / pts.len() as f64, pts.iter().map(|p| p.1).sum::<f64>() / pts.len() as f64),
        }
    }
}

fn parse_obstacles(map: &Value) -> Vec<(String, Shape)> {
    let mut out = vec![];
    for o in map["obstacles"].as_array().cloned().unwrap_or_default() {
        let kind = o[0].as_str().unwrap_or("").to_string();
        let a: Vec<f64> = o[1].as_array().cloned().unwrap_or_default().iter().skip(1).map(|v| v.as_f64().unwrap_or(0.0)).collect();
        let shape = match o[1][0].as_str().unwrap_or("") {
            "c" if a.len() >= 3 => Shape::Circle(a[0], a[1], a[2]),
            "b" if a.len() >= 4 => Shape::Box(a[0], a[1], a[2], a[3]),
            "p" if a.len() >= 6 => Shape::Poly(a.chunks(2).map(|c| (c[0], c[1])).collect()),
            _ => continue,
        };
        out.push((kind, shape));
    }
    out
}

impl Bot {
    async fn connect(url: &str) -> Bot {
        let (ws, _) = connect_async(url).await.expect("connect");
        Bot { ws, id: 0, me: Value::Null, defs: Value::Null, map: Value::Null, statics: Default::default(), dynamic: Default::default(), pos: (0.0, 0.0), ents: vec![], toasts: vec![], msgs: vec![], snaps: 0, obs: vec![], trail: vec![], mon_inside: 0, mon_samples: 0 }
    }

    async fn send(&mut self, v: Value) {
        self.ws.send(Message::Text(v.to_string())).await.expect("send");
    }

    fn handle(&mut self, v: Value) {
        match v["t"].as_str().unwrap_or("") {
            "welcome" => {
                self.id = v["id"].as_u64().unwrap();
                self.defs = v["defs"].clone();
                self.map = v["map"].clone();
                self.obs = parse_obstacles(&self.map);
            }
            "map_change" => {
                self.map = v["map"].clone();
                self.obs = parse_obstacles(&self.map);
                self.pos = (v["x"].as_f64().unwrap_or(0.0), v["y"].as_f64().unwrap_or(0.0));
                self.dynamic.clear();
                self.statics.clear();
                self.ents.clear();
            }
            "me" => {
                if v["partial"] == true && self.me.is_object() {
                    for (k, val) in v.as_object().unwrap() {
                        self.me[k] = val.clone();
                    }
                } else {
                    self.me = v.clone();
                }
            }
            "ent" => {
                for e in v["e"].as_array().cloned().unwrap_or_default() {
                    if let Some(id) = e["id"].as_u64() {
                        self.statics.insert(id, e);
                    }
                }
            }
            "snap" => {
                self.snaps += 1;
                for g in v["gone"].as_array().cloned().unwrap_or_default() {
                    if let Some(id) = g.as_u64() {
                        self.dynamic.remove(&id);
                    }
                }
                for a in v["e"].as_array().cloned().unwrap_or_default() {
                    let Some(id) = a[0].as_u64() else { continue };
                    let mut e = self.statics.get(&id).cloned().unwrap_or_else(|| json!({"id": id}));
                    for (i, k) in ["id", "x", "y", "hp", "mhp", "a", "f", "d"].iter().enumerate() {
                        e[*k] = a[i].clone();
                    }
                    if id == self.id {
                        self.pos = (e["x"].as_f64().unwrap(), e["y"].as_f64().unwrap());
                        self.trail.push(self.pos);
                    } else if e["k"] == "m" && e["a"] != "dead" {
                        let p = (e["x"].as_f64().unwrap_or(0.0), e["y"].as_f64().unwrap_or(0.0));
                        self.mon_samples += 1;
                        if self.obs.iter().any(|o| o.1.hits(p, 4.0)) {
                            self.mon_inside += 1;
                        }
                    }
                    self.dynamic.insert(id, e);
                }
                self.ents = self.dynamic.values().cloned().collect();
            }
            "toast" | "err" => {
                let m = v["msg"].as_str().unwrap_or("").to_string();
                println!("    [{}] {}", v["t"].as_str().unwrap(), m);
                self.toasts.push(m);
            }
            _ => {}
        }
        if v["t"] != "snap" {
            self.msgs.push(v);
        }
    }

    async fn pump(&mut self, ms: u64) {
        let end = Instant::now() + Duration::from_millis(ms);
        while let Some(left) = end.checked_duration_since(Instant::now()) {
            match tokio::time::timeout(left, self.ws.next()).await {
                Ok(Some(Ok(Message::Text(t)))) => {
                    if let Ok(v) = serde_json::from_str::<Value>(&t) {
                        self.handle(v);
                    }
                }
                Ok(Some(Ok(_))) => {}
                _ => break,
            }
        }
    }

    async fn wait_for(&mut self, ms: u64, pred: impl Fn(&Bot) -> bool) -> bool {
        let end = Instant::now() + Duration::from_millis(ms);
        while Instant::now() < end {
            if pred(self) {
                return true;
            }
            self.pump(50).await;
        }
        pred(self)
    }

    fn got(&self, t: &str) -> bool {
        self.msgs.iter().any(|m| m["t"] == t)
    }

    fn bag_count(&self, item: &str) -> u64 {
        self.me["bag"]
            .as_array()
            .map(|b| b.iter().filter(|s| s["item"] == item).map(|s| s["qty"].as_u64().unwrap_or(0)).sum())
            .unwrap_or(0)
    }

    fn bag_slot(&self, item: &str) -> Option<usize> {
        self.me["bag"].as_array()?.iter().position(|s| s["item"] == item)
    }

    /// Straight-line walk (no path-finding) — used for the last few px and inside open areas.
    async fn walk_direct(&mut self, x: f64, y: f64, tol: f64, ms: u64) -> bool {
        let end = Instant::now() + Duration::from_millis(ms);
        while Instant::now() < end {
            let (dx, dy) = (x - self.pos.0, y - self.pos.1);
            let d = (dx * dx + dy * dy).sqrt();
            if d <= tol {
                self.send(json!({"t": "input", "dx": 0, "dy": 0})).await;
                self.pump(150).await;
                return true;
            }
            self.send(json!({"t": "input", "dx": dx / d, "dy": dy / d})).await;
            self.pump(100).await;
        }
        self.send(json!({"t": "input", "dx": 0, "dy": 0})).await;
        false
    }

    /// Walk to (x, y) along a grid path around the current map's walls / river; re-plans when stuck.
    async fn walk_to(&mut self, x: f64, y: f64, tol: f64, ms: u64) -> bool {
        let end = Instant::now() + Duration::from_millis(ms);
        let map_id = self.map["id"].clone();
        while Instant::now() < end {
            if self.map["id"] != map_id {
                return false; // went through a portal on the way
            }
            let path = find_path(&self.map, self.pos, (x, y));
            if path.is_empty() {
                println!("    no path from {:?} to ({x},{y})", self.pos);
                return self.walk_direct(x, y, tol, end.saturating_duration_since(Instant::now()).as_millis() as u64).await;
            }
            let mut i = 0;
            let mut last_progress = Instant::now();
            let mut best = f64::MAX;
            while Instant::now() < end && i < path.len() {
                if self.map["id"] != map_id {
                    return false;
                }
                // skip waypoints already close
                while i + 1 < path.len() && dist(self.pos, path[i]) < 22.0 {
                    i += 1;
                }
                let target = if i + 1 == path.len() { (x, y) } else { path[i] };
                let (dx, dy) = (target.0 - self.pos.0, target.1 - self.pos.1);
                let d = (dx * dx + dy * dy).sqrt();
                if i + 1 == path.len() && d <= tol {
                    self.send(json!({"t": "input", "dx": 0, "dy": 0})).await;
                    self.pump(150).await;
                    return true;
                }
                if d > 0.5 {
                    self.send(json!({"t": "input", "dx": dx / d, "dy": dy / d})).await;
                }
                self.pump(80).await;
                let rem = dist(self.pos, (x, y));
                if rem < best - 4.0 {
                    best = rem;
                    last_progress = Instant::now();
                } else if last_progress.elapsed() > Duration::from_millis(1500) {
                    break; // stuck (monster in the way / rounding) → re-plan
                }
            }
        }
        self.send(json!({"t": "input", "dx": 0, "dy": 0})).await;
        dist(self.pos, (x, y)) <= tol
    }

    /// Own snapshot positions inside an obstacle footprint (body radius `r`) since `from` in `trail`.
    fn trail_hits(&self, from: usize, r: f64) -> usize {
        self.trail[from..].iter().filter(|p| self.obs.iter().any(|o| o.1.hits(**p, r))).count()
    }

    /// Nearest obstacle of `kind` (circle/poly) to `p` whose west and east approach points are walkable.
    fn obstacle_near(&self, kind: &str, p: (f64, f64), max_d: f64, side: f64) -> Option<Shape> {
        let grid = nav_grid(&self.map)?;
        let walk = |q: (f64, f64)| {
            let (cs, gw, gh, ref f) = grid;
            let (cx, cy) = ((q.0 / cs) as i32, (q.1 / cs) as i32);
            cx >= 0 && cy >= 0 && cx < gw && cy < gh && f[(cy * gw + cx) as usize]
        };
        self.obs
            .iter()
            .filter(|o| o.0 == kind)
            .map(|o| o.1.clone())
            .filter(|sh| {
                let c = sh.centre();
                dist(c, p) < max_d && walk((c.0 - side, c.1)) && walk((c.0 + side, c.1)) && !self.obs.iter().any(|o| o.1.hits((c.0 - side, c.1), 16.0) || o.1.hits((c.0 + side, c.1), 16.0))
            })
            .min_by(|a, b| dist(a.centre(), p).partial_cmp(&dist(b.centre(), p)).unwrap())
    }

    /// `cast` with a `req` id → waits for the matching `cast_res` (Null on timeout).
    async fn cast_req(&mut self, mut v: Value) -> Value {
        let req = self.msgs.len() as u64 + 1_000_000 + self.snaps as u64 * 7;
        v["t"] = json!("cast");
        v["req"] = json!(req);
        self.send(v).await;
        let pred = move |b: &Bot| b.msgs.iter().any(|m| m["t"] == "cast_res" && m["req"] == req);
        self.wait_for(1500, pred).await;
        self.msgs.iter().rev().find(|m| m["t"] == "cast_res" && m["req"] == req).cloned().unwrap_or(Value::Null)
    }

    fn mp(&self) -> i64 {
        self.me["mp"].as_i64().unwrap_or(-1)
    }

    /// Test-only chat command (server needs TEST_CHEATS=1); waits out the chat cooldown.
    async fn cheat(&mut self, cmd: &str) {
        self.send(json!({"t": "chat", "ch": "world", "text": cmd})).await;
        self.pump(1600).await;
    }

    async fn pk_toggle(&mut self, on: bool) -> Value {
        let n = self.msgs.len();
        self.send(json!({"t": "pk_toggle", "on": on})).await;
        self.wait_for(1500, move |b| b.msgs[n..].iter().any(|m| m["t"] == "pk_res")).await;
        self.msgs[n..].iter().rev().find(|m| m["t"] == "pk_res").cloned().unwrap_or(Value::Null)
    }

    fn ent(&self, id: u64) -> Value {
        self.dynamic.get(&id).cloned().unwrap_or(Value::Null)
    }

    /// Hit player `tid` with the basic attack until it dies (or timeout); returns whether it died.
    async fn kill_player(&mut self, skill: &str, tid: u64, ms: u64) -> bool {
        let end = Instant::now() + Duration::from_millis(ms);
        while Instant::now() < end {
            let e = self.ent(tid);
            if e["a"] == "dead" || e["hp"] == 0 {
                return true;
            }
            let r = self.cast_req(json!({"skill": skill, "target": tid})).await;
            if r["ok"] == false && r["reason"] != "cooldown" && r["reason"] != "rate" {
                println!("    kill_player cast: {r}");
            }
            self.pump(250).await;
        }
        false
    }

    async fn login(&mut self, name: &str, cls: &str, gender: &str) -> bool {
        self.send(json!({"t": "login", "name": name, "pass": "123456", "cls": cls, "gender": gender})).await;
        self.wait_for(3000, |b| b.id > 0 && !b.me.is_null() && b.snaps > 0).await
    }
}

fn dist(a: (f64, f64), b: (f64, f64)) -> f64 {
    ((a.0 - b.0).powi(2) + (a.1 - b.1).powi(2)).sqrt()
}

const CELL: f64 = 20.0;
const CLEAR: f64 = 18.0; // player radius 14 + margin

fn arr4(v: &Value) -> [f64; 4] {
    let a = v.as_array().cloned().unwrap_or_default();
    let g = |i: usize| a.get(i).and_then(|x| x.as_f64()).unwrap_or(0.0);
    [g(0), g(1), g(2), g(3)]
}

fn seg_dist(p: (f64, f64), a: (f64, f64), b: (f64, f64)) -> f64 {
    let (dx, dy) = (b.0 - a.0, b.1 - a.1);
    let l2 = dx * dx + dy * dy;
    let t = if l2 > 0.0 { (((p.0 - a.0) * dx + (p.1 - a.1) * dy) / l2).clamp(0.0, 1.0) } else { 0.0 };
    dist(p, (a.0 + dx * t, a.1 + dy * t))
}

/// Same rule as MapDef::blocked (walls grown by the radius, river except on bridges, map edges).
fn blocked(map: &Value, p: (f64, f64), r: f64) -> bool {
    let (w, h) = (map["w"].as_f64().unwrap_or(0.0), map["h"].as_f64().unwrap_or(0.0));
    if p.0 < r || p.1 < r || p.0 > w - r || p.1 > h - r {
        return true;
    }
    for wl in map["walls"].as_array().cloned().unwrap_or_default() {
        let q = arr4(&wl);
        if p.0 > q[0] - r && p.0 < q[0] + q[2] + r && p.1 > q[1] - r && p.1 < q[1] + q[3] + r {
            return true;
        }
    }
    for river in map["water"].as_array().cloned().unwrap_or_default() {
        let pts: Vec<(f64, f64)> = river["pts"]
            .as_array()
            .cloned()
            .unwrap_or_default()
            .iter()
            .map(|q| (q[0].as_f64().unwrap_or(0.0), q[1].as_f64().unwrap_or(0.0)))
            .collect();
        let rw = river["w"].as_f64().unwrap_or(0.0);
        let d = pts.windows(2).map(|s| seg_dist(p, s[0], s[1])).fold(f64::MAX, f64::min);
        if d < rw / 2.0 + r * 0.5 {
            let on_bridge = map["bridges"].as_array().cloned().unwrap_or_default().iter().any(|b| {
                let q = arr4(b);
                p.0 >= q[0] && p.0 <= q[0] + q[2] && p.1 >= q[1] && p.1 <= q[1] + q[3]
            });
            return !on_bridge;
        }
    }
    false
}

/// Decoded server nav grid (`map.nav`): (cell size, width, height, walkable per cell).
fn nav_grid(map: &Value) -> Option<(f64, i32, i32, Vec<bool>)> {
    let nav = &map["nav"];
    let (cell, gw, gh) = (nav["cell"].as_f64()?, nav["w"].as_i64()? as i32, nav["h"].as_i64()? as i32);
    let mut free = Vec::with_capacity((gw * gh) as usize);
    let mut num = String::new();
    for ch in nav["rle"].as_str()?.chars() {
        if ch.is_ascii_digit() {
            num.push(ch);
            continue;
        }
        let n: usize = if num.is_empty() { 1 } else { num.parse().ok()? };
        num.clear();
        free.extend(std::iter::repeat(matches!(ch, 'g' | 'r' | 'b')).take(n));
    }
    (free.len() == (gw * gh) as usize).then_some((cell, gw, gh, free))
}

/// BFS on the server's nav grid (falls back to a CELL grid rebuilt from walls / water for old servers);
/// 8-neighbour, no corner cutting; returns waypoint cell centres from start to goal.
fn find_path(map: &Value, from: (f64, f64), to: (f64, f64)) -> Vec<(f64, f64)> {
    let (cs, gw, gh, free) = match nav_grid(map) {
        Some(g) => g,
        None => {
            let (w, h) = (map["w"].as_f64().unwrap_or(0.0), map["h"].as_f64().unwrap_or(0.0));
            let (gw, gh) = ((w / CELL) as i32, (h / CELL) as i32);
            let mut free = vec![false; (gw * gh) as usize];
            for y in 0..gh {
                for x in 0..gw {
                    free[(y * gw + x) as usize] = !blocked(map, ((x as f64 + 0.5) * CELL, (y as f64 + 0.5) * CELL), CLEAR);
                }
            }
            (CELL, gw, gh, free)
        }
    };
    let centre = |c: (i32, i32)| ((c.0 as f64 + 0.5) * cs, (c.1 as f64 + 0.5) * cs);
    let cell = |p: (f64, f64)| (((p.0 / cs) as i32).clamp(0, gw - 1), ((p.1 / cs) as i32).clamp(0, gh - 1));
    // nearest free cell to a point (start / goal may sit right against a wall)
    let snap = |p: (f64, f64)| -> Option<(i32, i32)> {
        let c = cell(p);
        for r in 0..8 {
            let mut best: Option<((i32, i32), f64)> = None;
            for dy in -r..=r {
                for dx in -r..=r {
                    let q = (c.0 + dx, c.1 + dy);
                    if q.0 < 0 || q.1 < 0 || q.0 >= gw || q.1 >= gh || !free[(q.1 * gw + q.0) as usize] {
                        continue;
                    }
                    let d = dist(centre(q), p);
                    if best.map(|b| d < b.1).unwrap_or(true) {
                        best = Some((q, d));
                    }
                }
            }
            if let Some(b) = best {
                return Some(b.0);
            }
        }
        None
    };
    let (Some(s), Some(g)) = (snap(from), snap(to)) else { return vec![] };
    let mut prev = vec![-1i32; (gw * gh) as usize];
    let idx = |c: (i32, i32)| (c.1 * gw + c.0) as usize;
    prev[idx(s)] = idx(s) as i32;
    let mut q = std::collections::VecDeque::from([s]);
    while let Some(c) = q.pop_front() {
        if c == g {
            break;
        }
        for (dx, dy) in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)] {
            let n = (c.0 + dx, c.1 + dy);
            if n.0 < 0 || n.1 < 0 || n.0 >= gw || n.1 >= gh || !free[idx(n)] || prev[idx(n)] != -1 {
                continue;
            }
            if dx != 0 && dy != 0 && (!free[idx((c.0 + dx, c.1))] || !free[idx((c.0, c.1 + dy))]) {
                continue;
            }
            prev[idx(n)] = idx(c) as i32;
            q.push_back(n);
        }
    }
    if prev[idx(g)] == -1 {
        return vec![];
    }
    let mut out = vec![];
    let mut c = idx(g);
    while c != idx(s) {
        out.push(centre(((c as i32 % gw), (c as i32 / gw))));
        c = prev[c] as usize;
    }
    out.reverse();
    out
}

fn npc_pos(b: &Bot, id: &str) -> (f64, f64) {
    let n = b.defs["npcs"].as_array().unwrap().iter().find(|n| n["id"] == id).unwrap().clone();
    (n["x"].as_f64().unwrap(), n["y"].as_f64().unwrap())
}

fn portal_of(b: &Bot, to: &str) -> Value {
    b.map["portals"].as_array().and_then(|l| l.iter().find(|p| p["to"] == to).cloned()).unwrap_or(Value::Null)
}

fn rect_centre(r: &Value) -> (f64, f64) {
    let q = arr4(r);
    (q[0] + q[2] / 2.0, q[1] + q[3] / 2.0)
}

struct T {
    fails: u32,
}
impl T {
    fn check(&mut self, ok: bool, what: &str) {
        if ok {
            println!("PASS  {what}");
        } else {
            println!("FAIL  {what}");
            self.fails += 1;
        }
    }
}

/// Minimal HTTP/1.1 request to the admin web (127.0.0.1). Err = could not connect.
async fn admin_http(port: u16, method: &str, path: &str, token: Option<&str>, body: &str) -> Result<(u16, String), String> {
    use tokio::io::{AsyncReadExt, AsyncWriteExt};
    let mut s = TcpStream::connect(("127.0.0.1", port)).await.map_err(|e| e.to_string())?;
    let tok = token.map(|t| format!("X-Admin-Token: {t}\r\n")).unwrap_or_default();
    let req = format!("{method} {path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\n{tok}Content-Type: application/json\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{body}", body.len());
    s.write_all(req.as_bytes()).await.map_err(|e| e.to_string())?;
    let mut out = vec![];
    let _ = tokio::time::timeout(Duration::from_secs(10), s.read_to_end(&mut out)).await;
    let txt = String::from_utf8_lossy(&out).to_string();
    let code = txt.split(' ').nth(1).and_then(|c| c.parse().ok()).unwrap_or(0);
    let body = txt.split_once("\r\n\r\n").map(|x| x.1.to_string()).unwrap_or_default();
    Ok((code, body))
}

async fn admin_checks(t: &mut T, a: &mut Bot, name: &str) {
    let port: u16 = std::env::var("BOT_ADMIN_PORT").ok().and_then(|p| p.parse().ok()).unwrap_or(7780);
    let token = std::env::var("BOT_ADMIN_TOKEN").unwrap_or_default();
    if token.is_empty() {
        let r = admin_http(port, "POST", "/api/state", None, "{}").await;
        t.check(matches!(r, Err(_)) || matches!(r, Ok((c, _)) if c == 404 || c == 401), "admin: tắt khi không có ADMIN_TOKEN (không có cổng admin)");
        return;
    }
    let page = admin_http(port, "GET", "/", None, "").await;
    t.check(matches!(&page, Ok((200, b)) if b.contains("Admin")), "admin: GET / trả trang UI");
    let r = admin_http(port, "POST", "/api/state", None, "{}").await;
    let r2 = admin_http(port, "POST", "/api/state", Some("sai-token-123456"), "{}").await;
    t.check(matches!(r, Ok((401, _))) && matches!(r2, Ok((401, _))), "admin: API thiếu/sai token → 401");
    let before = a.bag_count("da_cuong_hoa");
    let body = json!({"name": name, "item": "da_cuong_hoa", "qty": 3}).to_string();
    let r = admin_http(port, "POST", "/api/give", Some(&token), &body).await;
    let api_ok = matches!(&r, Ok((200, b)) if b.contains("\"ok\":true"));
    let ok = a.wait_for(2000, move |b| b.bag_count("da_cuong_hoa") == before + 3).await;
    t.check(api_ok && ok, "admin: give-item (token) → người chơi online nhận ngay");
}

#[tokio::main]
async fn main() {
    let url = std::env::args().nth(1).unwrap_or_else(|| "ws://127.0.0.1:7777".into());
    let suffix = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).unwrap().as_millis() % 100000;
    let mut t = T { fails: 0 };

    // ---------------------------------------------------------- bot A
    let mut a = Bot::connect(&url).await;
    t.check(a.login(&format!("botA{suffix}"), "chien", "nu").await, "login + welcome/me/snap (new char)");
    t.check(a.defs["items"].as_object().map(|o| o.len() >= 40).unwrap_or(false), "defs.items >= 40");
    t.check(a.defs["skills"]["c_1"]["name"] == "Hoành Tảo Thiên Quân", "defs.skills.c_1");
    t.check(a.me["gender"] == "nu" && a.me["cls"] == "chien", "me.gender / me.cls");
    t.check(a.bag_count("binh_hp") == 5 && a.me["equip"]["weapon"]["item"] == "kiem_go", "starter kit");
    t.check(a.me["gold"] == 100 && a.me["lv"] == 1 && a.me["sp"] == 1, "starter gold/lv/sp");
    // admin web (local only): BOT_ADMIN_TOKEN set → server must run with the same ADMIN_TOKEN; unset → admin must be off
    admin_checks(&mut t, &mut a, &format!("botA{suffix}")).await;
    if std::env::args().any(|x| x == "--only-admin") {
        println!("\n{} lỗi", t.fails);
        std::process::exit(if t.fails == 0 { 0 } else { 1 });
    }
    let me_ent = a.ents.iter().find(|e| e["id"].as_u64() == Some(a.id)).cloned().unwrap_or(Value::Null);
    t.check(me_ent["s"] == "nu" && me_ent["c"] == "chien" && me_ent["k"] == "p", "snap self entity (s/c/k)");

    // ping
    a.send(json!({"t": "ping", "c": 42})).await;
    let ok = a.wait_for(1000, |b| b.msgs.iter().any(|m| m["t"] == "pong" && m["c"] == 42)).await;
    t.check(ok, "ping/pong");

    // skill up
    a.send(json!({"t": "skill_up", "skill": "c_1"})).await;
    let ok = a.wait_for(1000, |b| b.me["skills"]["c_1"] == 1 && b.me["sp"] == 0).await;
    t.check(ok, "skill_up c_1");

    // ride without mount → toast
    a.toasts.clear();
    a.send(json!({"t": "ride"})).await;
    let ok = a.wait_for(1000, |b| !b.toasts.is_empty()).await;
    t.check(ok && a.me["riding"] == false, "ride without mount rejected");

    // quest q1
    let (lx, ly) = npc_pos(&a, "luu_bi");
    a.walk_to(lx, ly + 50.0, 20.0, 5000).await;
    a.send(json!({"t": "quest_accept", "quest": "q1"})).await;
    let ok = a.wait_for(1000, |b| b.me["quests"]["active"].as_array().map(|q| q.iter().any(|q| q["id"] == "q1")).unwrap_or(false)).await;
    t.check(ok, "quest_accept q1");
    let (tx_, ty_) = npc_pos(&a, "truong_phi");
    a.walk_to(tx_, ty_ + 50.0, 20.0, 5000).await;
    a.send(json!({"t": "npc", "npc": "truong_phi"})).await;
    let ok = a
        .wait_for(1000, |b| {
            b.got("npc_open")
                && b.me["quests"]["active"].as_array().map(|q| q.iter().any(|q| q["id"] == "q1" && q["done"] == true)).unwrap_or(false)
        })
        .await;
    t.check(ok, "talk truong_phi → npc_open + q1 done");
    a.send(json!({"t": "quest_turnin", "quest": "q1"})).await;
    let ok = a
        .wait_for(1000, |b| {
            b.me["quests"]["done"].as_array().map(|d| d.iter().any(|q| q == "q1")).unwrap_or(false)
                && b.me["gold"] == 200
                && b.bag_count("binh_hp") == 10
        })
        .await;
    t.check(ok, "quest_turnin q1 → +100 gold, +5 binh_hp, exp");
    t.check(a.me["exp"].as_u64().unwrap_or(0) == 50, "q1 exp 50");

    // ---------------------------------------------------------- market with bot B
    let mut b = Bot::connect(&url).await;
    t.check(b.login(&format!("botB{suffix}"), "cung", "nam").await, "bot B login");
    let (mx_, my_) = npc_pos(&a, "thuong_nhan");
    a.walk_to(mx_, my_ + 50.0, 20.0, 6000).await;
    b.walk_to(mx_, my_ + 60.0, 20.0, 6000).await;
    let slot = a.bag_slot("binh_hp").unwrap();
    a.send(json!({"t": "market_list", "slot": slot, "qty": 3, "price": 50})).await;
    let ok = a
        .wait_for(1500, |b| {
            b.bag_count("binh_hp") == 7
                && b.msgs.iter().any(|m| m["t"] == "market" && m["mine"].as_array().map(|x| x.len() == 1).unwrap_or(false))
        })
        .await;
    t.check(ok, "market_list 3 binh_hp @50");
    b.send(json!({"t": "market_query", "q": "bình máu"})).await;
    let ok = b.wait_for(1000, |x| x.got("market")).await;
    let lid = b
        .msgs
        .iter()
        .rev()
        .find(|m| m["t"] == "market")
        .and_then(|m| m["listings"].as_array()?.iter().find(|l| l["seller"].as_str().unwrap_or("").starts_with("botA")).cloned())
        .map(|l| l["id"].clone());
    t.check(ok && lid.is_some(), "market_query finds listing");
    if let Some(id) = lid {
        b.send(json!({"t": "market_buy", "id": id})).await;
        let ok = b.wait_for(1000, |x| x.bag_count("binh_hp") == 8 && x.me["gold"] == 50).await;
        t.check(ok, "market_buy (B gold 100→50, +3 binh_hp)");
        let ok = a.wait_for(1000, |x| x.me["gold"] == 248).await;
        t.check(ok, "seller receives 48 (50 - 5% tax floor)");
    }
    // chat
    b.send(json!({"t": "chat", "ch": "world", "text": "Xin chào Trác Quận"})).await;
    let ok = a.wait_for(1000, |x| x.msgs.iter().any(|m| m["t"] == "chat" && m["text"] == "Xin chào Trác Quận")).await;
    t.check(ok, "world chat delivered");
    // guild query
    b.send(json!({"t": "guild_query"})).await;
    let ok = b
        .wait_for(1000, |x| {
            x.msgs.iter().any(|m| m["t"] == "guild_info" && m["info"].is_null() && m.get("info").is_some())
                && x.msgs.iter().any(|m| m["t"] == "guild_list" && m["list"].is_array())
        })
        .await;
    t.check(ok, "guild_query → guild_info + guild_list");
    b.send(json!({"t": "guild_create", "name": "Dao Vien"})).await;
    let ok = b.wait_for(1000, |x| x.toasts.iter().any(|s| s.contains("Quan bang hội") || s.contains("cấp"))).await;
    t.check(ok, "guild_create rejected (too far / low level)");
    // ---------------------------------------------------------- chat: eid, pm (whisper), near
    let (aname, bname) = (format!("botA{suffix}"), format!("botB{suffix}"));
    let bid = b.id;
    t.check(
        a.msgs.iter().any(|m| m["t"] == "chat" && m["ch"] == "world" && m["eid"].as_u64() == Some(bid)),
        "world chat carries sender eid",
    );
    b.pump(1600).await;
    b.send(json!({"t": "chat", "ch": "pm", "to": aname.to_uppercase(), "text": "Thì thầm 1"})).await;
    let ok = a.wait_for(1000, |x| x.msgs.iter().any(|m| m["t"] == "chat" && m["ch"] == "pm" && m["text"] == "Thì thầm 1" && m["from"] == bname.as_str() && m["to"] == aname.as_str())).await;
    t.check(ok, "pm delivered to recipient (case-insensitive name)");
    let ok = b.wait_for(1000, |x| x.msgs.iter().any(|m| m["t"] == "chat" && m["ch"] == "pm" && m["text"] == "Thì thầm 1" && m["to"] == aname.as_str())).await;
    t.check(ok, "pm echoed to sender");
    b.toasts.clear();
    b.send(json!({"t": "chat", "ch": "pm", "to": aname, "text": "Thì thầm 2"})).await;
    let ok = b.wait_for(1000, |x| x.toasts.iter().any(|s| s == "Nói chậm thôi!")).await;
    a.pump(300).await;
    t.check(ok && !a.msgs.iter().any(|m| m["text"] == "Thì thầm 2"), "pm rate-limited");
    b.send(json!({"t": "chat", "ch": "pm", "to": format!("khongco{suffix}"), "text": "alo"})).await;
    let ok = b.wait_for(1000, |x| x.toasts.iter().any(|s| s == "Người chơi không trực tuyến")).await;
    t.check(ok, "pm to offline/unknown → toast");
    b.send(json!({"t": "chat", "ch": "pm", "to": bname, "text": "tự nói"})).await;
    let ok = b.wait_for(1000, |x| x.toasts.iter().any(|s| s.contains("chính mình"))).await;
    t.check(ok && !b.msgs.iter().any(|m| m["text"] == "tự nói"), "pm to self rejected");
    b.pump(1600).await;
    b.send(json!({"t": "chat", "ch": "near", "text": "Gần 1"})).await;
    let ok = a.wait_for(1000, |x| x.msgs.iter().any(|m| m["t"] == "chat" && m["ch"] == "near" && m["text"] == "Gần 1" && m["eid"].as_u64() == Some(bid))).await;
    t.check(ok, "near chat reaches nearby player (same instance)");
    // A walks far away (> AOI) → doesn't hear B's near chat
    let far = a.defs["npcs"].as_array().cloned().unwrap_or_default().into_iter()
        .filter(|n| n["map"] == "trac_quan")
        .map(|n| (n["x"].as_f64().unwrap_or(0.0), n["y"].as_f64().unwrap_or(0.0)))
        .max_by(|p, q| dist(*p, b.pos).total_cmp(&dist(*q, b.pos)))
        .unwrap_or((0.0, 0.0));
    a.walk_to(far.0, far.1 + 50.0, 30.0, 15000).await;
    b.pump(200).await;
    let d = dist(a.pos, b.pos);
    b.pump(1000).await;
    b.send(json!({"t": "chat", "ch": "near", "text": "Gần 2"})).await;
    a.pump(800).await;
    b.wait_for(1000, |x| x.msgs.iter().any(|m| m["text"] == "Gần 2")).await;
    println!("    near test distance {d:.0}");
    t.check(d > 1150.0 && !a.msgs.iter().any(|m| m["text"] == "Gần 2") && b.msgs.iter().any(|m| m["text"] == "Gần 2"), "near chat not heard beyond AOI");
    drop(b);

    t.check(a.statics.get(&a.id).map(|e| e["k"] == "p").unwrap_or(false), "ent message for self");
    let n_portals = a.map["portals"].as_array().map(|p| p.len()).unwrap_or(0);
    t.check(
        a.map["id"] == "trac_quan" && a.map["w"] == 4800.0 && a.map["h"] == 3600.0 && n_portals == 4,
        "town map 4800×3600 with 4 portals",
    );
    let maps_ok = a.msgs.iter().any(|m| m["t"] == "welcome" && m["maps"].as_array().map(|l| l.len() == 5).unwrap_or(false));
    t.check(maps_ok, "welcome.maps lists 5 maps");
    let npcs_ok = a.defs["npcs"].as_array().map(|l| l.iter().all(|n| n["map"].is_string() && n["x"].is_number())).unwrap_or(false);
    t.check(npcs_ok, "defs.npcs carry map + position");
    a.send(json!({"t": "channel_list"})).await;
    let ok = a.wait_for(1000, |b| b.msgs.iter().any(|m| m["t"] == "channels" && m["list"].is_array())).await;
    t.check(ok, "channels list");

    // ---------------------------------------------------------- shop
    let (sx, sy) = npc_pos(&a, "tap_hoa");
    t.check(a.walk_to(sx, sy + 60.0, 25.0, 20000).await, "walk to tạp hóa");
    a.send(json!({"t": "shop_buy", "shop": "tap_hoa", "item": "binh_mp", "qty": 2})).await;
    let ok = a.wait_for(1000, |x| x.bag_count("binh_mp") == 2 && x.me["gold"] == 208).await;
    t.check(ok, "shop_buy 2 binh_mp (-40 gold)");
    let slot = a.bag_slot("binh_mp").unwrap_or(0);
    a.send(json!({"t": "shop_sell", "slot": slot, "qty": 1})).await;
    let ok = a.wait_for(1000, |x| x.bag_count("binh_mp") == 1 && x.me["gold"].as_u64().unwrap_or(0) > 208).await;
    t.check(ok, "shop_sell 1 binh_mp");
    let gold_now = a.me["gold"].as_u64().unwrap_or(0);

    // ---------------------------------------------------------- combat: rabbits in the grass ring outside the east gate
    let east = portal_of(&a, "rung_dong");
    let (ex, ey) = rect_centre(&east["rect"]);
    t.check(a.walk_to(ex - 500.0, ey, 40.0, 30000).await, "walk out of the east gate");
    let start_exp = a.me["exp"].as_u64().unwrap_or(0);
    let start_lv = a.me["lv"].as_u64().unwrap_or(1);
    let mut cast_c1 = false;
    let end = Instant::now() + Duration::from_secs(60);
    let mut killed = false;
    // search points: north-east and south-east of the gate road (rabbit camps sit in the grass ring)
    let search = [(ex - 300.0, ey - 650.0), (ex - 300.0, ey + 650.0), (ex - 900.0, ey - 650.0), (ex - 900.0, ey + 650.0)];
    let mut si = 0;
    while Instant::now() < end {
        let target = a
            .ents
            .iter()
            .filter(|e| e["k"] == "m" && e["mt"] == "tho_rung" && e["a"] != "dead")
            .min_by(|x, y| {
                let dx = |e: &Value| (e["x"].as_f64().unwrap() - a.pos.0).powi(2) + (e["y"].as_f64().unwrap() - a.pos.1).powi(2);
                dx(x).partial_cmp(&dx(y)).unwrap()
            })
            .cloned();
        let Some(m) = target else {
            let (px, py) = search[si % search.len()];
            si += 1;
            a.walk_to(px, py, 40.0, 8000).await;
            continue;
        };
        let (mx, my) = (m["x"].as_f64().unwrap(), m["y"].as_f64().unwrap());
        a.walk_direct(mx, my, 45.0, 1500).await;
        if !cast_c1 {
            a.send(json!({"t": "cast", "skill": "c_1"})).await;
            cast_c1 = true;
            a.pump(200).await;
        }
        a.send(json!({"t": "cast", "skill": "c_basic", "target": m["id"]})).await;
        a.pump(750).await;
        if a.me["exp"].as_u64().unwrap_or(0) > start_exp || a.me["lv"].as_u64().unwrap_or(1) > start_lv {
            killed = true;
            break;
        }
    }
    t.check(a.msgs.iter().any(|m| m["t"] == "fx" && m["k"] == "dmg"), "fx dmg received");
    t.check(a.msgs.iter().any(|m| m["t"] == "fx" && m["k"] == "skill" && m["skill"] == "c_1"), "fx skill c_1");
    t.check(killed, "killed a Thỏ Rừng → exp gained");
    // out-of-range: a living monster > 250px away given as target → rejected `range`, no cooldown started
    let far = a
        .ents
        .iter()
        .filter(|e| e["k"] == "m" && e["a"] != "dead")
        .find(|e| dist(a.pos, (e["x"].as_f64().unwrap(), e["y"].as_f64().unwrap())) > 250.0)
        .cloned();
    match far {
        Some(m) => {
            a.pump(800).await; // basic attack cooldown over
            let r = a.cast_req(json!({"skill": "c_basic", "target": m["id"]})).await;
            println!("    out-of-range cast_res: {r}");
            t.check(r["ok"] == false && r["reason"] == "range", "cast at out-of-range target rejected (reason range)");
        }
        None => t.check(false, "cast at out-of-range target rejected (no far monster seen)"),
    }
    let ok = a.wait_for(1500, |x| x.got("loot") || x.me["gold"].as_u64().unwrap_or(0) > gold_now).await;
    t.check(ok, "loot message");

    // ---------------------------------------------------------- gathering: nearest thao_duoc node
    let (node, nx, ny) = {
        let n = a.map["nodes"]
            .as_array()
            .unwrap()
            .iter()
            .filter(|n| n["kind"] == "thao_duoc")
            .min_by(|x, y| {
                let d = |n: &Value| (n["x"].as_f64().unwrap() - a.pos.0).powi(2) + (n["y"].as_f64().unwrap() - a.pos.1).powi(2);
                d(x).partial_cmp(&d(y)).unwrap()
            })
            .unwrap()
            .clone();
        (n["id"].as_u64().unwrap(), n["x"].as_f64().unwrap(), n["y"].as_f64().unwrap())
    };
    println!("    thao_duoc node {node} at ({nx},{ny})");
    t.check(a.walk_to(nx, ny + 35.0, 20.0, 40000).await, "walk to thảo dược node");
    let before = a.bag_count("thao_duoc");
    a.send(json!({"t": "gather", "node": node})).await;
    let started = a.wait_for(800, |x| !x.me["gathering"].is_null()).await;
    t.check(started, "gather started (me.gathering)");
    let mut ok = false;
    for attempt in 0..6 {
        if attempt > 0 {
            // something (e.g. a retaliating rabbit) interrupted us: fight back, then retry
            println!("    gather interrupted (hp {}), retry {attempt}", a.me["hp"]);
            a.send(json!({"t": "cast", "skill": "c_basic"})).await;
            a.pump(800).await;
            a.walk_to(nx, ny + 35.0, 20.0, 5000).await;
            a.send(json!({"t": "gather", "node": node})).await;
        }
        if a.wait_for(2600, |x| x.bag_count("thao_duoc") > before).await {
            ok = true;
            break;
        }
    }
    t.check(ok, "gather → +thảo dược");

    // ---------------------------------------------------------- portal: town → Rừng Đông → town
    let east = portal_of(&a, "rung_dong");
    let (ex, ey) = rect_centre(&east["rect"]);
    let to_pos = (east["to_pos"][0].as_f64().unwrap_or(0.0), east["to_pos"][1].as_f64().unwrap_or(0.0));
    a.msgs.clear();
    a.walk_to(ex, ey, 10.0, 40000).await;
    let ok = a.wait_for(3000, |x| x.map["id"] == "rung_dong").await;
    t.check(ok, "east portal → map_change rung_dong");
    let ok = a.wait_for(2000, |x| x.snaps > 0 && dist(x.pos, to_pos) < 60.0 && x.me["map"] == "rung_dong").await;
    t.check(ok, "arrived at the portal's to_pos on rung_dong (me.map updated)");
    let wolves = a.wait_for(3000, |x| x.ents.iter().any(|e| e["k"] == "m")).await;
    t.check(wolves || a.ents.iter().any(|e| e["id"].as_u64() == Some(a.id)), "entities of the new map arrive");
    let back = portal_of(&a, "trac_quan");
    let (bx, by) = rect_centre(&back["rect"]);
    let back_pos = (back["to_pos"][0].as_f64().unwrap_or(0.0), back["to_pos"][1].as_f64().unwrap_or(0.0));
    // portal cooldown after arriving: step away, wait, then walk in
    a.pump(1500).await;
    a.walk_to(bx, by, 10.0, 20000).await;
    let ok = a.wait_for(3000, |x| x.map["id"] == "trac_quan").await;
    t.check(ok, "west portal of rung_dong → back to trac_quan");
    let ok = a.wait_for(2000, |x| dist(x.pos, back_pos) < 60.0).await;
    t.check(ok, "arrived beside the town's east gate");

    // ---------------------------------------------------------- pathfinding / collision (hero-pathfinding)
    t.check(!a.obs.is_empty() && nav_grid(&a.map).is_some(), "map.obstacles + map.nav (decoded grid)");
    // 1) walk straight (no path-finding) head-on into a tree trunk: never inside, slides past it
    if let Some(Shape::Circle(cx, cy, cr)) = a.obstacle_near("tree", a.pos, 1500.0, 80.0) {
        println!("    tree at ({cx},{cy}) r={cr}");
        a.walk_to(cx - 80.0, cy, 12.0, 20000).await;
        let from = a.trail.len();
        a.walk_direct(cx + 80.0, cy, 14.0, 4000).await;
        let inside = a.trail[from..].iter().filter(|p| dist(**p, (cx, cy)) < cr + BODY_R - 1.5).count();
        t.check(inside == 0, "walk into a tree: never inside its footprint (server collision)");
        t.check(a.pos.0 > cx + 40.0, "head-on into a tree: slides around it instead of stopping dead");
    } else {
        t.check(false, "found a tree near the east gate");
    }
    // 2) path around a rock (poly footprint) from its west side to its east side
    if let Some(rock) = a.obstacle_near("rock", a.pos, 2500.0, 90.0) {
        let c = rock.centre();
        println!("    rock at ({:.0},{:.0})", c.0, c.1);
        a.walk_to(c.0 - 90.0, c.1, 15.0, 30000).await;
        let from = a.trail.len();
        let ok = a.walk_to(c.0 + 90.0, c.1, 15.0, 15000).await;
        t.check(ok && a.trail_hits(from, 10.0) == 0, "path around a rock → arrives, never inside an obstacle");
    } else {
        t.check(false, "found a rock on the town map");
    }
    // 3) into town (east gate): path around a house (house_1 @ 3100, bottom 1600) north → south
    t.check(a.walk_to(3100.0, 1470.0, 20.0, 40000).await, "walk into town north of a house (via the gate)");
    let from = a.trail.len();
    let ok = a.walk_to(3100.0, 1660.0, 20.0, 15000).await;
    t.check(ok && a.trail_hits(from, 10.0) == 0, "path around a house → south side, never through it");
    // 4) blocked target (house centre) → nearest walkable cell, stays outside the footprint
    let from = a.trail.len();
    a.walk_to(3100.0, 1555.0, 20.0, 8000).await;
    let near = dist(a.pos, (3100.0, 1555.0));
    t.check(a.trail_hits(from, 10.0) == 0 && near < 120.0, &format!("blocked target → nearest walkable ({near:.0} px from the house centre)"));
    // 5) town wall: push north into it from inside, never through
    a.walk_to(2700.0, 1100.0, 20.0, 20000).await;
    let from = a.trail.len();
    a.walk_direct(2700.0, 900.0, 5.0, 2000).await;
    let wall_bottom = 1000.0 + 40.0;
    t.check(a.trail[from..].iter().all(|p| p.1 >= wall_bottom + BODY_R - 1.0), "walk into the town wall: blocked (no tunnelling)");
    // 6) monsters seen during the whole run never stood inside an obstacle
    println!("    monster samples {} inside {}", a.mon_samples, a.mon_inside);
    t.check(a.mon_samples > 20 && a.mon_inside == 0, "monsters never inside obstacle footprints");

    // vũ khí không bao giờ trống: server từ chối tháo (kiểm thêm trong gear_tests)
    a.toasts.clear();
    a.send(json!({"t": "unequip", "slot": "weapon"})).await;
    let ok = a.wait_for(1000, |x| x.toasts.iter().any(|s| s.contains("Không thể tháo vũ khí"))).await;
    t.check(ok && a.me["equip"]["weapon"]["item"] == "kiem_go" && a.bag_count("kiem_go") == 0, "unequip weapon rejected");

    // ---------------------------------------------------------- skill bar / cast validation (bot C, chiến, in town)
    let cname = format!("botC{suffix}");
    let mut c = Bot::connect(&url).await;
    t.check(c.login(&cname, "chien", "nam").await, "bot C login");
    let order: Vec<String> = c.me["skill_bar"]["order"].as_array().map(|o| o.iter().filter_map(|x| x.as_str().map(String::from)).collect()).unwrap_or_default();
    t.check(order == ["c_1", "c_2", "c_3", "c_4"] && c.me["skill_bar"]["auto"]["c_3"] == true && c.me["cds"].is_object(), "join: me.skill_bar (4 slots, auto on) + me.cds");
    t.check(c.defs["skills"]["c_1"]["target_type"] == "self_area" && c.defs["skills"]["m_1"]["damage_type"] == "magic" && c.defs["skills"]["c_2"]["unlock_level"] == 3, "defs.skills derived fields");
    let mp0 = c.mp();
    let r = c.cast_req(json!({"skill": "c_2"})).await;
    t.check(r["ok"] == false && r["reason"] == "locked" && c.mp() == mp0, "cast below unlock level → locked, no MP loss");
    let r = c.cast_req(json!({"skill": "c_1"})).await;
    t.check(r["ok"] == false && r["reason"] == "locked", "cast unlearned skill → locked");
    let r = c.cast_req(json!({"skill": "c_basic"})).await;
    t.check(r["ok"] == false && r["reason"] == "no_target" && c.me["cds"].get("c_basic").is_none(), "melee without target → no_target, no cooldown");
    c.send(json!({"t": "skill_up", "skill": "c_1"})).await;
    c.wait_for(1000, |x| x.me["skills"]["c_1"] == 1).await;
    // skill bar config: reorder + per-slot auto, invalid order ignored
    c.send(json!({"t": "skill_bar_set", "order": ["c_4", "c_3", "c_2", "c_1"], "auto": {"c_3": false}, "mode": "lowest_hp"})).await;
    let ok = c.wait_for(1000, |x| x.me["skill_bar"]["order"][0] == "c_4" && x.me["skill_bar"]["auto"]["c_3"] == false && x.me["skill_bar"]["mode"] == "lowest_hp").await;
    t.check(ok, "skill_bar_set (order / auto / mode) → me.skill_bar");
    c.send(json!({"t": "skill_bar_set", "order": ["c_1", "m_1", "c_2", "c_3"]})).await;
    c.pump(400).await;
    t.check(c.me["skill_bar"]["order"][0] == "c_4", "skill_bar_set with foreign skill ignored");
    // valid cast → server cooldown + MP cost
    c.wait_for(1500, |x| x.me["mp"].as_i64().unwrap_or(0) >= 50).await;
    let mp1 = c.mp();
    let r = c.cast_req(json!({"skill": "c_1"})).await;
    let ok = c.wait_for(1000, |x| x.me["cds"]["c_1"].as_u64().unwrap_or(0) > 3000).await;
    t.check(r["ok"] == true && r["cd"].as_u64().unwrap_or(0) > 4500 && ok && c.mp() == mp1 - 15, "valid cast → cast_res ok + server cooldown + MP -15");
    let mp2 = c.mp();
    let r = c.cast_req(json!({"skill": "c_1"})).await;
    c.pump(300).await;
    t.check(r["ok"] == false && r["reason"] == "cooldown" && r["ms"].as_u64().unwrap_or(0) > 0 && c.mp() >= mp2, "cast during cooldown → cooldown, no MP loss");
    // spam: > 8 casts in one second → rate-limited
    let mp3 = c.mp();
    for i in 0..14 {
        c.send(json!({"t": "cast", "skill": "c_1", "req": 9000 + i})).await;
    }
    c.pump(600).await;
    let rated = c.msgs.iter().filter(|m| m["t"] == "cast_res" && m["reason"] == "rate").count();
    t.check(rated >= 5 && c.mp() >= mp3, "cast spam rate-limited (reason rate), no MP loss");
    // relog: cooldown + skill bar come back on join
    c.ws.close(None).await.ok();
    drop(c);
    tokio::time::sleep(Duration::from_millis(700)).await;
    let mut c = Bot::connect(&url).await;
    t.check(c.login(&cname, "chien", "nam").await, "bot C relog");
    t.check(c.me["cds"]["c_1"].as_u64().unwrap_or(0) > 1000, "cooldown state sent on (re)join");
    t.check(c.me["skill_bar"]["order"][0] == "c_4" && c.me["skill_bar"]["auto"]["c_3"] == false, "skill_bar persisted across relog");
    // drain MP with c_1 (15 MP, cd 5s) until the server refuses with `mp`
    let mut got_mp = false;
    let end = Instant::now() + Duration::from_secs(40);
    while Instant::now() < end && !got_mp {
        let left = c.me["cds"]["c_1"].as_u64().unwrap_or(0);
        c.pump(left + 150).await;
        let before = c.mp();
        let r = c.cast_req(json!({"skill": "c_1"})).await;
        if r["reason"] == "mp" {
            c.pump(300).await;
            got_mp = c.mp() >= before && c.me["cds"].get("c_1").is_none();
            println!("    mp reject at mp={before} → {}", c.mp());
        }
    }
    t.check(got_mp, "cast with insufficient MP → mp, no MP loss / no cooldown");

    // ---------------------------------------------------------- PK (needs a TEST_CHEATS=1 server for /lv /tp)
    pk_tests(&url, suffix, &mut t).await;
    gear_tests(&url, suffix, &mut t).await;

    println!("\n{} lỗi", t.fails);
    std::process::exit(if t.fails == 0 { 0 } else { 1 });
}

/// Equipment lv10–100 (gear.rs): 10 slots + mount in `me`, `/gear` cheat, visible `gear` in `ent` for others.
async fn gear_tests(url: &str, suffix: u128, t: &mut T) {
    let (gn, hn) = (format!("geG{suffix}"), format!("geH{suffix}"));
    let mut g = Bot::connect(url).await;
    let mut h = Bot::connect(url).await;
    t.check(g.login(&gn, "muu", "nam").await && h.login(&hn, "chien", "nam").await, "gear: bots login");
    let eq = g.me["equip"].as_object().map(|o| o.len()).unwrap_or(0);
    t.check(eq == 11 && g.defs["items"]["eq_truong_60"]["tier"] == 3, "gear: me.equip has 10 slots + mount, defs carry phẩm");
    // vũ khí không tháo được (chỉ đổi bằng vũ khí khác)
    g.toasts.clear();
    g.send(json!({"t": "unequip", "slot": "weapon"})).await;
    let ok = g.wait_for(1500, |b| b.toasts.iter().any(|s| s.contains("Không thể tháo vũ khí"))).await;
    t.check(ok && g.me["equip"]["weapon"]["item"] == "kiem_go", "gear: unequip weapon rejected (weapon stays)");
    g.cheat("/gear 60 b").await;
    if g.me["equip"]["armor"]["item"] != "eq_armor_muu_60" {
        println!("SKIP  gear scenarios (server without TEST_CHEATS=1)");
        return;
    }
    t.check(g.me["equip"]["weapon"]["item"] == "eq_truong_60" && g.me["equip"]["jade"]["item"] == "eq_jade_60", "gear: /gear equips a full set");
    let gid = g.id;
    let want = json!({"w": "truong_p3", "a": 3, "h": 3, "c": 3});
    let w2 = want.clone();
    let ok = h.wait_for(3000, move |b| b.statics.get(&gid).map(|e| e["gear"] == w2).unwrap_or(false)).await;
    t.check(ok, "gear: other player sees compact gear in `ent`");
    g.cheat("/gear 20").await;
    let ok = h
        .wait_for(3000, move |b| b.statics.get(&gid).map(|e| e["gear"]["w"] == "quat_p1" && e["gear"].get("r").is_none()).unwrap_or(false))
        .await;
    t.check(ok, "gear: change re-sends `ent` (P1 quạt, đồ Trắng không có vòng sáng)");
}

async fn pk_tests(url: &str, suffix: u128, t: &mut T) {
    let (pn, qn, rn) = (format!("pkP{suffix}"), format!("pkQ{suffix}"), format!("pkR{suffix}"));
    let mut p = Bot::connect(url).await;
    let mut q = Bot::connect(url).await;
    t.check(p.login(&pn, "chien", "nam").await && q.login(&qn, "cung", "nu").await, "PK: bots P/Q login");
    let r = p.pk_toggle(true).await;
    t.check(r["ok"] == false && r["reason"] == "level" && p.me["pk"]["on"] == false, "PK: level < 10 cannot enable PK");
    p.cheat("/lv 29").await;
    if p.me["lv"].as_u64().unwrap_or(0) < 29 {
        println!("SKIP  PK scenarios (server without TEST_CHEATS=1)");
        return;
    }
    q.cheat("/lv 12").await;
    q.cheat("/exp 3000").await;
    p.cheat("/exp 10000").await;
    p.cheat("/tp rung_dong 425 1800").await;
    q.cheat("/tp rung_dong 470 1800").await;
    p.wait_for(2000, |b| b.map["id"] == "rung_dong" && b.dynamic.contains_key(&(q.id))).await;
    let qid = q.id;
    let pid = p.id;
    p.wait_for(2000, move |b| b.dynamic.contains_key(&qid)).await;
    let r = p.cast_req(json!({"skill": "c_basic", "target": qid})).await;
    t.check(r["ok"] == false && r["reason"] == "pvp_off", "PK: attack unflagged player → pvp_off");
    let r1 = p.pk_toggle(true).await;
    let r2 = q.pk_toggle(true).await;
    t.check(r1["ok"] == true && r2["ok"] == true && r1["ms"].as_u64().unwrap_or(0) > 4000, "PK: enable at lv ≥ 10 (5 s delay)");
    let hp0 = q.me["hp"].as_i64().unwrap_or(0);
    let r = p.cast_req(json!({"skill": "c_basic", "target": qid})).await;
    q.pump(300).await;
    t.check(r["ok"] == false && r["reason"] == "pvp_off" && q.me["hp"].as_i64() == Some(hp0), "PK: no damage during the on-delay");
    p.pump(5200).await;
    q.pump(100).await;
    // chờ cả 2 điều kiện (me.pk.active có thể tới sau ent một nhịp)
    let ok = p.wait_for(3500, move |b| b.statics.get(&qid).map(|e| e["pk"] == true).unwrap_or(false) && b.me["pk"]["active"] == true).await;
    t.check(ok, "PK: flag active after delay (me.pk + entity pk)");
    // AUTO / no target never picks a player: Q (flagged, in reach) is the only thing around
    let r = p.cast_req(json!({"skill": "c_basic"})).await;
    t.check(r["ok"] == false && r["reason"] == "no_target", "PK: cast without target never picks a player");
    let hp0 = q.me["hp"].as_i64().unwrap_or(0);
    let r = p.cast_req(json!({"skill": "c_basic", "target": qid})).await;
    let ok = q.wait_for(1500, move |b| b.me["hp"].as_i64().unwrap_or(0) < hp0).await;
    t.check(r["ok"] == true && ok, "PK: both flagged → damage");
    let r = q.pk_toggle(false).await;
    t.check(r["ok"] == false && r["reason"] == "combat" && r["msg"] == "Đang giao tranh, chưa thể tắt PK", "PK: cannot turn off during the 30 s combat window");
    // kill 1: EXP loss 2% of exp_next, killer +1 point, kill feed, killed_by
    let (exp0, need) = (q.me["exp"].as_u64().unwrap_or(0), q.me["exp_next"].as_u64().unwrap_or(0));
    let died = p.kill_player("c_basic", qid, 30000).await;
    q.wait_for(2000, |b| b.me["dead"] == true).await;
    p.pump(600).await;
    let want = (need * 2 / 100).min(exp0);
    println!("    Q exp {exp0} → {} (need {need}, want -{want})", q.me["exp"]);
    t.check(died && want > 0 && q.me["dead"] == true && q.me["exp"].as_u64() == Some(exp0 - want), "PK: PvP death → -2% level EXP, no delevel");
    t.check(q.me["pk"]["killed_by"] == pn.as_str() && p.me["pk"]["pts"] == 1, "PK: killed_by on victim, killer +1 PK point");
    let feed = p.msgs.iter().any(|m| m["t"] == "chat" && m["text"].as_str().map(|x| x.contains("đã hạ gục")).unwrap_or(false));
    t.check(feed, "PK: kill feed in near chat");
    // kills 2 and 3 → red name
    for _ in 0..2 {
        q.send(json!({"t": "respawn"})).await;
        q.wait_for(2000, |b| b.me["dead"] == false).await;
        q.pump(300).await;
        q.cheat("/tp rung_dong 470 1800").await;
        p.wait_for(3000, move |b| b.ent(qid)["a"] != "dead" && b.dynamic.contains_key(&qid)).await;
        p.kill_player("c_basic", qid, 30000).await;
        q.wait_for(2000, |b| b.me["dead"] == true).await;
        p.pump(400).await;
    }
    let ok = q.wait_for(1500, move |b| b.statics.get(&pid).map(|e| e["red"] == true).unwrap_or(false)).await;
    t.check(p.me["pk"]["pts"] == 3 && p.me["pk"]["red"] == true && ok, "PK: 3 kills → red name (me + entity)");
    // R kills red P: no point for R, P loses 5%
    let mut r = Bot::connect(url).await;
    t.check(r.login(&rn, "chien", "nam").await, "PK: bot R login");
    r.cheat("/lv 30").await;
    r.cheat("/tp rung_dong 425 1840").await;
    r.pk_toggle(true).await;
    r.pump(5300).await;
    let (pexp0, pneed) = (p.me["exp"].as_u64().unwrap_or(0), p.me["exp_next"].as_u64().unwrap_or(0));
    let died = r.kill_player("c_basic", pid, 40000).await;
    p.wait_for(2000, |b| b.me["dead"] == true).await;
    r.pump(500).await;
    let want = (pneed * 5 / 100).min(pexp0);
    println!("    P exp {pexp0} → {} (need {pneed}, want -{want})", p.me["exp"]);
    t.check(died && want > 0 && p.me["exp"].as_u64() == Some(pexp0 - want), "PK: red-name death → -5% level EXP");
    t.check(r.me["pk"]["pts"] == 0, "PK: killing a red-name player gives no PK point");
    // safe zone: town map, both flagged
    q.send(json!({"t": "respawn"})).await;
    q.wait_for(2000, |b| b.me["dead"] == false && b.map["id"] == "trac_quan").await;
    let (sx, sy) = (q.pos.0 + 30.0, q.pos.1);
    r.cheat(&format!("/tp trac_quan {sx} {sy}")).await;
    r.wait_for(2000, move |b| b.dynamic.contains_key(&qid)).await;
    q.pump(200).await;
    let hp0 = q.me["hp"].as_i64().unwrap_or(0);
    let res = r.cast_req(json!({"skill": "c_basic", "target": qid})).await;
    q.pump(400).await;
    t.check(res["ok"] == false && res["reason"] == "safe_zone" && q.me["hp"].as_i64() == Some(hp0), "PK: no PvP damage in Trác Quận (safe_zone)");
    // persistence: P relogs → points + flag kept, flag re-arms with the delay
    p.ws.close(None).await.ok();
    drop(p);
    tokio::time::sleep(Duration::from_millis(700)).await;
    let mut p = Bot::connect(url).await;
    p.login(&pn, "chien", "nam").await;
    t.check(p.me["pk"]["pts"] == 3 && p.me["pk"]["on"] == true && p.me["pk"]["active"] == false, "PK: points + flag persisted across relog");
}
