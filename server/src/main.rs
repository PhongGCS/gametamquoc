//! Anh Hùng Tam Quốc — realtime game server (server-authoritative, 20Hz).

/// Phiên bản server: commit git + giờ build (build.rs), "dev" nếu build ngoài git.
pub const VERSION: &str = env!("TAMQUOC_VERSION");
mod account;
mod admin;
mod auth;
mod combat;
mod craft;
mod data;
mod db;
mod district;
mod gear;
#[cfg(test)]
mod gear_e2e;
mod grid;
mod ground;
mod items;
mod layout;
mod mapgen;
mod nav;
mod net;
mod pk;
mod player;
mod save;
mod skillbar;
mod social;
mod su_ky;
mod systems;
mod world;

use std::time::Duration;
use tokio::net::TcpListener;
use tokio::sync::mpsc;

pub type Tx = mpsc::UnboundedSender<String>;

pub enum Ev {
    /// New connection: id, outgoing channel, client IP.
    Connect(u64, Tx, String),
    Msg(u64, String),
    Disconnect(u64),
    /// Off-thread login step finished (DB load + argon2).
    Login(Box<auth::LoginDone>),
    /// Tài khoản nhiều nhân vật (account.rs): bước ngoài luồng xong.
    Acc(Box<account::AccEv>),
    /// Admin web request (only when ADMIN_TOKEN is set) — applied inside the world tick.
    Admin(Box<admin::Req>),
    /// Offline player loaded from the DB for an admin edit.
    AdminOffline(Box<admin::Req>, Result<Option<player::PlayerSave>, String>),
}

/// Resolves on Ctrl-C (SIGINT) or SIGTERM.
async fn shutdown_signal() {
    #[cfg(unix)]
    {
        use tokio::signal::unix::{signal, SignalKind};
        match signal(SignalKind::terminate()) {
            Ok(mut term) => {
                tokio::select! {
                    _ = tokio::signal::ctrl_c() => {}
                    _ = term.recv() => {}
                }
            }
            Err(_) => {
                let _ = tokio::signal::ctrl_c().await;
            }
        }
    }
    #[cfg(not(unix))]
    {
        let _ = tokio::signal::ctrl_c().await;
    }
}

#[tokio::main]
async fn main() {
    let args: Vec<String> = std::env::args().collect();
    if let Some(i) = args.iter().position(|a| a == "--dump-layout") {
        let dir = args.get(i + 1).cloned().unwrap_or_else(|| "docs".into());
        let d = data::Data::new();
        let _ = std::fs::create_dir_all(&dir);
        for (mi, m) in d.maps.iter().enumerate() {
            let out = std::path::Path::new(&dir).join(format!("map_layout_{}.svg", m.id));
            std::fs::write(&out, layout::svg(&d, mi)).expect("ghi file");
            println!("đã ghi {} ({} đường, {} node, {} trại quái, {} cổng)", out.display(), m.roads.len(), m.nodes.len(), m.spawns.len(), m.portals.len());
        }
        let out = std::path::Path::new(&dir).join("map_layout_world.svg");
        std::fs::write(&out, layout::world_svg(&d)).expect("ghi file");
        println!("đã ghi {}", out.display());
        return;
    }
    // `--dump-maps <dir> [map…]`: dữ liệu map client nhận (+ NPC, điểm / hộ tống Sử Ký trên map) — art/tools/render_map.py vẽ ra PNG
    if let Some(i) = args.iter().position(|a| a == "--dump-maps") {
        let dir = args.get(i + 1).cloned().unwrap_or_else(|| "maps".into());
        let only: Vec<&String> = args.iter().skip(i + 2).collect();
        let d = data::Data::new();
        let _ = std::fs::create_dir_all(&dir);
        for (mi, m) in d.maps.iter().enumerate() {
            if !only.is_empty() && !only.iter().any(|o| **o == m.id) {
                continue;
            }
            let mut v = d.map_json[mi].clone();
            v["npcs"] = serde_json::json!(d
                .npcs
                .iter()
                .filter(|n| n.map == m.id)
                .map(|n| serde_json::json!({"id": n.id, "name": n.name, "x": n.x, "y": n.y, "sprite": if n.sprite.is_empty() { &n.id } else { &n.sprite }}))
                .collect::<Vec<_>>());
            v["sk_points"] = serde_json::json!(d
                .sk
                .points
                .values()
                .filter(|p| p.map == m.id)
                .map(|p| serde_json::json!({"id": p.id, "x": p.x, "y": p.y, "r": p.r}))
                .collect::<Vec<_>>());
            v["sk_escorts"] = serde_json::json!(d
                .sk
                .escorts
                .values()
                .filter(|e| e.map == m.id)
                .map(|e| serde_json::json!({"id": e.id, "from": [e.from.0, e.from.1], "path": e.path.iter().map(|p| [p.0, p.1]).collect::<Vec<_>>()}))
                .collect::<Vec<_>>());
            let out = std::path::Path::new(&dir).join(format!("{}.json", m.id));
            std::fs::write(&out, serde_json::to_string(&v).unwrap()).expect("ghi file");
        }
        return;
    }
    let port: u16 = std::env::var("PORT").ok().and_then(|p| p.parse().ok()).unwrap_or(7777);
    let data_dir = std::env::var("DATA_DIR").unwrap_or_else(|_| "data".into());

    let (db, guilds, market) = match db::open(&data_dir) {
        Ok(x) => x,
        Err(e) => {
            eprintln!("[server] lỗi cơ sở dữ liệu: {e}");
            std::process::exit(1);
        }
    };

    // BIND=127.0.0.1 trên VPS (chỉ nginx gọi vào); Docker/local giữ 0.0.0.0
    let bind = std::env::var("BIND").unwrap_or_else(|_| "0.0.0.0".into());
    let listener = TcpListener::bind((bind.as_str(), port)).await.expect("không bind được cổng");
    println!("[server] Anh Hùng Tam Quốc {VERSION} lắng nghe ws://{bind}:{port}  (data: {data_dir})");

    let (ev_tx, mut ev_rx) = mpsc::unbounded_channel::<Ev>();
    tokio::spawn(net::accept_loop(listener, ev_tx.clone()));

    let data: &'static data::Data = Box::leak(Box::new(data::Data::new()));
    let admin_db = db.clone();
    let mut world = world::World::new(data, db, guilds, market, ev_tx.clone());
    world.token_secret = auth::load_secret(&data_dir);  // ghi nhớ đăng nhập (acc_token)
    // Admin web (LOCAL ONLY): off unless ADMIN_TOKEN (>= 12 chars) is set — never set it in production.
    if let Some(a) = admin::Settings::from_env(&data_dir) {
        world.cfg = admin::load_cfg(&a.cfg_path);
        world.admin_cfg_path = Some(a.cfg_path.clone());
        if admin::enable_ws(&a.token, ev_tx.clone(), data, admin_db.clone()) {
            eprintln!("[admin] admin.html qua WebSocket game ĐANG BẬT (key ≥ {} ký tự) — sai key 5 lần → khoá IP 15 phút", admin::TOKEN_MIN_PUBLIC);
        }
        match TcpListener::bind((a.bind.as_str(), a.port)).await {
            Ok(l) => {
                eprintln!("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!");
                eprintln!("[admin] CẢNH BÁO: TRANG ADMIN ĐANG BẬT (ADMIN_TOKEN) — http://127.0.0.1:{} (nghe {}:{})", a.port, a.bind, a.port);
                eprintln!("[admin] Production: chỉ dùng key riêng ≥ 32 ký tự (deploy/tamquoc.env), không dùng key dev trong docker-compose.yml.");
                eprintln!("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!");
                tokio::spawn(admin::serve(l, a, ev_tx.clone(), data, admin_db));
            }
            Err(e) => eprintln!("[admin] không bind được {}:{} — {e}", a.bind, a.port),
        }
    }

    let mut iv = tokio::time::interval(Duration::from_millis(world::TICK_MS));
    iv.set_missed_tick_behavior(tokio::time::MissedTickBehavior::Skip);
    let shutdown = shutdown_signal();
    tokio::pin!(shutdown);
    loop {
        tokio::select! {
            _ = iv.tick() => {
                let t0 = std::time::Instant::now();
                while let Ok(ev) = ev_rx.try_recv() {
                    world.handle_event(ev);
                }
                world.tick();
                world.perf_record(t0.elapsed().as_micros() as u64);
            }
            _ = &mut shutdown => {
                world.save_all();
                world.db.flush();
                println!("[server] đã lưu dữ liệu, thoát.");
                break;
            }
        }
    }
}
