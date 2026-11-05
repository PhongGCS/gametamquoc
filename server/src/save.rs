//! JSON file persistence.

use crate::player::PlayerSave;
use serde::{de::DeserializeOwned, Serialize};
use std::path::{Path, PathBuf};

fn player_path(dir: &str, key: &str) -> PathBuf {
    Path::new(dir).join("players").join(format!("{key}.json"))
}

pub fn load_json<T: DeserializeOwned + Default>(path: &Path) -> T {
    match std::fs::read_to_string(path) {
        Ok(s) => serde_json::from_str(&s).unwrap_or_else(|e| {
            eprintln!("[save] lỗi đọc {}: {e}", path.display());
            T::default()
        }),
        Err(_) => T::default(),
    }
}

pub fn save_json<T: Serialize>(path: &Path, v: &T) {
    if let Some(parent) = path.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    let tmp = path.with_extension("json.tmp");
    match serde_json::to_string_pretty(v) {
        Ok(s) => {
            if std::fs::write(&tmp, s).is_ok() {
                let _ = std::fs::rename(&tmp, path);
            } else {
                eprintln!("[save] không ghi được {}", path.display());
            }
        }
        Err(e) => eprintln!("[save] lỗi serialize: {e}"),
    }
}

pub fn load_player(dir: &str, key: &str) -> Option<PlayerSave> {
    let p = player_path(dir, key);
    let s = std::fs::read_to_string(&p).ok()?;
    serde_json::from_str(&s).ok()
}

pub fn save_player(dir: &str, s: &PlayerSave) {
    save_json(&player_path(dir, &s.name.to_lowercase()), s);
}
