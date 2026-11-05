//! Legacy JSON files (pre-SQLite) — only read once by the migration in `db.rs`.

use serde::de::DeserializeOwned;
use std::path::Path;

pub fn load_json<T: DeserializeOwned + Default>(path: &Path) -> T {
    match std::fs::read_to_string(path) {
        Ok(s) => serde_json::from_str(&s).unwrap_or_else(|e| {
            eprintln!("[save] lỗi đọc {}: {e}", path.display());
            T::default()
        }),
        Err(_) => T::default(),
    }
}
