class_name SpriteSheets
extends RefCounted
## Tra sprite sheet thật trong res://assets/sprites (xem docs/YEU_CAU_SPRITE.md).
## Không có file → trả null, entity_view / fx tự vẽ placeholder.
##
## Manifest tuỳ chọn res://assets/sprites/sprites.json ghi đè bố cục từng sheet (xem client/README.md):
## { "<code>" | "<tiền tố>*": { "rows": {"idle": [hàng, số frame], ...}, "cell": [w, h], "fps": 10 | {"atk": 12},
##   "pivot": [x, y], "saddle": [x, y], "hip": [x, y], "size": chiều cao hiển thị (px thế giới), "frames": n } }

const DIR := "res://assets/sprites/"
const MANIFEST := "res://assets/sprites/sprites.json"
## preload thay vì class_name Assets: tools/trim_sheets.gd, tools/export_assets.gd nạp file này khi chưa có bảng class_name
const _AS := preload("res://scripts/assets.gd")

## Bố cục mặc định: tên animation -> [hàng, số frame]
const HERO_ROWS := {"idle": [0, 4], "walk": [1, 6], "atk": [2, 6], "cast": [3, 6], "hurt": [4, 2],
	"dead": [5, 6], "gather": [6, 4], "ride_idle": [7, 4], "ride_walk": [8, 6]}
const MON_ROWS := {"idle": [0, 4], "walk": [1, 6], "atk": [2, 6], "hurt": [3, 2], "dead": [4, 6]}
const BOSS_ROWS := {"idle": [0, 4], "walk": [1, 6], "atk": [2, 6], "hurt": [3, 2], "dead": [4, 6], "skill": [5, 8]}
const NPC_ROWS := {"idle": [0, 4], "talk": [1, 4]}
const MOUNT_ROWS := {"idle": [0, 4], "walk": [1, 6]}

## Ô 128: hông người cưỡi trong hàng ride_* (YEU_CAU_SPRITE §1 / ghi chú đợt 1) và điểm yên ngựa mặc định (ô 160×128).
const HERO_HIP := Vector2(64, 106)
const MOUNT_SADDLE := Vector2(80, 50)

## VFX 1 hàng: mặc định ô vuông = chiều cao ảnh; vài hiệu ứng có ô khác (YEU_CAU_SPRITE §5).
const FX_CELL_W := {"fx_arrow": 64}  # fx_loi_kich v2 có cell trong sprites.json

static var _cache: Dictionary = {}
static var _manifest = null
## Bộ đệm có hạn: code -> lúc tra gần nhất (ms, theo _now do world.gd gọi tick() mỗi frame). Ảnh không được tra quá
## EVICT_MS (nhân vật / quái ngoài màn hình không vẽ nên không tra) thì bỏ khỏi cache → không node nào giữ là giải phóng.
const EVICT_MS := 90000
const SWEEP_MS := 10000
static var _used: Dictionary = {}
static var _now := 0
static var _last_sweep := 0


## `lazy` (bản web, ảnh ngoài pck): trả texture giữ chỗ nhưng CHƯA tải — nơi gọi tự Assets.need() khi cần hiện
## (deco_view: nhà cửa / cây cối, world.gd tải theo camera). Lần tra không lazy sau đó tự bắt đầu tải.
static func tex(code: String, lazy := false) -> Texture2D:
	if _cache.has(code):
		var c: Texture2D = _cache[code]
		if c != null:
			_used[code] = _now
			if not lazy:
				_AS.need(c)
		return c
	var path := DIR + code + ".png"
	var t: Texture2D = null
	if _AS.has(path):
		t = _AS.texture(path, lazy)  # bản web: ảnh nằm ngoài pck → texture giữ chỗ, tải xong tự hiện (scripts/assets.gd)
	elif ResourceLoader.exists(path):
		t = load(path) as Texture2D
	_cache[code] = t
	if t != null:
		_used[code] = _now
	return t


## Đánh dấu đang dùng (GearDraw giữ texture trong plan, không tra lại qua tex() mỗi frame).
static func touch(code: String) -> void:
	if _cache.get(code) != null:
		_used[code] = _now


## Gọi mỗi frame khi đang trong game (world.gd): cập nhật đồng hồ, mỗi SWEEP_MS quét bỏ ảnh lâu không dùng.
static func tick() -> void:
	_now = Time.get_ticks_msec()
	if _now - _last_sweep < SWEEP_MS:
		return
	_last_sweep = _now
	var old: Array = []
	for code in _used:
		if _now - int(_used[code]) > EVICT_MS:
			old.append(code)
	for code in old:
		_used.erase(code)
		_cache.erase(code)  # tra lại sau → load() nạp lại (vẫn còn node giữ thì ResourceLoader trả đúng bản đó)
	if not old.is_empty():
		_trim_tex.clear()


## Bỏ tham chiếu mọi texture đã nạp (world.gd gọi khi đổi bản đồ, sau khi xoá node bản đồ cũ): texture không còn node
## nào dùng được giải phóng khỏi RAM / GPU; cái còn dùng (HUD, nhân vật mình) vẫn sống, tex() nạp lại trả đúng bản đó.
## Không xoá thì cache giữ mọi ảnh từng thấy suốt phiên chơi (quái / NPC / boss / nhà cửa của mọi map đã qua, ảnh không
## nén) → điện thoại hết bộ nhớ, trình duyệt giết tab rồi tải lại trang khi qua cổng.
static func clear_cache() -> void:
	_cache.clear()
	_used.clear()
	_trim_tex.clear()


static func manifest() -> Dictionary:
	if _manifest == null:
		_manifest = {}
		if FileAccess.file_exists(MANIFEST):
			var j = JSON.parse_string(FileAccess.get_file_as_string(MANIFEST))
			if j is Dictionary:
				_manifest = j
	return _manifest


static var _meta_cache: Dictionary = {}
static var _star_keys = null


## Mục manifest cho `code`: khớp đúng tên trước, rồi khoá dạng "tiền_tố*" dài nhất.
## Cache theo code (cả khi không khớp): manifest ~2300 khoá, tra trượt mà quét hết thì ~0,4 ms/lần; vẽ mỗi frame
## gọi 4–6 lần / nhân vật / quái (cell_size, world_scale, pivot, anim_fps…) → 30 con trên màn ≈ 75 ms/frame.
static func meta(code: String) -> Dictionary:
	var hit = _meta_cache.get(code)
	if hit != null:
		return hit
	var m := manifest()
	var out := {}
	if m.has(code) and m[code] is Dictionary:
		out = m[code]
	else:
		if _star_keys == null:
			_star_keys = []
			for k in m:
				var ks := str(k)
				if ks.ends_with("*") and m[k] is Dictionary:
					_star_keys.append(ks)
			_star_keys.sort_custom(func(a, b): return a.length() > b.length())  # tiền tố dài nhất trước
		for ks in _star_keys:
			if code.begins_with(ks.left(-1)):
				out = m[ks]
				break
	_meta_cache[code] = out
	return out


static func _v2(a, fallback: Vector2) -> Vector2:
	if a is Array and a.size() >= 2:
		return Vector2(float(a[0]), float(a[1]))
	return fallback


static func rows_for(code: String) -> Dictionary:
	var mt := meta(code)
	if mt.get("rows") is Dictionary:
		return mt.rows
	if code.begins_with("hero_"):
		return HERO_ROWS
	if code.begins_with("npc_"):
		return NPC_ROWS
	if code.begins_with("mount_"):
		return MOUNT_ROWS
	if code.begins_with("boss_"):
		return BOSS_ROWS
	return MON_ROWS


## Kích thước ô (px ảnh) của sheet.
static func cell_size(code: String, tx: Texture2D) -> Vector2:
	var tr := _trim_data(tx)
	if not tr.is_empty():  # sheet đã cắt viền: ô gốc ghi trong trim.json (ảnh giờ là bản xếp gọn, khác kích thước)
		return Vector2(tr.decode_u16(4), tr.decode_u16(6))
	var mt := meta(code)
	if mt.has("cell"):
		return _v2(mt.cell, Vector2(128, 128))
	var rows := rows_for(code)
	var row_count := 0
	for k in rows:
		row_count = max(row_count, int(rows[k][0]) + 1)
	var ch: float = float(tx.get_height()) / maxi(1, row_count)
	return Vector2(ch * (1.25 if code.begins_with("mount_") else 1.0), ch)


## Hệ số ảnh → thế giới: ô 128 (boss 256) = 1 px/px; bản @2x tự thu nhỏ. Manifest "size" = chiều cao hiển thị.
static func world_scale(code: String, cell: Vector2) -> float:
	var mt := meta(code)
	if mt.has("size"):
		return float(mt.size) / cell.y
	return (256.0 if code.begins_with("boss_") else 128.0) / cell.y


static func pivot(code: String, cell: Vector2) -> Vector2:
	return _v2(meta(code).get("pivot"), Vector2(cell.x / 2, cell.y - 8))


## Điểm yên ngựa so với gốc chân ngựa (đơn vị thế giới, chưa lật).
static func saddle_offset(mount_code: String) -> Vector2:
	var tx := tex(mount_code + "_side")
	if tx == null:
		tx = tex(mount_code + "_down")
	var cell := Vector2(160, 128) if tx == null else cell_size(mount_code, tx)
	var sc := 1.0 if tx == null else world_scale(mount_code, cell)
	var s := _v2(meta(mount_code).get("saddle"), MOUNT_SADDLE * (cell.y / 128.0))
	return (s - pivot(mount_code, cell)) * sc


## Hông người cưỡi so với gốc chân (đơn vị thế giới).
static func hip_offset(hero_code: String) -> Vector2:
	var tx := tex(hero_code + "_down")
	var cell := Vector2(128, 128) if tx == null else cell_size(hero_code, tx)
	var sc := 1.0 if tx == null else world_scale(hero_code, cell)
	var h := _v2(meta(hero_code).get("hip"), HERO_HIP * (cell.y / 128.0))
	return (h - pivot(hero_code, cell)) * sc


static func anim_fps(code: String, anim: String, fallback: float) -> float:
	var f = meta(code).get("fps", null)
	if f is Dictionary:
		return float(f.get(anim, fallback))
	if f is float or f is int:
		return float(f)
	return fallback


## Vẽ 1 frame lên `ci` tại gốc (chân), lật ngang nếu flip. Trả false nếu không có sprite.
static func draw_frame(ci: CanvasItem, code: String, dir: String, anim: String, t: float, flip: bool,
		loop := true, fps := 10.0, modulate := Color.WHITE, offset := Vector2.ZERO, mul := 1.0) -> bool:
	var tx := tex("%s_%s" % [code, dir])
	if tx == null and dir != "down":
		tx = tex("%s_down" % code)
	if tx == null:
		return false
	var rows := rows_for(code)
	var spec = rows.get(anim, rows.get("idle", [0, 1]))
	var row := int(spec[0])
	var frames: int = max(1, int(spec[1]))
	var cell := cell_size(code, tx)
	var f := int(t * anim_fps(code, anim, fps))
	f = (f % frames) if loop else min(f, frames - 1)
	var src := Rect2(f * cell.x, row * cell.y, cell.x, cell.y)
	var scale := world_scale(code, cell) * mul
	var pv := pivot(code, cell)
	ci.draw_set_transform(offset, 0.0, Vector2(-scale if flip else scale, scale))
	draw_cell(ci, tx, Rect2(-pv, cell), src, modulate)
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	return true


# ------------------------------------------------------------------ sheet cắt viền (tools/trim_sheets.gd)
## Lúc build bản web, tools/trim_sheets.gd cắt phần trong suốt quanh hình ở từng ô của sheet nhân vật / quái / NPC /
## boss / ngựa (lớp đồ v2 chỉ ~5% điểm ảnh có hình) rồi xếp gọn các mảnh vào ảnh nhỏ cùng tên; trim.json ghi mỗi sheet
## (base64, u16 little-endian): [rộng ảnh, cao ảnh, rộng ô gốc, cao ô gốc, số cột, số hàng] + mỗi ô (hàng trước)
## [x, y, rộng, cao trong ảnh gọn, lệch x, lệch y trong ô gốc]; rộng 0 = ô trống. Ảnh trên GPU nhỏ đi ~10 lần.
## Không có trim.json (chạy local / editor) hoặc kích thước ảnh không khớp (sheet bake lại sau) → vẽ ô nguyên như cũ.
const TRIM := "res://assets/sprites/trim.json"
const TRIM_PAD := 1.0  # ≤ PAD trong tools/trim_sheets.gd (2): nới 1 px lấy đường viền mềm, px còn lại để bản nửa khỏi lem
static var _trim = null  # code -> base64
static var _trim_tex: Dictionary = {}  # instance id của texture -> PackedByteArray (rỗng = sheet nguyên)


static func _trim_data(tx: Texture2D) -> PackedByteArray:
	var id := tx.get_instance_id()
	var hit = _trim_tex.get(id)
	if hit != null:
		return hit
	if _trim == null:
		_trim = {}
		if FileAccess.file_exists(TRIM):
			var j = JSON.parse_string(FileAccess.get_file_as_string(TRIM))
			if j is Dictionary and j.get("sheets") is Dictionary:
				_trim = j.sheets
	var out := PackedByteArray()
	# texture giữ chỗ của bản web (Assets) không có resource_path: tên nằm ở meta. Kích thước = size override (ảnh gọn
	# gốc) nên phép so bên dưới vẫn đúng cả khi chưa tải xong hay đang dùng bản nửa.
	var src: String = str(tx.get_meta(_AS.META)) if tx.has_meta(_AS.META) else tx.resource_path
	var b = _trim.get(src.get_file().get_basename())
	if b is String:
		var raw := Marshalls.base64_to_raw(b)
		if raw.size() >= 12 and raw.decode_u16(0) == tx.get_width() and raw.decode_u16(2) == tx.get_height():
			out = raw
	_trim_tex[id] = out
	return out


## Vẽ vùng `src` (toạ độ trên sheet GỐC chưa cắt, nằm trong 1 ô: cả ô, hoặc một phần như khung chân dung thẻ NPC) của
## `tx` vào `dst` — thay cho draw_texture_rect_region ở mọi chỗ vẽ ô sheet nhân vật / quái / NPC / boss / ngựa.
static func draw_cell(ci: CanvasItem, tx: Texture2D, dst: Rect2, src: Rect2, modulate := Color.WHITE) -> void:
	var t := _trim_data(tx)
	if t.is_empty():
		ci.draw_texture_rect_region(tx, dst, src, modulate)
		return
	var cell := Vector2(t.decode_u16(4), t.decode_u16(6))
	var cols := t.decode_u16(8)
	var col := int(floor(src.position.x / cell.x + 0.0001))
	var row := int(floor(src.position.y / cell.y + 0.0001))
	if col < 0 or row < 0 or col >= cols or row >= t.decode_u16(10) or src.size.x <= 0.0 or src.size.y <= 0.0:
		return
	var o := 12 + (row * cols + col) * 12
	var w := t.decode_u16(o + 4)
	if w == 0:
		return
	var off := Vector2(t.decode_u16(o + 8), t.decode_u16(o + 10))  # góc phần có hình, toạ độ trong ô
	var at := Vector2(t.decode_u16(o), t.decode_u16(o + 2))  # góc đó trong ảnh gọn
	# nới TRIM_PAD điểm ảnh (viền trong suốt quanh mảnh trong ảnh gọn): lọc mịn ở mép hình loang ra ngoài giống hệt khi
	# vẽ cả ô — vẽ sát mép thì mất đường viền mềm 1 px. Không vượt ra ngoài ô.
	var tr := Rect2(off, Vector2(w, t.decode_u16(o + 6))).grow(TRIM_PAD).intersection(Rect2(Vector2.ZERO, cell))
	var rq := Rect2(src.position - Vector2(col, row) * cell, src.size)  # vùng cần vẽ, toạ độ trong ô
	var part := tr.intersection(rq)
	if part.size.x <= 0.0 or part.size.y <= 0.0:
		return
	var k := dst.size / src.size
	ci.draw_texture_rect_region(tx, Rect2(dst.position + (part.position - rq.position) * k, part.size * k),
		Rect2(at + part.position - off, part.size), modulate)


## Kích thước ảnh GỐC (trước khi tools/trim_sheets.gd cắt viền) — dùng thay tx.get_size() ở chỗ tính ô / số frame.
static func orig_size(tx: Texture2D) -> Vector2:
	var t := _trim_data(tx)
	if t.is_empty():
		return Vector2(tx.get_width(), tx.get_height())
	return Vector2(t.decode_u16(4) * t.decode_u16(8), t.decode_u16(6) * t.decode_u16(10))


## Ô của sheet VFX theo ảnh gốc w×h: manifest "cell", không thì ô vuông = chiều cao (FX_CELL_W ngoại lệ).
## tools/trim_sheets.gd dùng chung hàm này để cắt đúng lưới client vẽ.
static func fx_cell(name: String, w: int, h: int) -> Vector2:
	return _v2(meta(name).get("cell"), Vector2(FX_CELL_W.get(name, h), h))


## VFX 1 hàng: số frame và kích thước ô.
static func fx_info(name: String) -> Dictionary:
	var tx := tex(name)
	if tx == null:
		return {}
	var mt := meta(name)
	var sz := orig_size(tx)
	var cell := fx_cell(name, int(sz.x), int(sz.y))
	var frames := int(mt.get("frames", max(1, int(sz.x / max(1.0, cell.x)))))
	# sheet rộng > 4096 px xếp thành lưới nhiều hàng (GPU điện thoại/WebGL chỉ nhận ảnh ≤ 4096): số cột = rộng ảnh / ô
	var cols := maxi(1, int(sz.x / max(1.0, cell.x)))
	return {"tex": tx, "cell": cell, "frames": frames, "fps": float(mt.get("fps", 12)), "cols": cols}


## Vẽ frame VFX tâm tại `pos` (đã xoay `ang`).
static func draw_fx(ci: CanvasItem, info: Dictionary, pos: Vector2, k: float, ang := 0.0, modulate := Color.WHITE, loop := false, t := 0.0, scl := 1.0) -> void:
	var frames: int = info.frames
	var f: int = (int(t * float(info.fps)) % frames) if loop else mini(frames - 1, int(k * frames))
	var cell: Vector2 = info.cell
	ci.draw_set_transform(pos, ang, Vector2(scl, scl))
	var cols: int = info.get("cols", frames)
	draw_cell(ci, info.tex, Rect2(-cell / 2, cell), Rect2((f % cols) * cell.x, (f / cols) * cell.y, cell.x, cell.y), modulate)
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


static var _prop_metrics: Dictionary = {}


## Đo prop 1 lần (cache): `used` = vùng có hình (alpha > 40), `base0`/`base1` = cột trái/phải của phần rộng nhất
## trong 32 hàng dưới cùng (chân nhà / mặt tiền). Server (mapgen PROP_BASE) dùng cùng cách đo để đặt khối va chạm.
## Toạ độ luôn theo ảnh GỐC: ảnh đã cắt viền (trim.json) → ghép lại từ các mảnh (ngoài mảnh là trong suốt).
static func prop_metrics(code: String) -> Dictionary:
	if _prop_metrics.has(code):
		return _prop_metrics[code]
	var out := _prop_pre(code)
	if not out.is_empty():
		_prop_metrics[code] = out
		return out
	var t := tex(code)
	if t != null:
		if not _AS.loaded(t):
			# ảnh ngoài pck chưa tải mà thiếu số đo tính sẵn (không nên xảy ra): tạm cả ảnh, không cache
			var sz0 := orig_size(t)
			return {"used": Rect2(Vector2.ZERO, sz0), "base0": 0.0, "base1": sz0.x}
		out = measure_prop(t.get_image(), _trim_data(t), orig_size(t))
	_prop_metrics[code] = out
	return out


## Phần đo của prop_metrics trên ảnh `img` (ảnh gọn nếu `tr` có dữ liệu cắt viền), `sz` = kích thước ảnh gốc.
## tools/export_assets.gd gọi lúc build để ghi prop_metrics.json cho bản web (ảnh nằm ngoài pck, client không đọc được
## điểm ảnh trước khi tải xong).
static func measure_prop(img: Image, tr: PackedByteArray, sz: Vector2) -> Dictionary:
	var w := int(sz.x)
	var out := {"used": Rect2(0, 0, w, int(sz.y)), "base0": 0.0, "base1": float(w)}
	if img != null:
		if img.is_compressed():
			img.decompress()
		# mảnh có hình: [vùng trên ảnh gốc, lệch sang toạ độ trong ảnh đang có]
		var parts: Array = []
		if tr.is_empty():
			parts.append([img.get_used_rect(), Vector2i.ZERO])  # native (nhanh); alpha > 0
		else:
			var cw := tr.decode_u16(4)
			var chh := tr.decode_u16(6)
			var cols := tr.decode_u16(8)
			for ci in cols * tr.decode_u16(10):
				var o := 12 + ci * 12
				if tr.decode_u16(o + 4) == 0:
					continue
				var r := Rect2i((ci % cols) * cw + tr.decode_u16(o + 8), (ci / cols) * chh + tr.decode_u16(o + 10),
					tr.decode_u16(o + 4), tr.decode_u16(o + 6))
				parts.append([r, Vector2i(tr.decode_u16(o), tr.decode_u16(o + 2)) - r.position])
		var ur := Rect2i()
		for pt in parts:
			var r: Rect2i = pt[0]
			if r.size.x > 0 and r.size.y > 0:
				ur = r if ur.size.x <= 0 else ur.merge(r)
		if ur.size.x > 0 and ur.size.y > 0:
			var y1 := ur.end.y - 1
			var ya := maxi(ur.position.y, y1 - 31)
			var b0 := w
			var b1 := -1
			for pt in parts:
				var r: Rect2i = pt[0]
				var sh: Vector2i = pt[1]
				for y in range(maxi(ya, r.position.y), mini(y1, r.end.y - 1) + 1):
					for x in range(r.position.x, r.end.x):
						if img.get_pixel(x + sh.x, y + sh.y).a > 0.16:
							b0 = mini(b0, x)
							b1 = maxi(b1, x)
			out = {"used": Rect2(ur.position, ur.size), "base0": float(b0), "base1": float(b1 + 1)}
	return out


## Số đo prop tính sẵn lúc build (res://assets/sprites/prop_metrics.json: code -> [x, y, rộng, cao, base0, base1]).
const PROP_PRE := "res://assets/sprites/prop_metrics.json"
static var _prop_pre_all = null


static func _prop_pre(code: String) -> Dictionary:
	if _prop_pre_all == null:
		_prop_pre_all = {}
		if FileAccess.file_exists(PROP_PRE):
			var j = JSON.parse_string(FileAccess.get_file_as_string(PROP_PRE))
			if j is Dictionary:
				_prop_pre_all = j
	var a = _prop_pre_all.get(code)
	if a is Array and a.size() >= 6:
		return {"used": Rect2(float(a[0]), float(a[1]), float(a[2]), float(a[3])), "base0": float(a[4]), "base1": float(a[5])}
	return {}


static func icon(item_id: String) -> Texture2D:
	return tex("icon_" + item_id)


static func skill_icon(skill_id: String) -> Texture2D:
	return tex("skill_" + skill_id)
