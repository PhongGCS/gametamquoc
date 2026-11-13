//! E2E nhiệm vụ: một nhân vật đi hết chuỗi Chính sử từ q1 qua World thật (quest_accept → mục tiêu → quest_turnin).
//! Mục tiêu làm bằng đúng đường code game gọi: talk = npc_open, kill = quest_event("kill") (combat.rs gọi y vậy),
//! gather = quest_event("gather"), collect = có vật phẩm trong túi, craft = craft() ở lò rèn, reach / defend / escort =
//! sk_player / sk_escort_step theo tick, choose = quest_choose đáp án đúng. Di chuyển = dịch chuyển tới NPC / điểm.
//! Chạy: `cargo test quest_e2e -- --nocapture` (chuỗi đầy đủ: `QUEST_E2E_MAX=0`).

use crate::data::{Data, QuestDef};
use crate::world::World;
use serde_json::json;
use std::collections::HashMap;

struct Harness {
    w: World,
    eid: u32,
    rx: tokio::sync::mpsc::UnboundedReceiver<String>,
    dir: std::path::PathBuf,
}

impl Harness {
    fn new(data: &'static Data) -> Harness {
        let dir = std::env::temp_dir().join(format!("quest_e2e_{}", std::process::id()));
        let (db, guilds, market) = crate::db::open(dir.to_str().unwrap()).unwrap();
        let (ev_tx, _ev_rx) = tokio::sync::mpsc::unbounded_channel();
        let mut w = World::new(data, db, guilds, market, ev_tx);
        let (tx, rx) = tokio::sync::mpsc::unbounded_channel::<String>();
        let mut s = crate::player::PlayerSave::default();
        s.name = "E2E".into();
        s.cls = "chien".into();
        s.lv = 1;
        s.normalize(data);
        let mi = data.map_idx(&s.map).unwrap_or(0);
        let eid = 1;
        let mut p = crate::player::Player::new(eid, 1, tx, s);
        p.recalc(data);
        p.s.hp = p.st.hp;
        p.ch = w.instance(mi, 0);
        w.players.insert(eid, p);
        Harness { w, eid, rx, dir }
    }

    fn p(&self) -> &crate::player::Player {
        &self.w.players[&self.eid]
    }

    /// Gói server gửi từ lần đọc trước (để báo lỗi kèm toast).
    fn drain(&mut self) -> Vec<String> {
        let mut v = vec![];
        while let Ok(m) = self.rx.try_recv() {
            v.push(m);
        }
        v
    }

    fn toasts(&mut self) -> String {
        self.drain().into_iter().filter(|m| m.contains("\"toast\"")).collect::<Vec<_>>().join(" | ")
    }

    fn goto(&mut self, map: &str, x: f32, y: f32) -> bool {
        let Some(mi) = self.w.data.map_idx(map) else { return false };
        self.w.transfer(self.eid, mi, x, y);
        let p = self.w.players.get_mut(&self.eid).unwrap();
        p.s.x = x;
        p.s.y = y;
        true
    }

    /// Tới NPC `id` (ưu tiên bản đứng trên `prefer`).
    fn goto_npc(&mut self, id: &str, prefer: &str) -> bool {
        let data = self.w.data;
        let n = data.npcs.iter().find(|n| n.id == id && n.map == prefer).or_else(|| data.npcs.iter().find(|n| n.id == id));
        match n {
            Some(n) => self.goto(&n.map.clone(), n.x, n.y + 20.0),
            None => false,
        }
    }

    fn active(&self, qid: &str) -> Option<u32> {
        self.p().s.quests_active.iter().find(|q| q.id == qid).map(|q| q.prog)
    }

    fn tick(&mut self, ms: u64) {
        self.w.now += ms;
        self.w.tick_n += 1;
    }
}

/// Chuỗi Chính sử từ q1 (giống su_ky_loads_2000_and_main_chain_reaches_280).
fn main_chain(d: &Data) -> Vec<&QuestDef> {
    let mut children: HashMap<&str, Vec<&str>> = HashMap::new();
    for id in &d.quest_order {
        if let Some(p) = &d.quests[id].prereq {
            children.entry(p.as_str()).or_default().push(id.as_str());
        }
    }
    let mut out = vec![];
    let mut cur = "q1";
    loop {
        out.push(&d.quests[cur]);
        let nxt = children.get(cur).and_then(|v| v.iter().copied().find(|c| d.quests[*c].qtype == "chinh_su" && !c.starts_with("qd")));
        match nxt {
            Some(c) => cur = c,
            None => break out,
        }
    }
}

/// Làm mục tiêu của `def` (đã nhận). Err = lý do không xong.
fn do_objective(h: &mut Harness, def: &QuestDef) -> Result<(), String> {
    let data = h.w.data;
    let eid = h.eid;
    let q = def.id.as_str();
    match def.kind.as_str() {
        "talk" => {
            if !h.goto_npc(&def.target, &def.map) {
                return Err(format!("không tìm thấy NPC {}", def.target));
            }
            h.w.npc_open(eid, &json!({"npc": def.target}));
        }
        "kill" | "duel" => {
            if !data.monsters.contains_key(&def.target) {
                return Err(format!("quái {} không có", def.target));
            }
            for _ in 0..def.count {
                h.w.quest_event(eid, "kill", &def.target, 1);
            }
        }
        "gather" => {
            for _ in 0..def.count {
                h.w.quest_event(eid, "gather", &def.target, 1);
            }
        }
        "collect" => {
            let p = h.w.players.get_mut(&eid).unwrap();
            let have = crate::items::count(&p.s.bag, &def.target);
            if have < def.count {
                let left = crate::items::add(&mut p.s.bag, data, &def.target, def.count - have, 0);
                if left > 0 {
                    return Err(format!("túi không chứa nổi {} {}", def.count, def.target));
                }
            }
        }
        "craft" => {
            let r = data.recipes.iter().find(|r| r.out == def.target).ok_or(format!("không có công thức {}", def.target))?;
            let forge = data.npcs.iter().find(|n| n.services.iter().any(|s| s == "forge")).ok_or("không có lò rèn")?;
            h.goto(&forge.map.clone(), forge.x, forge.y + 20.0);
            let crafts = def.count.div_ceil(r.qty.max(1));
            let p = h.w.players.get_mut(&eid).unwrap();
            p.s.lv = p.s.lv.max(r.lv);
            p.s.gold += r.gold * crafts as u64;
            for (it, n) in &r.need {
                crate::items::add(&mut p.s.bag, data, it, n * crafts, 0);
            }
            for _ in 0..crafts {
                h.w.craft(eid, &json!({"recipe": r.id}));
            }
        }
        "reach" => {
            let pt = data.sk.points.get(&def.target).ok_or(format!("điểm {} không có", def.target))?;
            h.goto(&pt.map.clone(), pt.x, pt.y);
            h.w.sk_player(eid, 0.2);
        }
        "defend" => {
            let pt = data.sk.points.get(&def.target).ok_or(format!("điểm {} không có", def.target))?;
            h.goto(&pt.map.clone(), pt.x, pt.y);
            // giữ vị trí: 0.2 giây mỗi nhịp, người chơi đứng yên tại điểm (quái đánh vào bỏ qua — god)
            h.w.players.get_mut(&eid).unwrap().god = true;
            for _ in 0..(def.count * 5 + 20) {
                h.tick(200);
                h.w.sk_player(eid, 0.2);
                if h.active(q).map(|p| p >= def.count).unwrap_or(true) {
                    break;
                }
            }
            h.w.players.get_mut(&eid).unwrap().god = false;
        }
        "escort" => {
            let es = data.sk.escorts.get(&def.target).ok_or(format!("hộ tống {} không có", def.target))?;
            h.goto(&es.map.clone(), es.from.0, es.from.1);
            h.w.sk_player(eid, 0.2);
            if h.p().sk.escort.is_none() {
                return Err("không bắt đầu được hộ tống".into());
            }
            // người chơi đi kèm đoàn; quái phục kích dọn ngay (không xét chiến đấu ở đây)
            for _ in 0..20_000 {
                h.tick(50);
                let Some(run) = h.p().sk.escort.as_ref().map(|r| (r.x, r.y)) else { break };
                let p = h.w.players.get_mut(&eid).unwrap();
                p.s.x = run.0;
                p.s.y = run.1;
                let mons: Vec<u32> = p.sk.mons.iter().map(|(m, _)| *m).collect();
                for m in mons {
                    h.w.sk_despawn(m, eid);
                }
                h.w.players.get_mut(&eid).unwrap().sk.mons.clear();
                h.w.sk_escort_step(eid, 0.05);
            }
        }
        "choose" => {
            let c = data.sk.choices.get(&def.target).ok_or(format!("câu hỏi {} không có", def.target))?;
            h.w.quest_choose(eid, &json!({"quest": q, "pick": c.answer}));
        }
        k => return Err(format!("loại {k} chưa hỗ trợ")),
    }
    let p = h.p();
    let prog = h.w.quest_prog(p, q);
    if prog < def.count {
        let t = h.toasts();
        return Err(format!("mục tiêu {}/{} sau khi làm — {t}", prog, def.count));
    }
    Ok(())
}

#[test]
fn quest_e2e_main_chain() {
    let rt = tokio::runtime::Runtime::new().unwrap();
    let _g = rt.enter();
    let data: &'static Data = Box::leak(Box::new(Data::new()));
    let chain = main_chain(data);
    let max: usize = std::env::var("QUEST_E2E_MAX").ok().and_then(|v| v.parse().ok()).unwrap_or(0);
    let chain: Vec<_> = if max > 0 { chain.into_iter().take(max).collect() } else { chain };
    let mut h = Harness::new(data);
    let eid = h.eid;
    let mut errs: Vec<String> = vec![];
    let mut lv_bumps: Vec<String> = vec![];
    // nhiệm vụ đòi cấp cao hơn MAX_LV: người chơi thật không bao giờ nhận được
    let mut over_cap: Vec<String> = vec![];
    let mut kinds: HashMap<String, u32> = HashMap::new();
    for def in &chain {
        let q = def.id.as_str();
        *kinds.entry(def.kind.clone()).or_default() += 1;
        let mut fail = |s: String, errs: &mut Vec<String>| errs.push(format!("{q} [{} {} lv{}] {}: {s}", def.kind, def.target, def.lv, def.name));
        // túi gọn cho mỗi nhiệm vụ (không thử giới hạn túi ở đây)
        h.w.players.get_mut(&eid).unwrap().s.bag.iter_mut().for_each(|s| *s = None);
        h.drain();
        // cấp: phần thưởng EXP của chuỗi có theo kịp cấp yêu cầu không — thiếu thì nâng và ghi lại
        let lv = h.p().s.lv;
        if def.lv > crate::data::MAX_LV {
            over_cap.push(q.to_string());
        }
        if lv < def.lv {
            lv_bumps.push(format!("{q}: cấp {lv} < {}", def.lv));
            let p = h.w.players.get_mut(&eid).unwrap();
            p.s.lv = def.lv;
            p.recalc(data);
        }
        // nhận
        if !h.goto_npc(&def.npc, &def.map) {
            fail(format!("NPC giao {} không có", def.npc), &mut errs);
            break;
        }
        h.w.quest_accept(eid, &json!({"quest": q}));
        if h.active(q).is_none() {
            let t = h.toasts();
            fail(format!("nhận thất bại — {t}"), &mut errs);
            break;
        }
        // làm
        if let Err(e) = do_objective(&mut h, def) {
            fail(e, &mut errs);
            break;
        }
        // trả
        let (gold0, exp0, lv0) = (h.p().s.gold, h.p().s.exp, h.p().s.lv);
        if !h.goto_npc(&def.npc, &def.map) {
            fail("không về được NPC trả".into(), &mut errs);
            break;
        }
        h.drain();
        h.w.quest_turnin(eid, &json!({"quest": q}));
        let p = h.p();
        if p.s.quests_active.iter().any(|a| a.id == q) || !p.s.quests_done.iter().any(|d| d == q) {
            let t = h.toasts();
            fail(format!("trả thất bại — {t}"), &mut errs);
            break;
        }
        if p.s.gold != gold0 + def.gold {
            fail(format!("vàng {} → {} (thưởng {})", gold0, p.s.gold, def.gold), &mut errs);
        }
        if def.exp > 0 && lv0 < crate::data::MAX_LV && p.s.exp == exp0 && p.s.lv == lv0 {
            fail("không nhận EXP".into(), &mut errs);
        }
        for (it, n) in &def.items {
            if crate::items::count(&p.s.bag, it) < *n {
                fail(format!("thiếu thưởng {it} x{n}"), &mut errs);
            }
        }
        if let Some(c) = &def.codex {
            if !p.s.codex.contains(c) {
                fail(format!("không mở trang Sử Ký {c}"), &mut errs);
            }
        }
        if !h.p().sk.mons.is_empty() || h.p().sk.escort.is_some() {
            fail("còn quái riêng / hộ tống sau khi trả".into(), &mut errs);
        }
    }
    let p = h.p();
    let mut ks: Vec<_> = kinds.into_iter().collect();
    ks.sort();
    println!(
        "[quest_e2e] {} / {} nhiệm vụ xong, cấp cuối {}, vàng {}, {} trang Sử Ký; loại: {:?}",
        p.s.quests_done.len(),
        chain.len(),
        p.s.lv,
        p.s.gold,
        p.s.codex.len(),
        ks
    );
    println!("[quest_e2e] {} lần phải nâng cấp (EXP chuỗi không đủ):", lv_bumps.len());
    for b in lv_bumps.iter().take(30) {
        println!("  {b}");
    }
    if !over_cap.is_empty() {
        errs.push(format!(
            "{} nhiệm vụ đòi cấp > MAX_LV {} (không nhận được trong game), đầu tiên: {}",
            over_cap.len(),
            crate::data::MAX_LV,
            over_cap[0]
        ));
    }
    let _ = std::fs::remove_dir_all(&h.dir);
    assert!(errs.is_empty(), "{} lỗi:\n{}", errs.len(), errs.join("\n"));
    assert_eq!(h.p().s.quests_done.len(), chain.len());
}
