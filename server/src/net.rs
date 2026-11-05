//! WebSocket accept + per-connection reader/writer tasks.

use crate::Ev;
use futures_util::{SinkExt, StreamExt};
use tokio::net::{TcpListener, TcpStream};
use tokio::sync::mpsc;
use tokio_tungstenite::tungstenite::Message;

pub async fn accept_loop(listener: TcpListener, ev: mpsc::UnboundedSender<Ev>) {
    let mut next_id: u64 = 1;
    loop {
        let (stream, _addr) = match listener.accept().await {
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
            handle(stream, id, ev).await;
        });
    }
}

async fn handle(stream: TcpStream, id: u64, ev: mpsc::UnboundedSender<Ev>) {
    let _ = stream.set_nodelay(true);
    let ws = match tokio_tungstenite::accept_async(stream).await {
        Ok(ws) => ws,
        Err(_) => return,
    };
    let (mut write, mut read) = ws.split();
    let (tx, mut rx) = mpsc::unbounded_channel::<String>();
    if ev.send(Ev::Connect(id, tx)).is_err() {
        return;
    }
    let writer = tokio::spawn(async move {
        while let Some(s) = rx.recv().await {
            if write.send(Message::Text(s)).await.is_err() {
                break;
            }
        }
        let _ = write.close().await;
    });
    while let Some(msg) = read.next().await {
        match msg {
            Ok(Message::Text(t)) => {
                if t.len() > 8192 {
                    continue;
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
