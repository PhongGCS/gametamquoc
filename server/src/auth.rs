//! Password hashing (argon2id, legacy sha256 upgrade) and login rate limiting.

use crate::player::PlayerSave;
use argon2::password_hash::{rand_core::OsRng, PasswordHash, PasswordHasher, PasswordVerifier, SaltString};
use argon2::Argon2;
use sha2::{Digest, Sha256};
use std::collections::{HashMap, VecDeque};

pub const PASS_MIN: usize = 6;
pub const PASS_MAX: usize = 64;

/// argon2id PHC string with a random salt.
pub fn hash(pass: &str) -> Result<String, String> {
    let salt = SaltString::generate(&mut OsRng);
    Argon2::default().hash_password(pass.as_bytes(), &salt).map(|h| h.to_string()).map_err(|e| e.to_string())
}

fn legacy_sha256(key: &str, pass: &str) -> String {
    let mut h = Sha256::new();
    h.update(format!("{key}:{pass}").as_bytes());
    h.finalize().iter().map(|b| format!("{b:02x}")).collect()
}

fn ct_eq(a: &[u8], b: &[u8]) -> bool {
    a.len() == b.len() && a.iter().zip(b).fold(0u8, |acc, (x, y)| acc | (x ^ y)) == 0
}

pub enum Verify {
    Ok,
    /// Old sha256 hash matched — here is the new argon2 hash to store.
    OkRehash(String),
    Bad,
}

/// Check `pass` against a stored hash (argon2 PHC string, or legacy `sha256(key:pass)` hex).
pub fn verify(key: &str, pass: &str, stored: &str) -> Verify {
    if stored.starts_with("$argon2") {
        return match PasswordHash::new(stored) {
            Ok(h) if Argon2::default().verify_password(pass.as_bytes(), &h).is_ok() => Verify::Ok,
            _ => Verify::Bad,
        };
    }
    if ct_eq(legacy_sha256(key, pass).as_bytes(), stored.as_bytes()) {
        match hash(pass) {
            Ok(h) => Verify::OkRehash(h),
            Err(e) => {
                eprintln!("[auth] lỗi băm lại mật khẩu {key}: {e}");
                Verify::Ok
            }
        }
    } else {
        Verify::Bad
    }
}

/// Result of the off-thread part of a login (DB load + argon2), fed back to the game loop as `Ev::Login`.
pub struct LoginDone {
    pub conn: u64,
    pub key: String,
    pub name: String,
    pub cls: String,
    pub gender: &'static str,
    pub outcome: Outcome,
}

pub enum Outcome {
    /// Existing character, password OK. `rehashed` = legacy hash replaced (save it now).
    LoggedIn { save: Box<PlayerSave>, rehashed: bool },
    /// No such character and creation allowed: argon2 hash of the new password.
    Create { hash: String },
    /// No such character and creation not allowed (message for the client).
    NoChar(&'static str),
    WrongPass,
    Error(String),
}

/// The blocking part of a login: runs on a blocking thread with the DB load result.
pub fn process(key: &str, pass: &str, loaded: Result<Option<PlayerSave>, String>, can_create: Result<(), &'static str>) -> Outcome {
    match loaded {
        Err(e) => Outcome::Error(e),
        Ok(Some(mut s)) => match verify(key, pass, &s.pass) {
            Verify::Ok => Outcome::LoggedIn { save: Box::new(s), rehashed: false },
            Verify::OkRehash(h) => {
                s.pass = h;
                Outcome::LoggedIn { save: Box::new(s), rehashed: true }
            }
            Verify::Bad => Outcome::WrongPass,
        },
        Ok(None) => match can_create {
            Err(m) => Outcome::NoChar(m),
            Ok(()) => match hash(pass) {
                Ok(hash) => Outcome::Create { hash },
                Err(e) => Outcome::Error(e),
            },
        },
    }
}

// ------------------------------------------------------------------ rate limit

/// Sliding-window failure counter: more than `max` failures within `window_ms` → blocked.
pub struct Limiter {
    fails: HashMap<String, VecDeque<u64>>,
    max: usize,
    window_ms: u64,
}

impl Limiter {
    pub fn new(max: usize, window_ms: u64) -> Limiter {
        Limiter { fails: HashMap::new(), max: max.max(1), window_ms }
    }

    fn prune(&mut self, key: &str, now: u64) {
        if let Some(q) = self.fails.get_mut(key) {
            while q.front().is_some_and(|t| now >= t + self.window_ms) {
                q.pop_front();
            }
            if q.is_empty() {
                self.fails.remove(key);
            }
        }
    }

    /// `Some(ms until unblocked)` if `key` has used up its failures.
    pub fn blocked(&mut self, key: &str, now: u64) -> Option<u64> {
        self.prune(key, now);
        let q = self.fails.get(key)?;
        if q.len() >= self.max {
            // unblocked once enough old failures leave the window
            let t = q[q.len() - self.max];
            Some((t + self.window_ms).saturating_sub(now))
        } else {
            None
        }
    }

    pub fn fail(&mut self, key: &str, now: u64) {
        self.prune(key, now);
        let q = self.fails.entry(key.to_string()).or_default();
        q.push_back(now);
        while q.len() > self.max {
            q.pop_front();
        }
    }

    pub fn clear(&mut self, key: &str) {
        self.fails.remove(key);
    }

    /// Drop expired entries (call now and then).
    pub fn gc(&mut self, now: u64) {
        let w = self.window_ms;
        self.fails.retain(|_, q| q.back().is_some_and(|t| now < t + w));
    }
}

pub fn blocked_msg(ms: u64) -> String {
    let mins = ms.div_ceil(60_000).max(1);
    format!("Sai mật khẩu quá nhiều lần, thử lại sau {mins} phút")
}

// ------------------------------------------------------------------ ghi nhớ đăng nhập (acc_token)
// Mã phiên "<acc_key>.<hết hạn, unix giây>.<hmac hex>" = HMAC-SHA256(khoá máy chủ, "<acc_key>.<hết hạn>.<pass_hash>").
// Không lưu gì thêm trong DB: ký kèm pass_hash nên đổi mật khẩu là mọi mã cũ hết hiệu lực. Khoá máy chủ ở
// DATA_DIR/session.key (32 byte ngẫu nhiên, tạo lần đầu); xoá file = đăng xuất mọi máy. acc_key không chứa "." (valid_name).

pub const TOKEN_DAYS: i64 = 30;

pub fn unix_secs() -> i64 {
    std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_secs() as i64).unwrap_or(0)
}

fn hmac_sha256(key: &[u8], msg: &[u8]) -> [u8; 32] {
    let mut k = [0u8; 64];
    if key.len() > 64 {
        k[..32].copy_from_slice(&Sha256::digest(key));
    } else {
        k[..key.len()].copy_from_slice(key);
    }
    let mut inner = Sha256::new();
    inner.update(k.map(|b| b ^ 0x36));
    inner.update(msg);
    let mut outer = Sha256::new();
    outer.update(k.map(|b| b ^ 0x5c));
    outer.update(inner.finalize());
    outer.finalize().into()
}

fn token_sig(secret: &[u8], key: &str, exp: i64, pass_hash: &str) -> String {
    hex(&hmac_sha256(secret, format!("{key}.{exp}.{pass_hash}").as_bytes()))
}

fn hex(b: &[u8]) -> String {
    b.iter().map(|x| format!("{x:02x}")).collect()
}

/// Mã mới hạn TOKEN_DAYS ngày cho tài khoản `key` (chữ thường).
pub fn token_make(secret: &[u8], key: &str, pass_hash: &str, now_s: i64) -> String {
    let exp = now_s + TOKEN_DAYS * 86_400;
    format!("{key}.{exp}.{}", token_sig(secret, key, exp, pass_hash))
}

/// Tách mã → (acc_key, hết hạn); sai dạng → None. Chưa kiểm chữ ký (cần pass_hash trong DB).
pub fn token_parse(tok: &str) -> Option<(String, i64)> {
    let mut it = tok.rsplitn(3, '.');
    let (sig, exp, key) = (it.next()?, it.next()?, it.next()?);
    if sig.len() != 64 || key.is_empty() || key.chars().count() > 16 {
        return None;
    }
    Some((key.to_string(), exp.parse().ok()?))
}

/// Mã còn hạn và đúng chữ ký với pass_hash hiện tại của tài khoản.
pub fn token_ok(secret: &[u8], tok: &str, pass_hash: &str, now_s: i64) -> bool {
    let Some((key, exp)) = token_parse(tok) else { return false };
    if secret.is_empty() || exp < now_s {
        return false;
    }
    let sig = tok.rsplit('.').next().unwrap_or("");
    ct_eq(sig.as_bytes(), token_sig(secret, &key, exp, pass_hash).as_bytes())
}

/// Đọc / tạo DATA_DIR/session.key. Lỗi → khoá rỗng (tắt ghi nhớ đăng nhập, vẫn đăng nhập bằng mật khẩu được).
pub fn load_secret(data_dir: &str) -> Vec<u8> {
    let p = std::path::Path::new(data_dir).join("session.key");
    if let Ok(b) = std::fs::read(&p) {
        if b.len() >= 32 {
            return b;
        }
    }
    let mut b = vec![0u8; 32];
    rand::RngCore::fill_bytes(&mut rand::rngs::OsRng, &mut b);
    match std::fs::write(&p, &b) {
        Ok(()) => {
            #[cfg(unix)]
            {
                use std::os::unix::fs::PermissionsExt;
                let _ = std::fs::set_permissions(&p, std::fs::Permissions::from_mode(0o600));
            }
            b
        }
        Err(e) => {
            eprintln!("[auth] không ghi được {}: {e} — tắt ghi nhớ đăng nhập", p.display());
            Vec::new()
        }
    }
}

#[cfg(test)]
mod token_tests {
    use super::*;

    #[test]
    fn token_roundtrip() {
        let s = [7u8; 32];
        let t = token_make(&s, "lưu_bị", "$argon2id$h1", 1_000);
        assert_eq!(token_parse(&t).map(|x| x.0), Some("lưu_bị".to_string()));
        assert!(token_ok(&s, &t, "$argon2id$h1", 1_000));
        assert!(!token_ok(&s, &t, "$argon2id$h2", 1_000), "đổi mật khẩu → mã cũ hết hiệu lực");
        assert!(!token_ok(&[8u8; 32], &t, "$argon2id$h1", 1_000), "khác khoá máy chủ");
        assert!(!token_ok(&s, &t, "$argon2id$h1", 1_000 + TOKEN_DAYS * 86_400 + 1), "hết hạn");
        assert!(!token_ok(&s, &t.replacen("lưu_bị", "tào_tháo", 1), "$argon2id$h1", 1_000), "đổi tài khoản trong mã");
        assert!(!token_ok(&[], &t, "$argon2id$h1", 1_000));
        // HMAC-SHA256 chuẩn (RFC 4231 test case 2)
        assert_eq!(hex(&hmac_sha256(b"Jefe", b"what do ya want for nothing?")),
                   "5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843");
    }
}
