//! Anh Hùng Tam Quốc — realtime game server (server-authoritative, 20Hz).

mod combat;
mod data;
mod items;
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
                while let Ok(ev) = ev_rx.try_recv() {
                    world.handle_event(ev);
                }
                world.tick();
            }
            _ = tokio::signal::ctrl_c() => {
                world.save_all();
                println!("[server] đã lưu dữ liệu, thoát.");
                break;
            }
        }
    }
}
