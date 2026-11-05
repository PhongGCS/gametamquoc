//! Integration test bot: `cargo run --bin bot -- ws://127.0.0.1:7777`
//! Creates characters, walks, casts, does quest q1, shop, gather, market, chat. Exit code 1 on failure.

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
}

impl Bot {
    async fn connect(url: &str) -> Bot {
        let (ws, _) = connect_async(url).await.expect("connect");
        Bot { ws, id: 0, me: Value::Null, defs: Value::Null, map: Value::Null, statics: Default::default(), dynamic: Default::default(), pos: (0.0, 0.0), ents: vec![], toasts: vec![], msgs: vec![], snaps: 0 }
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

    async fn walk_to(&mut self, x: f64, y: f64, tol: f64, ms: u64) -> bool {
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

    async fn login(&mut self, name: &str, cls: &str, gender: &str) -> bool {
        self.send(json!({"t": "login", "name": name, "pass": "123456", "cls": cls, "gender": gender})).await;
        self.wait_for(3000, |b| b.id > 0 && !b.me.is_null() && b.snaps > 0).await
    }
}

fn npc_pos(b: &Bot, id: &str) -> (f64, f64) {
    let n = b.defs["npcs"].as_array().unwrap().iter().find(|n| n["id"] == id).unwrap().clone();
    (n["x"].as_f64().unwrap(), n["y"].as_f64().unwrap())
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
    drop(b);

    t.check(a.statics.get(&a.id).map(|e| e["k"] == "p").unwrap_or(false), "ent message for self");
    t.check(a.map["w"] == 9600.0 && a.map["roads"].as_array().map(|r| r.len() > 10).unwrap_or(false), "map 9600 + roads");
    a.send(json!({"t": "channel_list"})).await;
    let ok = a.wait_for(1000, |b| b.msgs.iter().any(|m| m["t"] == "channels" && m["list"].is_array())).await;
    t.check(ok, "channels list");

    // ---------------------------------------------------------- shop
    let (sx, sy) = npc_pos(&a, "tap_hoa");
    a.walk_to(sx, 3600.0, 20.0, 8000).await;
    t.check(a.walk_to(sx, sy + 60.0, 20.0, 6000).await, "walk to tạp hóa");
    a.send(json!({"t": "shop_buy", "shop": "tap_hoa", "item": "binh_mp", "qty": 2})).await;
    let ok = a.wait_for(1000, |x| x.bag_count("binh_mp") == 2 && x.me["gold"] == 208).await;
    t.check(ok, "shop_buy 2 binh_mp (-40 gold)");

    // ---------------------------------------------------------- combat
    a.walk_to(sx, 3600.0, 20.0, 6000).await;
    t.check(a.walk_to(6120.0, 3600.0, 20.0, 8000).await, "walk out of east gate");
    let start_exp = a.me["exp"].as_u64().unwrap_or(0);
    let start_lv = a.me["lv"].as_u64().unwrap_or(1);
    let mut cast_c1 = false;
    let end = Instant::now() + Duration::from_secs(40);
    let mut killed = false;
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
            a.walk_to(6150.0, 3250.0, 30.0, 3000).await;
            continue;
        };
        let (mx, my) = (m["x"].as_f64().unwrap(), m["y"].as_f64().unwrap());
        a.walk_to(mx, my, 45.0, 1500).await;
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
    t.check(a.got("loot"), "loot message");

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
    a.walk_to(nx, ny + 35.0, 15.0, 15000).await;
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
            a.walk_to(nx, ny + 35.0, 15.0, 3000).await;
            a.send(json!({"t": "gather", "node": node})).await;
        }
        if a.wait_for(2600, |x| x.bag_count("thao_duoc") > before).await {
            ok = true;
            break;
        }
    }
    t.check(ok, "gather → +thảo dược");

    a.send(json!({"t": "unequip", "slot": "weapon"})).await;
    let ok = a.wait_for(1000, |x| x.me["equip"]["weapon"].is_null() && x.bag_count("kiem_go") == 1).await;
    t.check(ok, "unequip weapon");
    let slot = a.bag_slot("kiem_go").unwrap();
    a.send(json!({"t": "use", "slot": slot})).await;
    let ok = a.wait_for(1000, |x| x.me["equip"]["weapon"]["item"] == "kiem_go").await;
    t.check(ok, "re-equip via use");

    println!("\n{} lỗi", t.fails);
    std::process::exit(if t.fails == 0 { 0 } else { 1 });
}
