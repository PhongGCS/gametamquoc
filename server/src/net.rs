//! WebSocket accept + per-connection reader/writer tasks.

use crate::Ev;
use futures_util::{SinkExt, StreamExt};
use tokio::net::{TcpListener, TcpStream};
use tokio::sync::mpsc;
use std::net::{IpAddr, SocketAddr};
use tokio_tungstenite::tungstenite::handshake::server::{Request, Response};
use tokio_tungstenite::tungstenite::Message;

/// Only a proxy on this host / private network (nginx, docker) may tell us the client IP.
fn trusted_proxy(ip: IpAddr) -> bool {
    match ip {
        IpAddr::V4(v) => v.is_loopback() || v.is_private(),
        IpAddr::V6(v) => v.is_loopback() || (v.segments()[0] & 0xfe00) == 0xfc00 || v.to_ipv4_mapped().is_some_and(|m| m.is_loopback() || m.is_private()),
    }
}

pub async fn accept_loop(listener: TcpListener, ev: mpsc::UnboundedSender<Ev>) {
    let mut next_id: u64 = 1;
    loop {
        let (stream, addr) = match listener.accept().await {
            Ok(x) => x,
            Err(e) => {
                eprintln!("[net] accept lỗi: {e}");
                continue;
            }
        };
        let id = next_id;
        next_id += 1;
        let ev = ev.clone();
        tokio::spawn(async move {
            handle(stream, addr, id, ev).await;
        });
    }
}

/// Seconds without any message from the client before the connection is closed.
const IDLE_SECS: u64 = 90;

/// World gửi chuỗi này vào Tx của một kết nối → đóng socket đó (World::kick_player: nhân vật vào lại từ kết nối mới).
pub const CLOSE: &str = "\u{0}close";

async fn handle(stream: TcpStream, addr: SocketAddr, id: u64, ev: mpsc::UnboundedSender<Ev>) {
    let _ = stream.set_nodelay(true);
    // client IP (for login rate limiting): CF-Connecting-IP / X-Real-IP from nginx, else the peer address
    let mut ip = addr.ip().to_string();
    let trusted = trusted_proxy(addr.ip());
    let cb = |req: &Request, resp: Response| {
        if trusted {
            let h = req.headers();
            if let Some(v) = ["cf-connecting-ip", "x-real-ip"]
                .iter()
                .filter_map(|k| h.get(*k).and_then(|v| v.to_str().ok()))
                .map(|v| v.trim())
                .find(|v| v.parse::<IpAddr>().is_ok())
            {
                ip = v.to_string();
            }
        }
        Ok(resp)
    };
    let ws = match tokio_tungstenite::accept_hdr_async(stream, cb).await {
        Ok(ws) => ws,
        Err(_) => return,
    };
    let (mut write, mut read) = ws.split();
    let (tx, mut rx) = mpsc::unbounded_channel::<String>();
    let admin_tx = tx.clone();
    let admin_ip = ip.clone();
    if ev.send(Ev::Connect(id, tx, ip)).is_err() {
        return;
    }
    let writer = tokio::spawn(async move {
        while let Some(s) = rx.recv().await {
            if s == CLOSE {
                break;
            }
            if write.send(Message::Text(s)).await.is_err() {
                break;
            }
        }
        let _ = write.close().await;
    });
    // the client pings every 5 s: a connection silent for IDLE_SECS (90 s) is dead (phone lost network, frozen tab) —
    // drop it so the character does not stay "online" and lock its owner out
    loop {
        let msg = match tokio::time::timeout(std::time::Duration::from_secs(IDLE_SECS), read.next()).await {
            Ok(Some(m)) => m,
            Ok(None) | Err(_) => break,
        };
        match msg {
            Ok(Message::Text(t)) => {
                if t.len() > 8192 {
                    continue;
                }
                // lệnh admin (admin.html) không vào world như tin game: kiểm key + chạy riêng
                if t.contains("\"admin\"") {
                    if let Ok(v) = serde_json::from_str::<serde_json::Value>(&t) {
                        if v.get("t").and_then(|x| x.as_str()) == Some("admin") {
                            let (atx, aip) = (admin_tx.clone(), admin_ip.clone());
                            tokio::spawn(async move {
                                let _ = atx.send(crate::admin::ws_request(v, aip).await.to_string());
                            });
                            continue;
                        }
                    }
                }
                if ev.send(Ev::Msg(id, t)).is_err() {
                    break;
                }
            }
            Ok(Message::Close(_)) | Err(_) => break,
            _ => {}
        }
    }
    let _ = ev.send(Ev::Disconnect(id));
    writer.abort();
}
