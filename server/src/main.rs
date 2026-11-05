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
        let out = args.get(i + 1).cloned().unwrap_or_else(|| "map_layout.svg".into());
        let d = data::Data::new();
        std::fs::write(&out, layout::svg(&d)).expect("ghi file");
        println!("đã ghi {out} ({} đường, {} node, {} trại quái)", d.map.roads.len(), d.map.nodes.len(), d.spawns.len());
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
