//! Tài khoản nhiều nhân vật (docs/PROTOCOL.md §tài khoản):
//!   acc_login {user, pass, enter?}  → chars {acc, max, chars:[{name, cls, gender, lv, map, gear}]}  (enter = vào thẳng nhân vật, dùng khi kết nối lại)
//!   char_create {name, cls, gender, hs, hc} → chars (danh sách mới)
//!   char_enter {name} → welcome (như login cũ)
//!   acc_token {token, enter?} → như acc_login nhưng bằng mã phiên (ghi nhớ đăng nhập, auth::token_*); sai / hết hạn →
//!   err {code:"token"}. Đăng nhập thành công (cả hai cách) → session {token} (mã mới hạn auth::TOKEN_DAYS ngày).
//! Tài khoản chưa có → tạo mới (mật khẩu ≥ 6). Nhân vật cũ (tạo bằng `login` theo tên) chưa thuộc tài khoản nào được
//! tài khoản trùng tên nhận về khi đăng nhập đúng mật khẩu của nhân vật đó.

use crate::auth::{self, Verify};
use crate::db::AccountLoad;
use crate::player::{PlayerSave, Stack};
use crate::world::{send_tx, vs, World};
use crate::{items, Ev};
use serde_json::{json, Value};

pub const MAX_CHARS: usize = 4;

/// Phiên tài khoản đã xác thực trên một kết nối (chưa vào game).
pub struct AccSess {
    pub key: String,
    pub name: String,
    pub hash: String,
    /// tên thường của các nhân vật thuộc tài khoản
    pub chars: Vec<String>,
}

pub struct AccOk {
    hash: String,
    save_acc: bool,
    chars: Vec<PlayerSave>,
    claim: Option<PlayerSave>,
}

pub enum AccFail {
    Wrong,
    /// mã phiên sai / hết hạn / tài khoản đã đổi mật khẩu
    Token,
    Short,
    Err(String),
}

pub struct NewChar {
    name: String,
    cls: String,
    gender: &'static str,
    hs: String,
    hc: u8,
}

pub enum AccEv {
    Login { conn: u64, key: String, name: String, enter: String, res: Result<AccOk, AccFail> },
    NameChecked { conn: u64, nc: NewChar, res: Result<bool, String> },
    Loaded { conn: u64, key: String, res: Result<Option<PlayerSave>, String> },
    Refreshed { conn: u64, res: Result<Vec<PlayerSave>, String> },
}

/// Phần chạy trên luồng blocking: xác thực argon2 theo tài khoản / nhân vật cũ / tạo mới.
fn process(key: &str, pass: &str, loaded: Result<AccountLoad, String>) -> Result<AccOk, AccFail> {
    let l = loaded.map_err(AccFail::Err)?;
    if let Some((_, h)) = l.acc {
        return match auth::verify(key, pass, &h) {
            Verify::Ok => Ok(AccOk { hash: h, save_acc: false, chars: l.chars, claim: None }),
            Verify::OkRehash(n) => Ok(AccOk { hash: n, save_acc: true, chars: l.chars, claim: None }),
            Verify::Bad => Err(AccFail::Wrong),
        };
    }
    if let Some(lg) = l.legacy {
        let hash = match auth::verify(key, pass, &lg.pass) {
            Verify::Ok => lg.pass.clone(),
            Verify::OkRehash(n) => n,
            Verify::Bad => return Err(AccFail::Wrong),
        };
        return Ok(AccOk { hash, save_acc: true, chars: l.chars, claim: Some(lg) });
    }
    if pass.chars().count() < auth::PASS_MIN {
        return Err(AccFail::Short);
    }
    let hash = auth::hash(pass).map_err(AccFail::Err)?;
    Ok(AccOk { hash, save_acc: true, chars: l.chars, claim: None })
}

fn valid_name(name: &str) -> bool {
    let n = name.chars().count();
    (2..=16).contains(&n) && name.chars().all(|c| c.is_alphanumeric() || c == '_')
}

impl World {
    pub(crate) fn acc_send(&self, conn: u64, v: &Value) {
        if let Some(tx) = self.conns.get(&conn) {
            send_tx(tx, v);
        }
    }

    /// Tóm tắt nhân vật cho màn chọn (gear = cùng định dạng `ent.gear` để client vẽ đồ đang mặc).
    pub(crate) fn char_summary(&self, s: &PlayerSave) -> Value {
        let map = self.data.map_idx(&s.map).map(|i| self.data.maps[i].name.clone()).unwrap_or_default();
        json!({"name": s.name, "cls": s.cls, "gender": if s.gender == "nu" { "nu" } else { "nam" }, "lv": s.lv.max(1),
               "map": map, "gear": crate::gear::look(self.data, s)})
    }

    pub(crate) fn acc_login(&mut self, conn: u64, v: &Value) {
        if self.login_conns.contains(&conn) {
            return;
        }
        let user = vs(v, "user").trim().to_string();
        let pass = vs(v, "pass").to_string();
        let enter = vs(v, "enter").trim().to_lowercase();
        if !valid_name(&user) {
            return self.login_err(conn, "Tài khoản phải dài 2–16 ký tự, chỉ gồm chữ, số và dấu _");
        }
        let pl = pass.chars().count();
        if pl == 0 || pl > auth::PASS_MAX {
            return self.login_err(conn, "Mật khẩu phải dài 6–64 ký tự");
        }
        let key = user.to_lowercase();
        let akey = format!("acc:{key}");
        if self.login_keys.contains(&akey) {
            return self.login_err(conn, "Tài khoản đang đăng nhập, thử lại sau");
        }
        let ip = format!("ip:{}", self.conn_ip.get(&conn).map(|s| s.as_str()).unwrap_or("?"));
        let now = self.now;
        if let Some(ms) = self.fail_ip.blocked(&ip, now).or_else(|| self.fail_acc.blocked(&akey, now)) {
            return self.login_err(conn, &auth::blocked_msg(ms));
        }
        self.login_conns.insert(conn);
        self.login_keys.insert(akey);
        let (ev_tx, sem, rt) = (self.ev_tx.clone(), self.auth_sem.clone(), self.rt.clone());
        let k2 = key.clone();
        self.db.load_account(
            key.clone(),
            Box::new(move |loaded| {
                rt.spawn(async move {
                    let _permit = sem.acquire_owned().await;
                    let res = tokio::task::spawn_blocking(move || process(&k2, &pass, loaded))
                        .await
                        .unwrap_or_else(|e| Err(AccFail::Err(e.to_string())));
                    let _ = ev_tx.send(Ev::Acc(Box::new(AccEv::Login { conn, key, name: user, enter, res })));
                });
            }),
        );
    }

    /// Ghi nhớ đăng nhập: mã phiên (nhận qua `session` lần đăng nhập trước) thay cho mật khẩu. Kiểm chữ ký với
    /// pass_hash hiện tại trong DB (rẻ, không cần argon2) rồi đi tiếp như acc_login (acc_login_done).
    pub(crate) fn acc_token(&mut self, conn: u64, v: &Value) {
        if self.login_conns.contains(&conn) {
            return;
        }
        let tok = vs(v, "token").trim().to_string();
        let enter = vs(v, "enter").trim().to_lowercase();
        let Some((key, exp)) = auth::token_parse(&tok) else { return self.token_err(conn) };
        if self.token_secret.is_empty() || exp < auth::unix_secs() {
            return self.token_err(conn);
        }
        let akey = format!("acc:{key}");
        if self.login_keys.contains(&akey) {
            return self.login_err(conn, "Tài khoản đang đăng nhập, thử lại sau");
        }
        let ip = format!("ip:{}", self.conn_ip.get(&conn).map(|s| s.as_str()).unwrap_or("?"));
        if let Some(ms) = self.fail_ip.blocked(&ip, self.now) {
            return self.login_err(conn, &auth::blocked_msg(ms));
        }
        self.login_conns.insert(conn);
        self.login_keys.insert(akey);
        let (ev_tx, secret) = (self.ev_tx.clone(), self.token_secret.clone());
        self.db.load_account(
            key.clone(),
            Box::new(move |loaded| {
                let (name, res) = match loaded {
                    Err(e) => (String::new(), Err(AccFail::Err(e))),
                    Ok(l) => match l.acc {
                        Some((name, h)) if auth::token_ok(&secret, &tok, &h, auth::unix_secs()) => {
                            (name, Ok(AccOk { hash: h, save_acc: false, chars: l.chars, claim: None }))
                        }
                        _ => (String::new(), Err(AccFail::Token)),
                    },
                };
                let _ = ev_tx.send(Ev::Acc(Box::new(AccEv::Login { conn, key, name, enter, res })));
            }),
        );
    }

    fn token_err(&self, conn: u64) {
        self.acc_send(conn, &json!({"t": "err", "code": "token", "msg": "Phiên đăng nhập đã hết hạn, vui lòng đăng nhập lại"}));
    }

    pub(crate) fn acc_event(&mut self, ev: AccEv) {
        match ev {
            AccEv::Login { conn, key, name, enter, res } => self.acc_login_done(conn, key, name, enter, res),
            AccEv::NameChecked { conn, nc, res } => self.char_create_done(conn, nc, res),
            AccEv::Loaded { conn, key, res } => self.char_enter_done(conn, key, res),
            AccEv::Refreshed { conn, res } => match res {
                Ok(chars) => self.send_chars(conn, &chars),
                Err(e) => eprintln!("[acc] lỗi đọc danh sách: {e}"),
            },
        }
    }

    fn acc_login_done(&mut self, conn: u64, key: String, name: String, enter: String, res: Result<AccOk, AccFail>) {
        let akey = format!("acc:{key}");
        self.login_conns.remove(&conn);
        self.login_keys.remove(&akey);
        let ip = format!("ip:{}", self.conn_ip.get(&conn).map(|s| s.as_str()).unwrap_or("?"));
        let now = self.now;
        let ok = match res {
            Err(AccFail::Err(e)) => {
                eprintln!("[acc] lỗi {key}: {e}");
                return self.login_err(conn, "Lỗi máy chủ, vui lòng thử lại sau");
            }
            Err(AccFail::Short) => return self.login_err(conn, "Tài khoản mới: mật khẩu phải dài 6–64 ký tự"),
            Err(AccFail::Wrong) => {
                self.fail_ip.fail(&ip, now);
                self.fail_acc.fail(&akey, now);
                return self.login_err(conn, "Sai mật khẩu");
            }
            Err(AccFail::Token) => {
                self.fail_ip.fail(&ip, now);
                return self.token_err(conn);
            }
            Ok(ok) => ok,
        };
        self.fail_acc.clear(&akey);
        if ok.save_acc {
            self.db.save_account(&key, &name, &ok.hash);
        }
        let mut chars = ok.chars;
        if let Some(mut lg) = ok.claim {
            lg.acc = key.clone();
            lg.pass = ok.hash.clone();
            self.db.save_player(&lg);
            chars.insert(0, lg);
        }
        if !self.conns.contains_key(&conn) || self.conn_player.contains_key(&conn) {
            return;
        }
        let keys: Vec<String> = chars.iter().map(|s| s.name.to_lowercase()).collect();
        if !self.token_secret.is_empty() {
            // mã phiên mới (gia hạn mỗi lần đăng nhập) → client lưu để lần sau khỏi nhập mật khẩu
            let tok = auth::token_make(&self.token_secret, &key, &ok.hash, auth::unix_secs());
            self.acc_send(conn, &json!({"t": "session", "token": tok}));
        }
        self.conn_acc.insert(conn, AccSess { key: key.clone(), name, hash: ok.hash, chars: keys });
        if !enter.is_empty() {
            return self.char_enter(conn, &json!({"name": enter}));
        }
        self.send_chars(conn, &chars);
    }

    fn send_chars(&mut self, conn: u64, chars: &[PlayerSave]) {
        let list: Vec<Value> = chars.iter().map(|s| self.char_summary(s)).collect();
        let Some(sess) = self.conn_acc.get_mut(&conn) else { return };
        sess.chars = chars.iter().map(|s| s.name.to_lowercase()).collect();
        let v = json!({"t": "chars", "acc": sess.name, "max": MAX_CHARS, "chars": list});
        self.acc_send(conn, &v);
    }

    pub(crate) fn char_create(&mut self, conn: u64, v: &Value) {
        let Some(sess) = self.conn_acc.get(&conn) else {
            return self.login_err(conn, "Chưa đăng nhập tài khoản");
        };
        if sess.chars.len() >= MAX_CHARS {
            return self.login_err(conn, "Tài khoản đã đủ nhân vật");
        }
        let name = vs(v, "name").trim().to_string();
        if !valid_name(&name) {
            return self.login_err(conn, "Tên phải dài 2–16 ký tự, chỉ gồm chữ, số và dấu _");
        }
        let cls = vs(v, "cls").to_string();
        if !self.data.classes.iter().any(|(id, _, _)| *id == cls) {
            return self.login_err(conn, "Hãy chọn hệ");
        }
        let gender = if vs(v, "gender") == "nu" { "nu" } else { "nam" };
        let hs: String = vs(v, "hs").chars().filter(|c| c.is_ascii_alphanumeric() || *c == '_').take(24).collect();
        let hc = v["hc"].as_u64().unwrap_or(0).min(5) as u8;
        let key = name.to_lowercase();
        if self.names.contains_key(&key) || self.login_keys.contains(&key) {
            return self.login_err(conn, "Tên này đã có người dùng");
        }
        if self.login_conns.contains(&conn) {
            return;
        }
        self.login_conns.insert(conn);
        self.login_keys.insert(key.clone());
        let ev_tx = self.ev_tx.clone();
        let nc = NewChar { name, cls, gender, hs, hc };
        self.db.load_player(
            key,
            Box::new(move |r| {
                let _ = ev_tx.send(Ev::Acc(Box::new(AccEv::NameChecked { conn, nc, res: r.map(|o| o.is_some()) })));
            }),
        );
    }

    fn char_create_done(&mut self, conn: u64, nc: NewChar, res: Result<bool, String>) {
        let key = nc.name.to_lowercase();
        self.login_conns.remove(&conn);
        self.login_keys.remove(&key);
        match res {
            Err(e) => {
                eprintln!("[acc] lỗi kiểm tên {key}: {e}");
                return self.login_err(conn, "Lỗi máy chủ, vui lòng thử lại sau");
            }
            Ok(true) => return self.login_err(conn, "Tên này đã có người dùng"),
            Ok(false) => {}
        }
        let data = self.data;
        let Some(sess) = self.conn_acc.get_mut(&conn) else { return };
        if sess.chars.len() >= MAX_CHARS {
            return;
        }
        let mut s = PlayerSave {
            name: nc.name.clone(),
            pass: sess.hash.clone(),
            cls: nc.cls,
            gender: nc.gender.into(),
            acc: sess.key.clone(),
            hs: nc.hs,
            hc: nc.hc,
            lv: 1,
            gold: 100,
            sp: 1,
            map: data.maps[0].id.clone(),
            map_ver: crate::mapgen::MAP_VER,
            x: data.maps[0].spawn.0,
            y: data.maps[0].spawn.1,
            hp: 1e9,
            mp: 1e9,
            ..Default::default()
        };
        s.equip.insert("weapon".into(), Stack::new("kiem_go", 1));
        s.normalize(data);
        items::add(&mut s.bag, data, "binh_hp", 5, 0);
        self.db.save_player(&s);
        sess.chars.push(key);
        println!("[acc] {} tạo nhân vật {}", sess.key, s.name);
        // gửi lại danh sách (đọc lại từ DB để đúng thứ tự / dữ liệu)
        let akey = sess.key.clone();
        self.acc_refresh(conn, akey);
    }

    /// Đọc lại danh sách nhân vật của tài khoản rồi gửi `chars`.
    fn acc_refresh(&mut self, conn: u64, key: String) {
        let ev_tx = self.ev_tx.clone();
        self.db.load_account(
            key,
            Box::new(move |r| {
                let _ = ev_tx.send(Ev::Acc(Box::new(AccEv::Refreshed { conn, res: r.map(|l| l.chars) })));
            }),
        );
    }

    pub(crate) fn char_enter(&mut self, conn: u64, v: &Value) {
        let Some(sess) = self.conn_acc.get(&conn) else {
            return self.login_err(conn, "Chưa đăng nhập tài khoản");
        };
        let key = vs(v, "name").trim().to_lowercase();
        if !sess.chars.contains(&key) {
            return self.login_err(conn, "Nhân vật không thuộc tài khoản này");
        }
        if self.login_keys.contains(&key) || self.login_conns.contains(&conn) {
            return self.login_err(conn, "Nhân vật này đang đăng nhập, thử lại sau");
        }
        if let Some(&eid) = self.names.get(&key) {
            // cùng tài khoản vào lại nhân vật đang online: điện thoại khoá màn hình rồi mở lại (kết nối cũ chưa im quá
            // IDLE_SECS nên server vẫn giữ) hoặc mở trên máy khác → đá kết nối cũ, lưu nhân vật rồi nạp lại từ DB
            // (cùng luồng ghi DB nên đọc được bản vừa lưu). Trước đây trả "đang online" → client bị đẩy về màn đăng nhập.
            self.kick_player(eid, "Nhân vật đã vào game từ nơi khác");
        }
        self.login_conns.insert(conn);
        self.login_keys.insert(key.clone());
        let ev_tx = self.ev_tx.clone();
        let k2 = key.clone();
        self.db.load_player(
            key,
            Box::new(move |res| {
                let _ = ev_tx.send(Ev::Acc(Box::new(AccEv::Loaded { conn, key: k2, res })));
            }),
        );
    }

    /// Đá kết nối đang giữ nhân vật `eid`: báo `kicked` (client không tự kết nối lại), đóng socket, nhân vật thoát + lưu DB.
    fn kick_player(&mut self, eid: u32, msg: &str) {
        if let Some(c) = self.conn_player.iter().find(|(_, &e)| e == eid).map(|(&c, _)| c) {
            if let Some(tx) = self.conns.remove(&c) {
                send_tx(&tx, &json!({"t": "kicked", "msg": msg}));
                let _ = tx.send(crate::net::CLOSE.to_string());
            }
            self.conn_player.remove(&c);
            self.conn_ip.remove(&c);
            self.conn_acc.remove(&c);
        }
        self.logout(eid);
    }

    fn char_enter_done(&mut self, conn: u64, key: String, res: Result<Option<PlayerSave>, String>) {
        self.login_conns.remove(&conn);
        self.login_keys.remove(&key);
        let Some(acc) = self.conn_acc.get(&conn).map(|s| s.key.clone()) else { return };
        let s = match res {
            Ok(Some(s)) if s.acc == acc => s,
            Ok(_) => return self.login_err(conn, "Nhân vật không thuộc tài khoản này"),
            Err(e) => {
                eprintln!("[acc] lỗi đọc {key}: {e}");
                return self.login_err(conn, "Lỗi máy chủ, vui lòng thử lại sau");
            }
        };
        if !self.conns.contains_key(&conn) || self.conn_player.contains_key(&conn) {
            return;
        }
        if self.names.contains_key(&key) {
            return self.login_err(conn, "Nhân vật này đang online");
        }
        self.enter_world(conn, s, false);
    }
}
