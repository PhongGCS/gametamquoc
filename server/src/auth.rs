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
