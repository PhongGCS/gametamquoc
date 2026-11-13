//! SQLite persistence (`DATA_DIR/game.db`, WAL).
//!
//! All database I/O after startup runs on one dedicated writer thread fed by a channel, so a slow disk never
//! stalls the 20Hz game loop. Loads go through the same queue (FIFO), so a login always sees the save queued by
//! an earlier logout. Startup (schema, one-time JSON migration, loading guilds + market) runs synchronously.

use crate::player::PlayerSave;
use crate::save;
use crate::social::{Guild, GuildsFile, Listing, MarketState};
use rusqlite::{params, Connection, OptionalExtension};
use std::path::{Path, PathBuf};
use std::sync::mpsc;

pub type LoadCb = Box<dyn FnOnce(Result<Option<PlayerSave>, String>) + Send>;

enum Cmd {
    SavePlayer(Box<PlayerSave>),
    SaveGuilds(Vec<Guild>),
    SaveMarket(Box<MarketState>),
    LoadPlayer(String, LoadCb),
    Flush(mpsc::Sender<()>),
    LoadAccount(String, AccCb),
    /// acc_key, tên, mật khẩu băm
    SaveAccount(String, String, String),
    /// Admin web: find saved players whose name contains the text.
    Search(String, SearchCb),
}

/// Tài khoản: (tên, mật khẩu băm) nếu có, các nhân vật thuộc tài khoản, nhân vật cũ cùng tên chưa thuộc tài khoản nào.
pub struct AccountLoad {
    pub acc: Option<(String, String)>,
    pub chars: Vec<PlayerSave>,
    pub legacy: Option<PlayerSave>,
}
pub type AccCb = Box<dyn FnOnce(Result<AccountLoad, String>) + Send>;

pub type SearchCb = Box<dyn FnOnce(Result<Vec<serde_json::Value>, String>) + Send>;

/// Handle to the writer thread (cheap to clone).
#[derive(Clone)]
pub struct Db {
    tx: mpsc::Sender<Cmd>,
}

const SCHEMA: &str = "
CREATE TABLE IF NOT EXISTS players (
    name_key   TEXT PRIMARY KEY,          -- lowercase character/account name
    name       TEXT NOT NULL,             -- display name
    pass_hash  TEXT NOT NULL,             -- argon2id PHC string (or legacy sha256 hex until next login)
    cls        TEXT NOT NULL,
    lv         INTEGER NOT NULL,
    data       TEXT NOT NULL,             -- PlayerSave as JSON (without pass)
    created_at INTEGER NOT NULL,          -- unix seconds
    updated_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS players_lv ON players(lv);
CREATE INDEX IF NOT EXISTS players_updated ON players(updated_at);
-- Tài khoản nhiều nhân vật: players.data.acc = acc_key (nhân vật cũ chưa có acc: tài khoản trùng tên nhận khi đăng nhập)
CREATE TABLE IF NOT EXISTS accounts (
    acc_key    TEXT PRIMARY KEY,          -- lowercase account name
    name       TEXT NOT NULL,
    pass_hash  TEXT NOT NULL,             -- argon2id PHC string
    created_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS players_acc ON players(json_extract(data, '$.acc'));
CREATE TABLE IF NOT EXISTS guilds (
    name_key   TEXT PRIMARY KEY,
    name       TEXT NOT NULL,
    data       TEXT NOT NULL,             -- Guild as JSON
    updated_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS market_listings (
    id      INTEGER PRIMARY KEY,
    seller  TEXT NOT NULL,
    item    TEXT NOT NULL,                -- Stack as JSON
    price   INTEGER NOT NULL,
    created INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS market_listings_seller ON market_listings(seller);
CREATE TABLE IF NOT EXISTS market_proceeds (
    name_key TEXT PRIMARY KEY,            -- offline seller (lowercase)
    gold     INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
";

fn unix_secs() -> i64 {
    std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_secs() as i64).unwrap_or(0)
}

fn err<E: std::fmt::Display>(e: E) -> String {
    e.to_string()
}

/// Open (or create) `DATA_DIR/game.db`, migrate old JSON data once, load guilds + market and start the writer thread.
pub fn open(data_dir: &str) -> Result<(Db, Vec<Guild>, MarketState), String> {
    let dir = Path::new(data_dir);
    std::fs::create_dir_all(dir).map_err(|e| format!("không tạo được {}: {e}", dir.display()))?;
    let path = dir.join("game.db");
    let mut conn = Connection::open(&path).map_err(|e| format!("không mở được {}: {e}", path.display()))?;
    conn.pragma_update(None, "journal_mode", "WAL").map_err(err)?;
    conn.pragma_update(None, "synchronous", "NORMAL").map_err(err)?;
    conn.busy_timeout(std::time::Duration::from_secs(5)).map_err(err)?;
    conn.execute_batch(SCHEMA).map_err(err)?;
    migrate_json(&mut conn, dir)?;
    let guilds = load_guilds(&conn)?;
    let market = load_market(&conn)?;
    let n: i64 = conn.query_row("SELECT COUNT(*) FROM players", [], |r| r.get(0)).map_err(err)?;
    println!("[db] {} — {n} nhân vật, {} bang, {} món trên chợ", path.display(), guilds.len(), market.listings.len());

    let (tx, rx) = mpsc::channel::<Cmd>();
    std::thread::Builder::new()
        .name("db-writer".into())
        .spawn(move || writer(conn, rx))
        .map_err(err)?;
    Ok((Db { tx }, guilds, market))
}

impl Db {
    fn send(&self, c: Cmd) {
        if self.tx.send(c).is_err() {
            eprintln!("[db] luồng ghi đã dừng — không lưu được!");
        }
    }
    pub fn save_player(&self, s: &PlayerSave) {
        self.send(Cmd::SavePlayer(Box::new(s.clone())));
    }
    pub fn save_guilds(&self, g: &[Guild]) {
        self.send(Cmd::SaveGuilds(g.to_vec()));
    }
    pub fn save_market(&self, m: &MarketState) {
        self.send(Cmd::SaveMarket(Box::new(m.clone())));
    }
    /// Load a player (by lowercase key) on the writer thread; `cb` runs there with the result.
    pub fn load_player(&self, key: String, cb: LoadCb) {
        if let Err(mpsc::SendError(Cmd::LoadPlayer(_, cb))) = self.tx.send(Cmd::LoadPlayer(key, cb)) {
            cb(Err("db writer stopped".into()));
        }
    }
    /// Đọc tài khoản + danh sách nhân vật (theo acc_key thường) trên luồng ghi.
    pub fn load_account(&self, key: String, cb: AccCb) {
        if let Err(mpsc::SendError(Cmd::LoadAccount(_, cb))) = self.tx.send(Cmd::LoadAccount(key, cb)) {
            cb(Err("db writer stopped".into()));
        }
    }
    pub fn save_account(&self, key: &str, name: &str, hash: &str) {
        self.send(Cmd::SaveAccount(key.into(), name.into(), hash.into()));
    }
    /// Admin web: search saved players by (part of) name; `cb` runs on the writer thread.
    pub fn search_players(&self, q: String, cb: SearchCb) {
        if let Err(mpsc::SendError(Cmd::Search(_, cb))) = self.tx.send(Cmd::Search(q, cb)) {
            cb(Err("db writer stopped".into()));
        }
    }
    /// Block until everything queued so far is committed (used at shutdown).
    pub fn flush(&self) {
        let (tx, rx) = mpsc::channel();
        self.send(Cmd::Flush(tx));
        let _ = rx.recv_timeout(std::time::Duration::from_secs(15));
    }
}

// ------------------------------------------------------------------ writer thread

fn writer(conn: Connection, rx: mpsc::Receiver<Cmd>) {
    while let Ok(first) = rx.recv() {
        // drain whatever else is queued and write it in one transaction
        let mut batch = vec![first];
        while batch.len() < 2000 {
            match rx.try_recv() {
                Ok(c) => batch.push(c),
                Err(_) => break,
            }
        }
        let mut in_tx = false;
        for c in batch {
            match c {
                Cmd::SavePlayer(s) => {
                    begin(&conn, &mut in_tx);
                    if let Err(e) = write_player(&conn, &s, unix_secs()) {
                        eprintln!("[db] lỗi lưu {}: {e}", s.name);
                    }
                }
                Cmd::SaveGuilds(g) => {
                    begin(&conn, &mut in_tx);
                    if let Err(e) = write_guilds(&conn, &g) {
                        eprintln!("[db] lỗi lưu bang hội: {e}");
                    }
                }
                Cmd::SaveMarket(m) => {
                    begin(&conn, &mut in_tx);
                    if let Err(e) = write_market(&conn, &m) {
                        eprintln!("[db] lỗi lưu chợ: {e}");
                    }
                }
                Cmd::LoadPlayer(key, cb) => {
                    commit(&conn, &mut in_tx);
                    cb(read_player(&conn, &key));
                }
                Cmd::LoadAccount(key, cb) => {
                    commit(&conn, &mut in_tx);
                    cb(read_account(&conn, &key));
                }
                Cmd::SaveAccount(key, name, hash) => {
                    begin(&conn, &mut in_tx);
                    if let Err(e) = conn
                        .prepare_cached(
                            "INSERT INTO accounts(acc_key,name,pass_hash,created_at) VALUES(?1,?2,?3,?4)
                             ON CONFLICT(acc_key) DO UPDATE SET name=excluded.name, pass_hash=excluded.pass_hash",
                        )
                        .and_then(|mut st| st.execute(params![key, name, hash, unix_secs()]))
                    {
                        eprintln!("[db] lỗi lưu tài khoản {key}: {e}");
                    }
                }
                Cmd::Search(q, cb) => {
                    commit(&conn, &mut in_tx);
                    cb(search_players(&conn, &q));
                }
                Cmd::Flush(ack) => {
                    commit(&conn, &mut in_tx);
                    let _ = conn.execute_batch("PRAGMA wal_checkpoint(TRUNCATE)");
                    let _ = ack.send(());
                }
            }
        }
        commit(&conn, &mut in_tx);
    }
    let _ = conn.execute_batch("PRAGMA wal_checkpoint(TRUNCATE)");
}

fn begin(conn: &Connection, in_tx: &mut bool) {
    if !*in_tx {
        match conn.execute_batch("BEGIN") {
            Ok(()) => *in_tx = true,
            Err(e) => eprintln!("[db] BEGIN lỗi: {e}"),
        }
    }
}

fn commit(conn: &Connection, in_tx: &mut bool) {
    if *in_tx {
        if let Err(e) = conn.execute_batch("COMMIT") {
            eprintln!("[db] COMMIT lỗi: {e}");
            let _ = conn.execute_batch("ROLLBACK");
        }
        *in_tx = false;
    }
}

fn write_player(conn: &Connection, s: &PlayerSave, now: i64) -> Result<(), String> {
    let mut v = serde_json::to_value(s).map_err(err)?;
    if let Some(o) = v.as_object_mut() {
        o.remove("pass");
    }
    let data = serde_json::to_string(&v).map_err(err)?;
    conn.prepare_cached(
        "INSERT INTO players(name_key,name,pass_hash,cls,lv,data,created_at,updated_at) VALUES(?1,?2,?3,?4,?5,?6,?7,?7)
         ON CONFLICT(name_key) DO UPDATE SET name=excluded.name, pass_hash=excluded.pass_hash, cls=excluded.cls,
           lv=excluded.lv, data=excluded.data, updated_at=excluded.updated_at",
    )
    .and_then(|mut st| st.execute(params![s.name.to_lowercase(), s.name, s.pass, s.cls, s.lv, data, now]))
    .map_err(err)?;
    Ok(())
}

fn read_player(conn: &Connection, key: &str) -> Result<Option<PlayerSave>, String> {
    let row: Option<(String, String)> = conn
        .prepare_cached("SELECT pass_hash, data FROM players WHERE name_key = ?1")
        .and_then(|mut st| st.query_row([key], |r| Ok((r.get(0)?, r.get(1)?))).optional())
        .map_err(err)?;
    match row {
        None => Ok(None),
        Some((pass, data)) => {
            let mut s: PlayerSave = serde_json::from_str(&data).map_err(|e| format!("dữ liệu hỏng ({key}): {e}"))?;
            s.pass = pass;
            Ok(Some(s))
        }
    }
}

fn read_account(conn: &Connection, key: &str) -> Result<AccountLoad, String> {
    let acc: Option<(String, String)> = conn
        .prepare_cached("SELECT name, pass_hash FROM accounts WHERE acc_key = ?1")
        .and_then(|mut st| st.query_row([key], |r| Ok((r.get(0)?, r.get(1)?))).optional())
        .map_err(err)?;
    let mut chars = Vec::new();
    {
        let mut st = conn
            .prepare_cached("SELECT pass_hash, data FROM players WHERE json_extract(data, '$.acc') = ?1 ORDER BY created_at")
            .map_err(err)?;
        let rows = st.query_map([key], |r| Ok((r.get::<_, String>(0)?, r.get::<_, String>(1)?))).map_err(err)?;
        for row in rows {
            let (pass, data) = row.map_err(err)?;
            match serde_json::from_str::<PlayerSave>(&data) {
                Ok(mut s) => {
                    s.pass = pass;
                    chars.push(s);
                }
                Err(e) => eprintln!("[db] bỏ qua nhân vật hỏng của tài khoản {key}: {e}"),
            }
        }
    }
    let legacy = read_player(conn, key)?.filter(|s| s.acc.is_empty());
    Ok(AccountLoad { acc, chars, legacy })
}

fn search_players(conn: &Connection, q: &str) -> Result<Vec<serde_json::Value>, String> {
    let pat = format!("%{}%", q.to_lowercase().replace('\\', "\\\\").replace('%', "\\%").replace('_', "\\_"));
    let mut st = conn
        .prepare_cached(
            "SELECT name, cls, lv, json_extract(data,'$.gender'), json_extract(data,'$.gold'), json_extract(data,'$.map'), updated_at
             FROM players WHERE name_key LIKE ?1 ESCAPE '\\' ORDER BY updated_at DESC LIMIT 50",
        )
        .map_err(err)?;
    let rows = st
        .query_map([pat], |r| {
            Ok(serde_json::json!({
                "name": r.get::<_, String>(0)?, "cls": r.get::<_, String>(1)?, "lv": r.get::<_, i64>(2)?,
                "gender": r.get::<_, Option<String>>(3)?, "gold": r.get::<_, Option<i64>>(4)?, "map": r.get::<_, Option<String>>(5)?,
                "updated_at": r.get::<_, i64>(6)?,
            }))
        })
        .map_err(err)?;
    rows.collect::<Result<Vec<_>, _>>().map_err(err)
}

fn write_guilds(conn: &Connection, guilds: &[Guild]) -> Result<(), String> {
    let now = unix_secs();
    conn.execute("DELETE FROM guilds", []).map_err(err)?;
    let mut st = conn
        .prepare_cached("INSERT OR REPLACE INTO guilds(name_key,name,data,updated_at) VALUES(?1,?2,?3,?4)")
        .map_err(err)?;
    for g in guilds {
        let data = serde_json::to_string(g).map_err(err)?;
        st.execute(params![g.name.to_lowercase(), g.name, data, now]).map_err(err)?;
    }
    Ok(())
}

fn write_market(conn: &Connection, m: &MarketState) -> Result<(), String> {
    conn.execute("DELETE FROM market_listings", []).map_err(err)?;
    {
        let mut st = conn
            .prepare_cached("INSERT OR REPLACE INTO market_listings(id,seller,item,price,created) VALUES(?1,?2,?3,?4,?5)")
            .map_err(err)?;
        for l in &m.listings {
            let item = serde_json::to_string(&l.item).map_err(err)?;
            st.execute(params![l.id as i64, l.seller, item, l.price as i64, l.created as i64]).map_err(err)?;
        }
    }
    conn.execute("DELETE FROM market_proceeds", []).map_err(err)?;
    {
        let mut st =
            conn.prepare_cached("INSERT OR REPLACE INTO market_proceeds(name_key,gold) VALUES(?1,?2)").map_err(err)?;
        for (k, g) in &m.earnings {
            st.execute(params![k, *g as i64]).map_err(err)?;
        }
    }
    conn.execute(
        "INSERT INTO meta(key,value) VALUES('market_next_id',?1) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
        [m.next_id.to_string()],
    )
    .map_err(err)?;
    Ok(())
}

fn load_guilds(conn: &Connection) -> Result<Vec<Guild>, String> {
    let mut st = conn.prepare("SELECT name_key, data FROM guilds ORDER BY rowid").map_err(err)?;
    let rows = st.query_map([], |r| Ok((r.get::<_, String>(0)?, r.get::<_, String>(1)?))).map_err(err)?;
    let mut out = vec![];
    for r in rows {
        let (k, data) = r.map_err(err)?;
        match serde_json::from_str::<Guild>(&data) {
            Ok(g) => out.push(g),
            Err(e) => eprintln!("[db] bỏ qua bang hỏng {k}: {e}"),
        }
    }
    Ok(out)
}

fn load_market(conn: &Connection) -> Result<MarketState, String> {
    let mut m = MarketState::default();
    {
        let mut st = conn.prepare("SELECT id, seller, item, price, created FROM market_listings ORDER BY id").map_err(err)?;
        let rows = st
            .query_map([], |r| {
                Ok((r.get::<_, i64>(0)?, r.get::<_, String>(1)?, r.get::<_, String>(2)?, r.get::<_, i64>(3)?, r.get::<_, i64>(4)?))
            })
            .map_err(err)?;
        for r in rows {
            let (id, seller, item, price, created) = r.map_err(err)?;
            match serde_json::from_str(&item) {
                Ok(item) => m.listings.push(Listing { id: id as u64, seller, item, price: price as u64, created: created as u64 }),
                Err(e) => eprintln!("[db] bỏ qua món chợ hỏng #{id}: {e}"),
            }
        }
    }
    {
        let mut st = conn.prepare("SELECT name_key, gold FROM market_proceeds").map_err(err)?;
        let rows = st.query_map([], |r| Ok((r.get::<_, String>(0)?, r.get::<_, i64>(1)?))).map_err(err)?;
        for r in rows {
            let (k, g) = r.map_err(err)?;
            m.earnings.insert(k, g as u64);
        }
    }
    let next: Option<String> =
        conn.query_row("SELECT value FROM meta WHERE key='market_next_id'", [], |r| r.get(0)).optional().map_err(err)?;
    let max_id = m.listings.iter().map(|l| l.id).max().unwrap_or(0);
    m.next_id = next.and_then(|v| v.parse().ok()).unwrap_or(0).max(max_id);
    Ok(m)
}

// ------------------------------------------------------------------ one-time JSON migration

fn count(conn: &Connection, table: &str) -> Result<i64, String> {
    conn.query_row(&format!("SELECT COUNT(*) FROM {table}"), [], |r| r.get(0)).map_err(err)
}

/// Rename `p` to `p.migrated` (or `p.migrated.<ts>` if that exists). Never deletes anything.
fn retire(p: &Path) {
    if !p.exists() {
        return;
    }
    let mut to = PathBuf::from(format!("{}.migrated", p.display()));
    if to.exists() {
        to = PathBuf::from(format!("{}.migrated.{}", p.display(), unix_secs()));
    }
    match std::fs::rename(p, &to) {
        Ok(()) => println!("[db] đã đổi tên {} → {}", p.display(), to.display()),
        Err(e) => eprintln!("[db] không đổi tên được {}: {e}", p.display()),
    }
}

/// If the database is empty and old JSON files exist (`players/*.json`, `guilds.json`, `market.json`),
/// import them in one transaction, then rename the old files/dir to `*.migrated`.
fn migrate_json(conn: &mut Connection, dir: &Path) -> Result<(), String> {
    let pdir = dir.join("players");
    let gpath = dir.join("guilds.json");
    let mpath = dir.join("market.json");
    if !pdir.is_dir() && !gpath.is_file() && !mpath.is_file() {
        return Ok(());
    }
    if count(conn, "players")? + count(conn, "guilds")? + count(conn, "market_listings")? + count(conn, "market_proceeds")? > 0 {
        eprintln!("[db] game.db đã có dữ liệu — bỏ qua file JSON cũ trong {}", dir.display());
        return Ok(());
    }
    println!("[db] chuyển dữ liệu JSON cũ trong {} sang game.db ...", dir.display());
    let tx = conn.transaction().map_err(err)?;
    let (mut np, mut bad) = (0usize, 0usize);
    if pdir.is_dir() {
        let entries = std::fs::read_dir(&pdir).map_err(err)?;
        for e in entries.flatten() {
            let p = e.path();
            if p.extension().and_then(|x| x.to_str()) != Some("json") {
                continue;
            }
            let txt = match std::fs::read_to_string(&p) {
                Ok(t) => t,
                Err(e) => {
                    eprintln!("[db] không đọc được {}: {e}", p.display());
                    bad += 1;
                    continue;
                }
            };
            let mut s: PlayerSave = match serde_json::from_str(&txt) {
                Ok(s) => s,
                Err(e) => {
                    eprintln!("[db] bỏ qua {} (JSON hỏng: {e})", p.display());
                    bad += 1;
                    continue;
                }
            };
            if s.name.is_empty() {
                s.name = p.file_stem().and_then(|x| x.to_str()).unwrap_or_default().to_string();
            }
            let mtime = e
                .metadata()
                .ok()
                .and_then(|m| m.modified().ok())
                .and_then(|t| t.duration_since(std::time::UNIX_EPOCH).ok())
                .map(|d| d.as_secs() as i64)
                .unwrap_or_else(unix_secs);
            write_player(&tx, &s, mtime)?;
            np += 1;
        }
    }
    let gf: GuildsFile = save::load_json(&gpath);
    write_guilds(&tx, &gf.guilds)?;
    let market: MarketState = save::load_json(&mpath);
    write_market(&tx, &market)?;
    tx.execute(
        "INSERT OR REPLACE INTO meta(key,value) VALUES('migrated_json_at',?1)",
        [unix_secs().to_string()],
    )
    .map_err(err)?;
    tx.commit().map_err(err)?;
    println!(
        "[db] đã chuyển {np} nhân vật ({bad} file lỗi bị bỏ qua), {} bang, {} món chợ, {} khoản tiền chờ",
        gf.guilds.len(),
        market.listings.len(),
        market.earnings.len()
    );
    retire(&pdir);
    retire(&gpath);
    retire(&mpath);
    Ok(())
}
