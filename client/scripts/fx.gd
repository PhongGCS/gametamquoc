extends Node2D
## Hiệu ứng kỹ năng + số sát thương. VFX dùng màu theo nguyên tố trong Pal (STYLE_GUIDE §6),
## không viền, cộng sáng (additive). Số sát thương vẽ ở lớp `texts` (blend thường, có viền).

## Ảnh VFX tuỳ chọn `fx_<tên>.png` (1 hàng, YEU_CAU_SPRITE §5): có ảnh thì dùng, không có thì vẽ procedural.
const FX_BY_SKILL := {
	"c_basic": "fx_slash", "c_1": "fx_hoanh_tao", "c_2": "fx_dot_kich", "c_3": "fx_thiet_bich", "c_4": "fx_ba_vuong",
	"m_basic": "fx_phu_chu", "m_1": "fx_hoa_ke", "m_2": "fx_loi_kich", "m_3": "fx_hoi_xuan", "m_4": "fx_bat_tran",
	"k_basic": "fx_arrow", "k_1": "fx_lien_tien", "k_2": "fx_tien_vu", "k_3": "fx_ung_nhan", "k_4": "fx_xuyen_van",
	"mon_atk": "fx_slash", "boss_slam": "fx_boss_slam",
}
## Bay từ người dùng tới mục tiêu (ảnh hướng sang phải, game tự xoay).
const FX_PROJ := ["fx_phu_chu", "fx_arrow", "fx_lien_tien", "fx_xuyen_van"]
## Đặt ở thân người (không phải mặt đất); hiệu ứng lặp theo nhân vật.
const FX_BODY := ["fx_thiet_bich", "fx_ung_nhan", "fx_hoi_xuan", "fx_levelup", "fx_hit", "fx_slash", "fx_dot_kich"]
const FX_LOOP := ["fx_thiet_bich", "fx_ung_nhan"]
## Hiệu ứng mặt đất / vùng: trộn alpha thường (cộng sáng trên cỏ làm đỏ / tím ngả vàng trắng — art/vfx/notes.md).
## Còn lại (sét, lên cấp, trúng đòn, hào quang, đạn) giữ cộng sáng.
## Vật thể đặc có viền tối (lao móc, nổ kim phù…): vẽ blend thường ở lớp `texts` (trên nhân vật), không cộng sáng.
## Bộ skill hero v2 (art/vfx2): ảnh vẽ có alpha thật, rồng/thiên thạch/tinh thể có hình khối — cộng sáng làm bạc trắng
## trên cỏ, nên vẽ blend thường ở lớp trên nhân vật như FX_MIX.
const FX_MIX := ["fx_mon_lao_moc", "fx_mon_kim_phu_no", "fx_mon_hoa_thuyen_no",
	"fx_hoanh_tao", "fx_dot_kich", "fx_thiet_bich", "fx_ba_vuong",
	"fx_phu_chu", "fx_hoa_ke", "fx_loi_kich", "fx_hoi_xuan", "fx_bat_tran",
	"fx_arrow", "fx_lien_tien", "fx_tien_vu", "fx_ung_nhan", "fx_xuyen_van",
	"fx_tram_kich_tu", "fx_tram_kich_bay", "fx_tram_kich_no", "fx_thien_tien_tu", "fx_thien_tien_no"]
const FX_NORMAL := ["fx_boss_slam"]
## Chiêu nhiều pha (bộ skill v3): tụ lực tại thân → đạn bay vòng cung (xoay theo hướng bay, có bóng mờ) → nổ tại chân mục tiêu.
## charge_t: giây chờ sau ảnh tụ lực; arc: độ vồng (px); speed: px/giây, kẹp trong [tmin, tmax];
## lead: mũi đạn nằm trước tâm ô bao nhiêu px (vẽ lùi lại để mũi/mõm chạm đúng mục tiêu).
const FX_CHAIN := {
	# Đao Khí (đòn thường hệ Chiến, đánh xa): đạn đao khí của Trảm Kích thu nhỏ, chém trúng tại mục tiêu
	"c_basic": {"charge": "", "charge_t": 0.0, "proj": "fx_tram_kich_bay", "impact": "fx_slash",
		"arc": 0.0, "speed": 1100.0, "tmin": 0.12, "tmax": 0.26, "lead": 26.0, "scale": 0.6},
	"c_2": {"charge": "fx_tram_kich_tu", "charge_t": 0.12, "proj": "fx_tram_kich_bay", "impact": "fx_tram_kich_no",
		"arc": 0.0, "speed": 900.0, "tmin": 0.18, "tmax": 0.36, "lead": 42.0},
	"k_4": {"charge": "fx_thien_tien_tu", "charge_t": 0.35, "proj": "fx_xuyen_van", "impact": "fx_thien_tien_no",
		"arc": 0.0, "speed": 1100.0, "tmin": 0.16, "tmax": 0.3},
}
## Tia trúng đích của đạn hero theo hệ (thay fx_hit màu Chém).
const HIT_EL_BY_CLS := {"muu": "ice", "cung": "jade"}

var world = null
var fx: Array = []
var texts: Node2D
var ground: Node2D  # lớp blend thường cho FX_NORMAL


func _ready() -> void:
	var m := CanvasItemMaterial.new()
	m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	material = m
	ground = Node2D.new()
	ground.draw.connect(_draw_ground)
	add_child(ground)
	ground.use_parent_material = false
	# world.gd chuyển `ground` xuống dưới lớp ysort (dưới nhân vật); khi chạy riêng thì nằm dưới các vệt sáng cộng
	ground.show_behind_parent = true
	texts = Node2D.new()
	texts.z_index = 1
	texts.draw.connect(_draw_texts)
	add_child(texts)
	texts.use_parent_material = false


func _process(delta: float) -> void:
	var keep: Array = []
	for e in fx:
		e.t += delta
		if e.has("follow") and world:
			var fp = world.entity_pos(e.follow)
			if fp != null:
				e.pos = fp + e.get("off", Vector2.ZERO)
		if e.t < e.life:
			keep.append(e)
		elif e.has("then"):
			var nxt: Dictionary = e.then
			if nxt.get("follow_tid", -1) != -1 and world:
				var tp = world.entity_pos(nxt.follow_tid)
				if tp != null:
					nxt.pos = tp
			keep.append(nxt)
	fx = keep
	queue_redraw()
	ground.queue_redraw()
	texts.queue_redraw()


func _pos(id) -> Variant:
	if world == null or id == null:
		return null
	return world.entity_pos(int(id))


# ------------------------------------------------------------------ API

func damage(id: int, v: int, crit: bool, heal: bool, mine: bool) -> void:
	var p = _pos(id)
	if p == null:
		return
	var col := Pal.UI_TEXT
	var sz := 22
	var s := str(v)
	if heal:
		col = Pal.UI_GOOD
		s = "+" + s
	elif mine:
		col = Pal.UI_HP
		s = "-" + s
	if crit and not heal:
		col = Pal.UI_TITLE
		sz = 32
		s += "!"
	fx.append({"type": "text", "pos": p + Vector2(randf_range(-14, 14), -100), "t": 0.0, "life": 0.9, "s": s, "c": col, "sz": sz})


func miss(id: int) -> void:
	var p = _pos(id)
	if p != null:
		fx.append({"type": "text", "pos": p + Vector2(0, -100), "t": 0.0, "life": 0.7, "s": "Né", "c": Pal.UI_TEXT_DIM, "sz": 20})


func level_up(id: int) -> void:
	var p = _pos(id)
	if p != null:
		if not _sheet("fx_levelup", p, 0.0, id):
			fx.append({"type": "pillar", "pos": p, "t": 0.0, "life": 1.4, "el": Pal.FX_BUFF})
		fx.append({"type": "text", "pos": p + Vector2(0, -130), "t": 0.0, "life": 1.6, "s": "LÊN CẤP!", "c": Pal.UI_TITLE, "sz": 30})


## {t:"fx", k:"skill", src, skill, x, y, tid}
func skill(d: Dictionary) -> void:
	var src_id = d.get("src", null)
	if world != null and world.skip_fx_of(src_id):
		return  # chiêu của người chơi khác: tắt hiệu ứng / người đó đang vẽ gọn (world.gd skip_fx_of)
	var sp = _pos(src_id)
	var tid = d.get("tid", null)
	var tp = _pos(tid)
	var at := Vector2(float(d.get("x", 0)), float(d.get("y", 0)))
	if tp != null:
		at = tp
	if sp == null:
		sp = at
	var sid := str(d.get("skill", ""))
	# hiệu ứng chiêu quái (nổ phép vùng, gọi quân, trúng độc…): ảnh fx_mon_* tại chỗ
	if sid == "mon_fx":
		var nm := str(d.get("fx", ""))
		if nm == "fx_mon_set":
			_sheet(nm, at + Vector2(0, -110))
		elif nm == "fx_mon_doc_hit":
			_sheet(nm, at + Vector2(0, -48))
		elif nm != "":
			_sheet(nm, at)
		return
	# quái đánh xa: đạn fx_mon_* bay từ quái tới mục tiêu (ô / số frame / fps đọc từ sprites.json)
	if sid == "mon_atk" and str(d.get("proj", "")) != "":
		var pinfo := SpriteSheets.fx_info(str(d.proj))
		if not pinfo.is_empty():
			var life: float = clamp(sp.distance_to(at) / 700.0, 0.12, 0.5)
			fx.append({"type": "sheetproj", "name": str(d.proj), "info": pinfo, "from": sp + Vector2(0, -50), "to": at + Vector2(0, -40), "t": 0.0,
				"life": life, "tid": int(tid) if tid != null else -1,
				"then": {"type": "spark", "pos": at + Vector2(0, -40), "t": 0.0, "life": 0.22, "el": Pal.FX_PHYS}})
			return
	# chiêu riêng của boss / tinh anh (sét Trương Giác, gió cát Trương Bảo…)
	if sid == "boss_slam" and str(d.get("fx", "")) != "" and str(d.fx) != "fx_boss_slam":
		var nm := str(d.fx)
		if nm == "fx_mon_set":
			# vài tia sét đánh xuống quanh boss trong vùng chiêu
			for i in 5:
				var a := randf() * TAU
				var r := randf_range(40.0, 200.0)
				_sheet(nm, sp + Vector2(cos(a), sin(a)) * r - Vector2(0, 100))
			return
		if _sheet(nm, sp):
			return
	if FX_CHAIN.has(sid) and _chain(FX_CHAIN[sid], sp, at, tid, src_id):
		return
	if _skill_sheet(sid, sp, at, tid, src_id):
		return
	var sd := G.skill_def(sid)
	var kind := str(sd.get("kind", "melee"))
	var cls := str(sd.get("cls", ""))
	var radius := float(sd.get("radius", 100))
	var basic: bool = sd.get("basic", false)
	var is_boss := false
	if world and src_id != null:
		var ev = world.entities.get(int(src_id))
		if ev and ev.kind == "m":
			is_boss = G.monster_def(ev.info.get("mt", "")).get("boss", false)
	if sd.is_empty():
		# đòn của quái
		if is_boss and str(d.get("skill", "")).contains("slam"):
			_ring(sp, 220, Pal.FX_EARTH, 0.6, true)
		else:
			_slash(sp, at, Pal.FX_PHYS)
		return
	var tid_i := int(tid) if tid != null else -1
	match kind:
		"melee":
			_slash(sp, at, Pal.FX_PHYS)
		"single":
			if cls == "muu" and not basic:
				fx.append({"type": "bolt", "pos": at, "t": 0.0, "life": 0.4, "el": Pal.FX_ICE, "seed": randi()})
				_hit(at, Pal.FX_ICE)
			elif cls == "muu":
				_proj(sp, at, Pal.FX_ICE, "talisman", tid_i, 1)
			elif cls == "cung":
				var big := float(sd.get("mult", 1.0)) >= 3.0
				_proj(sp, at, Pal.FX_JADE, "arrow_big" if big else "arrow", tid_i, 1 if basic or big else 3)
			else:
				_proj(sp, at, Pal.FX_PHYS, "arrow", tid_i, 1)
		"aoe_self":
			if radius >= 160:
				_ring(sp, radius, Pal.FX_FIRE, 0.6, true)
			else:
				_ring(sp, radius, Pal.FX_FIRE, 0.45, false)
				fx.append({"type": "whirl", "pos": sp, "t": 0.0, "life": 0.4, "r": radius, "el": Pal.FX_FIRE})
		"aoe_target":
			if cls == "cung":
				fx.append({"type": "rain", "pos": at, "t": 0.0, "life": 0.8, "r": radius, "el": Pal.FX_JADE, "seed": randi()})
			elif radius >= 180:
				fx.append({"type": "bagua", "pos": at, "t": 0.0, "life": 1.2, "r": radius, "el": Pal.FX_ICE})
			else:
				fx.append({"type": "fire", "pos": at, "t": 0.0, "life": 1.0, "r": radius, "el": Pal.FX_ICE, "seed": randi()})
		"buff":
			fx.append({"type": "aura", "id": int(src_id) if src_id != null else -1, "pos": sp, "t": 0.0, "life": 1.2,
				"el": Pal.FX_FIRE if cls == "chien" else Pal.FX_JADE})
		"heal":
			fx.append({"type": "leaves", "id": int(src_id) if src_id != null else -1, "pos": sp, "t": 0.0, "life": 1.1, "el": Pal.FX_ICE, "seed": randi()})
		"dash":
			fx.append({"type": "trail", "pos": sp, "to": at, "t": 0.0, "life": 0.35, "el": Pal.FX_FIRE})
			_hit(at, Pal.FX_FIRE)
		_:
			_slash(sp, at, Pal.FX_PHYS)


func _slash(from: Vector2, to: Vector2, el: Array) -> void:
	var dirv := (to - from)
	var ang := dirv.angle() if dirv.length() > 1 else 0.0
	var p: Vector2 = from + Vector2.from_angle(ang) * min(dirv.length(), 46.0) + Vector2(0, -40)
	fx.append({"type": "slash", "pos": p, "ang": ang, "t": 0.0, "life": 0.25, "el": el})


func _hit(p: Vector2, el: Array) -> void:
	if _sheet("fx_hit", p, 0.0):
		return
	fx.append({"type": "spark", "pos": p + Vector2(0, -40), "t": 0.0, "life": 0.25, "el": el})


func _ring(p: Vector2, r: float, el: Array, life: float, cracks: bool) -> void:
	fx.append({"type": "ring", "pos": p, "t": 0.0, "life": life, "r": r, "el": el, "cracks": cracks, "seed": randi()})


func _proj(from: Vector2, to: Vector2, el: Array, style: String, tid: int, count: int) -> void:
	var dist := from.distance_to(to)
	var life: float = clamp(dist / 900.0, 0.08, 0.4)
	for i in count:
		var e := {"type": "proj", "from": from + Vector2(0, -50), "to": to + Vector2(0, -40), "t": -0.07 * i, "life": life,
			"el": el, "style": style, "tid": tid}
		e["then"] = {"type": "spark", "pos": to + Vector2(0, -40), "t": 0.0, "life": 0.22, "el": el}
		fx.append(e)


## Chiêu nhiều pha (xem FX_CHAIN). Trả false nếu thiếu ảnh đạn → rơi về cách vẽ thường.
func _chain(cfg: Dictionary, sp: Vector2, at: Vector2, tid, src_id) -> bool:
	var info := SpriteSheets.fx_info(str(cfg.proj))
	if info.is_empty():
		return false
	var delay := 0.0
	if _sheet(str(cfg.charge), sp, 0.0, src_id):
		fx[-1]["off"] = Vector2(0, -48)
		fx[-1]["pos"] = sp + Vector2(0, -48)
		delay = float(cfg.charge_t)
	var from := sp + Vector2(0, -50)
	var to := at + Vector2(0, -30)
	var life: float = clamp(from.distance_to(to) / float(cfg.speed), float(cfg.tmin), float(cfg.tmax))
	var tid_i := int(tid) if tid != null else -1
	var e := {"type": "arcproj", "name": str(cfg.proj), "info": info, "from": from, "to": to, "t": -delay, "life": life,
		"arc": float(cfg.arc), "lead": float(cfg.get("lead", 0.0)), "tid": tid_i, "scale": float(cfg.get("scale", 1.0))}
	var imp := SpriteSheets.fx_info(str(cfg.impact))
	if not imp.is_empty():
		e["then"] = {"type": "sheet", "name": str(cfg.impact), "info": imp, "pos": at, "t": 0.0, "ang": 0.0, "loop": false,
			"life": float(imp.frames) / float(imp.fps), "follow_tid": tid_i}
	else:
		e["then"] = {"type": "spark", "pos": at + Vector2(0, -40), "t": 0.0, "life": 0.25, "el": Pal.FX_FIRE}
	fx.append(e)
	return true


## Vị trí + góc của đạn vòng cung tại tiến độ k (0..1): nhanh dần khi bổ xuống.
func _arc_at(e: Dictionary, k: float) -> Array:
	var kk := k * k * (1.6 - 0.6 * k)  # chậm lúc vút lên, nhanh lúc bổ xuống; kk(1) = 1
	var p: Vector2 = (e.from as Vector2).lerp(e.to, kk) + Vector2(0, -float(e.arc) * 4.0 * kk * (1.0 - kk))
	var k2: float = min(1.0, k + 0.03)
	var kk2 := k2 * k2 * (1.6 - 0.6 * k2)
	var p2: Vector2 = (e.from as Vector2).lerp(e.to, kk2) + Vector2(0, -float(e.arc) * 4.0 * kk2 * (1.0 - kk2))
	var d := p2 - p
	var ang: float = d.angle() if d.length() > 0.01 else ((e.to as Vector2) - (e.from as Vector2)).angle()
	return [p - Vector2.from_angle(ang) * float(e.get("lead", 0.0)), ang]


func _cls_el(cls: String) -> Array:
	match HIT_EL_BY_CLS.get(cls, ""):
		"ice":
			return Pal.FX_ICE
		"jade":
			return Pal.FX_JADE
	return []


# ------------------------------------------------------------------ VFX bằng ảnh (fx_<tên>.png)

## Thêm 1 hiệu ứng ảnh tại `p` (chân); trả false nếu không có ảnh.
func _sheet(name: String, p: Vector2, ang := 0.0, follow = null, life := -1.0) -> bool:
	var info := SpriteSheets.fx_info(name)
	if info.is_empty():
		return false
	var off := Vector2(0, -48) if name in FX_BODY else Vector2.ZERO
	var loop: bool = name in FX_LOOP
	var e := {"type": "sheet", "name": name, "info": info, "pos": p + off, "off": off, "ang": ang, "t": 0.0, "loop": loop,
		"life": life if life > 0 else (1.2 if loop else float(info.frames) / float(info.fps))}
	if follow != null and int(follow) >= 0:
		e["follow"] = int(follow)
	fx.append(e)
	return true


## Kỹ năng có ảnh riêng → dùng ảnh (đạn bay hoặc hiệu ứng tại chỗ). Trả false để rơi về procedural.
func _skill_sheet(sid: String, sp: Vector2, at: Vector2, tid, src_id) -> bool:
	var name: String = FX_BY_SKILL.get(sid, "")
	if name == "":
		return false
	var info := SpriteSheets.fx_info(name)
	if info.is_empty():
		return false
	var sd := G.skill_def(sid)
	if name in FX_PROJ:
		var dist := sp.distance_to(at)
		var life: float = clamp(dist / 900.0, 0.08, 0.4)
		# fx_lien_tien đã vẽ sẵn 3 mũi tên → 1 viên
		for i in 1:
			var e := {"type": "sheetproj", "name": name, "info": info, "from": sp + Vector2(0, -50), "to": at + Vector2(0, -40),
				"t": -0.07 * i, "life": life, "tid": int(tid) if tid != null else -1}
			var hit := SpriteSheets.fx_info("fx_hit")
			var cls_el: Array = _cls_el(str(sd.get("cls", "")))
			if not cls_el.is_empty():
				e["then"] = {"type": "spark", "pos": at + Vector2(0, -40), "t": 0.0, "life": 0.25, "el": cls_el}
			elif not hit.is_empty():
				e["then"] = {"type": "sheet", "info": hit, "pos": at + Vector2(0, -48), "t": 0.0, "life": float(hit.frames) / float(hit.fps), "ang": 0.0, "loop": false}
			else:
				var el: Array = Pal.FX_WIND if str(sd.get("cls", "")) == "cung" else Pal.FX_BUFF
				e["then"] = {"type": "spark", "pos": at + Vector2(0, -40), "t": 0.0, "life": 0.22, "el": el}
			fx.append(e)
		return true
	var kind := str(sd.get("kind", "melee"))
	match kind:
		"dash":
			# Đột Kích: ảnh hướng sang phải (+x), xoay theo hướng lướt người dùng → mục tiêu
			var dd := at - sp
			_sheet(name, at, dd.angle() if dd.length() > 1 else 0.0)
		"aoe_target", "single":
			_sheet(name, at, 0.0)
		"buff", "heal":
			_sheet(name, sp, 0.0, src_id)
		"melee":
			var dirv := at - sp
			_sheet(name, sp + dirv.limit_length(46.0), dirv.angle() if dirv.length() > 1 else 0.0)
		_:
			if sid == "mon_atk":
				var dv := at - sp
				_sheet(name, sp + dv.limit_length(46.0), dv.angle() if dv.length() > 1 else 0.0)
			else:
				_sheet(name, sp, 0.0)  # aoe_self, boss_slam
	return true


# ------------------------------------------------------------------ vẽ VFX (additive)

func _draw() -> void:
	for e in fx:
		if e.t < 0:
			continue
		var k: float = clamp(e.t / e.life, 0.0, 1.0)
		var el: Array = e.get("el", Pal.FX_PHYS)
		var core: Color = el[0]
		var main: Color = el[1]
		var edge: Color = el[2]
		var fade := 1.0 - k
		match e.type:
			"sheet":
				if e.get("name", "") in FX_NORMAL or e.get("name", "") in FX_MIX:
					continue
				SpriteSheets.draw_fx(self, e.info, e.pos, k, e.get("ang", 0.0), Color(1, 1, 1, 1.0 if not e.loop else min(1.0, fade * 3.0)), e.loop, e.t)
			"sheetproj":
				if e.get("name", "") in FX_MIX:
					continue
				var pp: Vector2 = e.from.lerp(e.to, k)
				SpriteSheets.draw_fx(self, e.info, pp, 0.0, (e.to - e.from).angle(), Color.WHITE, true, e.t)
			"slash":
				var r := 44.0 + 16 * k
				var a0: float = e.ang - 1.3
				var a1: float = e.ang + 1.3 * (2 * k - 1)
				draw_arc(e.pos, r, a0, max(a0 + 0.1, a1), 18, Color(edge, fade), 12)
				draw_arc(e.pos, r, a0, max(a0 + 0.1, a1), 18, Color(main, fade), 7)
				draw_arc(e.pos, r, a0, max(a0 + 0.1, a1), 18, Color(core, fade), 3)
			"spark":
				for i in 6:
					var d := Vector2.from_angle(i * TAU / 6 + 0.3) * (8 + 26 * k)
					draw_line(e.pos + d * 0.4, e.pos + d, Color(main, fade), 3)
				draw_circle(e.pos, 10 * fade, Color(core, fade))
			"ring":
				var rr: float = e.r * (0.2 + 0.8 * k)
				draw_arc(e.pos, rr, 0, TAU, 48, Color(edge, fade * 0.8), 14)
				draw_arc(e.pos, rr, 0, TAU, 48, Color(main, fade), 7)
				draw_circle(e.pos, rr * 0.9, Color(main, 0.12 * fade))
				if e.cracks:
					var rng := RandomNumberGenerator.new()
					rng.seed = e.seed
					for i in 10:
						var ang := rng.randf() * TAU
						var p := e.pos as Vector2
						for j in 3:
							var q: Vector2 = p + Vector2.from_angle(ang + rng.randf_range(-0.5, 0.5)) * rr * 0.3
							draw_line(p, q, Color(core, fade), 3)
							p = q
			"whirl":
				for i in 3:
					var a := k * TAU * 1.5 + i * TAU / 3
					draw_arc(e.pos + Vector2(0, -30), e.r * 0.7, a, a + 1.2, 12, Color(main, fade), 8)
			"proj":
				var p2: Vector2 = e.from.lerp(e.to, k)
				var dir: Vector2 = (e.to - e.from).normalized()
				match e.style:
					"talisman":
						var n := dir.orthogonal()
						var pts := PackedVector2Array([p2 + dir * 10 + n * 6, p2 + dir * 10 - n * 6, p2 - dir * 10 - n * 6, p2 - dir * 10 + n * 6])
						draw_colored_polygon(pts, main)
						draw_circle(p2, 4, core)
						draw_line(p2 - dir * 10, p2 - dir * 30, Color(edge, 0.6), 4)
					"arrow_big":
						draw_line(p2 - dir * 60, p2, Color(edge, 0.7), 12)
						draw_line(p2 - dir * 50, p2, main, 6)
						draw_line(p2 - dir * 30, p2 + dir * 8, core, 3)
					_:
						draw_line(p2 - dir * 30, p2, Color(edge, 0.6), 5)
						draw_line(p2 - dir * 22, p2 + dir * 6, core, 2.5)
			"bolt":
				var rng2 := RandomNumberGenerator.new()
				rng2.seed = e.seed
				var top: Vector2 = e.pos + Vector2(0, -300)
				var pts2 := PackedVector2Array([top])
				for i in 8:
					pts2.append(top.lerp(e.pos, (i + 1) / 8.0) + Vector2(rng2.randf_range(-18, 18), 0))
				var flick := fade * (0.6 + 0.4 * sin(e.t * 60))
				draw_polyline(pts2, Color(edge, flick), 12)
				draw_polyline(pts2, Color(main, flick), 6)
				draw_polyline(pts2, Color(core, flick), 2.5)
				draw_circle(e.pos, 34 * fade, Color(main, 0.35 * fade))
			"fire":
				var rng3 := RandomNumberGenerator.new()
				rng3.seed = e.seed
				var grow: float = min(1.0, k * 4)
				draw_circle(e.pos, e.r * grow, Color(edge, 0.25 * fade))
				for i in 16:
					var off: Vector2 = Vector2(rng3.randf_range(-1, 1), rng3.randf_range(-0.6, 0.6)) * e.r * 0.8 * grow
					var h := (30 + rng3.randf() * 40) * fade * (0.7 + 0.3 * sin(e.t * 20 + i))
					var b: Vector2 = e.pos + off
					if h < 2.0:
						continue
					draw_colored_polygon(PackedVector2Array([b + Vector2(-10, 0), b + Vector2(10, 0), b + Vector2(0, -h)]), Color(main, fade))
					draw_colored_polygon(PackedVector2Array([b + Vector2(-4, 0), b + Vector2(4, 0), b + Vector2(0, -h * 0.5)]), Color(core, fade))
			"bagua":
				var rot: float = e.t * 1.5
				var a2: float = fade if k > 0.7 else min(1.0, k * 5)
				draw_arc(e.pos, e.r, 0, TAU, 64, Color(main, a2), 6)
				draw_arc(e.pos, e.r * 0.62, 0, TAU, 48, Color(edge, a2), 4)
				draw_circle(e.pos, e.r, Color(main, 0.1 * a2))
				for i in 8:
					var ang2: float = rot + i * TAU / 8
					var c2: Vector2 = e.pos + Vector2.from_angle(ang2) * e.r * 0.81
					var tn := Vector2.from_angle(ang2).orthogonal()
					for j in 3:
						var o := Vector2.from_angle(ang2) * (j - 1) * 9
						draw_line(c2 + o - tn * 14, c2 + o + tn * 14, Color(core, a2), 4)
				draw_circle(e.pos, 18, Color(core, a2 * 0.8))
			"rain":
				var rng4 := RandomNumberGenerator.new()
				rng4.seed = e.seed
				draw_circle(e.pos, e.r, Color(edge, 0.15 * fade))
				for i in 22:
					var off2: Vector2 = Vector2(rng4.randf_range(-1, 1), rng4.randf_range(-0.6, 0.6)) * e.r
					var delay := rng4.randf() * 0.5
					var kk: float = clamp((e.t - delay) / 0.25, 0.0, 1.0)
					if kk <= 0:
						continue
					var land: Vector2 = e.pos + off2
					var p3 := land + Vector2(-60, -220) * (1 - kk)
					draw_line(p3, p3 + Vector2(-10, -36), Color(main, fade), 3)
					draw_line(p3, p3 + Vector2(-4, -14), Color(core, fade), 2)
			"aura":
				var c3 = _pos(e.id)
				var pc: Vector2 = c3 if c3 != null else e.pos
				var a3 := fade
				draw_arc(pc + Vector2(0, -48), 46 + sin(e.t * 12) * 3, 0, TAU, 32, Color(main, a3), 6)
				draw_circle(pc + Vector2(0, -48), 46, Color(main, 0.12 * a3))
				for i in 6:
					var ang3: float = e.t * 3 + i * TAU / 6
					draw_circle(pc + Vector2(cos(ang3) * 40, -48 + sin(ang3) * 16), 4, Color(core, a3))
			"leaves":
				var c4 = _pos(e.id)
				var pc2: Vector2 = c4 if c4 != null else e.pos
				var rng5 := RandomNumberGenerator.new()
				rng5.seed = e.seed
				draw_circle(pc2 + Vector2(0, -40), 50, Color(main, 0.15 * fade))
				for i in 12:
					var x := rng5.randf_range(-36, 36)
					var spd := rng5.randf_range(60, 120)
					var p4 := pc2 + Vector2(x + sin(e.t * 6 + i) * 6, -10 - e.t * spd)
					draw_colored_polygon(PackedVector2Array([p4 + Vector2(-5, 0), p4 + Vector2(0, -8), p4 + Vector2(5, 0), p4 + Vector2(0, 5)]), Color(main, fade))
					draw_circle(p4, 1.5, Color(core, fade))
			"trail":
				draw_line(e.pos + Vector2(0, -30), e.to + Vector2(0, -30), Color(edge, fade * 0.6), 22)
				draw_line(e.pos + Vector2(0, -30), e.to + Vector2(0, -30), Color(main, fade), 10)
			"pillar":
				var a4 := fade if k > 0.5 else 1.0
				var hgt: float = 260.0 * min(1.0, k * 3)
				draw_rect(Rect2(e.pos.x - 34, e.pos.y - hgt, 68, hgt), Color(edge, 0.3 * a4))
				draw_rect(Rect2(e.pos.x - 20, e.pos.y - hgt, 40, hgt), Color(main, 0.5 * a4))
				draw_rect(Rect2(e.pos.x - 7, e.pos.y - hgt, 14, hgt), Color(core, 0.8 * a4))
				draw_arc(e.pos, 40 + 60 * k, 0, TAU, 32, Color(main, a4), 4)


## Hiệu ứng ảnh mặt đất, blend thường.
## Vòng báo trước phép vùng của quái: tâm (x,y), bán kính r, nổ sau ms.
func warn(at: Vector2, r: float, ms: float) -> void:
	fx.append({"type": "warn", "pos": at, "r": r, "t": 0.0, "life": maxf(0.2, ms / 1000.0)})


func _draw_ground() -> void:
	for e in fx:
		if e.type == "warn" and e.t >= 0:
			var k: float = clamp(e.t / e.life, 0.0, 1.0)
			var c := Color(Pal.FX_FIRE[1], 0.22 + 0.18 * k)
			ground.draw_set_transform(e.pos, 0.0, Vector2(1.0, 0.6))
			ground.draw_circle(Vector2.ZERO, e.r * k, c)
			ground.draw_arc(Vector2.ZERO, e.r, 0, TAU, 48, Color(Pal.FX_FIRE[2], 0.9), 4.0)
			ground.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		if e.t < 0 or e.type != "sheet" or not (e.get("name", "") in FX_NORMAL):
			continue
		var k: float = clamp(e.t / e.life, 0.0, 1.0)
		SpriteSheets.draw_fx(ground, e.info, e.pos, k, e.get("ang", 0.0), Color(1, 1, 1, 1.0 if not e.loop else min(1.0, (1.0 - k) * 3.0)), e.loop, e.t)


func _draw_texts() -> void:
	for e in fx:
		if e.type == "arcproj" and e.t >= 0:
			var ka: float = clamp(e.t / e.life, 0.0, 1.0)
			var grow: float = lerp(0.6, 1.0, min(1.0, ka / 0.15)) * float(e.get("scale", 1.0))
			# 2 bóng mờ phía sau cho chuyển động mượt
			for g in [[0.12, 0.22], [0.06, 0.45]]:
				if ka - g[0] > 0.0:
					var pg: Array = _arc_at(e, ka - g[0])
					SpriteSheets.draw_fx(texts, e.info, pg[0], 0.0, pg[1], Color(1, 1, 1, g[1]), true, maxf(0.0, e.t - g[0] * e.life), grow)
			var pa: Array = _arc_at(e, ka)
			SpriteSheets.draw_fx(texts, e.info, pa[0], 0.0, pa[1], Color.WHITE, true, e.t, grow)
			continue
		if e.t >= 0 and e.get("name", "") in FX_MIX and (e.type == "sheet" or e.type == "sheetproj"):
			var km: float = clamp(e.t / e.life, 0.0, 1.0)
			if e.type == "sheet":
				SpriteSheets.draw_fx(texts, e.info, e.pos, km, e.get("ang", 0.0), Color(1, 1, 1, 1.0 if not e.loop else min(1.0, (1.0 - km) * 3.0)), e.loop, e.t)
			else:
				SpriteSheets.draw_fx(texts, e.info, e.from.lerp(e.to, km), 0.0, (e.to - e.from).angle(), Color.WHITE, true, e.t)
			continue
		if e.type != "text" or e.t < 0:
			continue
		var k: float = clamp(e.t / e.life, 0.0, 1.0)
		var pop: float = 1.0 + 0.4 * max(0.0, 1.0 - k * 6)
		var p: Vector2 = e.pos + Vector2(0, -50 * k)
		var a := 1.0 if k < 0.6 else (1.0 - k) / 0.4
		var sz := int(e.sz * pop)
		var w := 200.0
		texts.draw_string_outline(G.font, p - Vector2(w / 2, 0), e.s, HORIZONTAL_ALIGNMENT_CENTER, w, sz, 5, Color(Pal.OUTLINE, a))
		texts.draw_string(G.font, p - Vector2(w / 2, 0), e.s, HORIZONTAL_ALIGNMENT_CENTER, w, sz, Color(e.c, a))
