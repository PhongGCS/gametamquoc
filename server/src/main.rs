//! Anh Hùng Tam Quốc — realtime game server (server-authoritative, 20Hz).

mod combat;
mod data;
mod grid;
mod items;
mod layout;
mod mapgen;
mod net;
mod player;
mod save;
mod social;
mod systems;
mod world;

use std::time::Duration;
use tokio::net::TcpListener;
use tokio::sync::mpsc;

pub type Tx = mpsc::UnboundedSender<String>;

pub enum Ev {
    Connect(u64, Tx),
    Msg(u64, String),
    Disconnect(u64),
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
    let port: u16 = std::env::var("PORT").ok().and_then(|p| p.parse().ok()).unwrap_or(7777);
    let data_dir = std::env::var("DATA_DIR").unwrap_or_else(|_| "data".into());

    let listener = TcpListener::bind(("0.0.0.0", port)).await.expect("không bind được cổng");
    println!("[server] Anh Hùng Tam Quốc lắng nghe ws://0.0.0.0:{port}  (data: {data_dir})");

    let (ev_tx, mut ev_rx) = mpsc::unbounded_channel::<Ev>();
    tokio::spawn(net::accept_loop(listener, ev_tx));

    let data: &'static data::Data = Box::leak(Box::new(data::Data::new()));
    let mut world = world::World::new(data, data_dir);

    let mut iv = tokio::time::interval(Duration::from_millis(world::TICK_MS));
    iv.set_missed_tick_behavior(tokio::time::MissedTickBehavior::Skip);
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
            _ = tokio::signal::ctrl_c() => {
                world.save_all();
                println!("[server] đã lưu dữ liệu, thoát.");
                break;
            }
        }
    }
}
