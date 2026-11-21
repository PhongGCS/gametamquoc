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


static func tex(code: String) -> Texture2D:
	if _cache.has(code):
		return _cache[code]
	var path := DIR + code + ".png"
	var t: Texture2D = null
	if ResourceLoader.exists(path):
		t = load(path) as Texture2D
	_cache[code] = t
	return t


## Bỏ tham chiếu mọi texture đã nạp (world.gd gọi khi đổi bản đồ, sau khi xoá node bản đồ cũ): texture không còn node
## nào dùng được giải phóng khỏi RAM / GPU; cái còn dùng (HUD, nhân vật mình) vẫn sống, tex() nạp lại trả đúng bản đó.
## Không xoá thì cache giữ mọi ảnh từng thấy suốt phiên chơi (quái / NPC / boss / nhà cửa của mọi map đã qua, ảnh không
## nén) → điện thoại hết bộ nhớ, trình duyệt giết tab rồi tải lại trang khi qua cổng.
static func clear_cache() -> void:
	_cache.clear()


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
	ci.draw_texture_rect_region(tx, Rect2(-pv, cell), src, modulate)
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	return true


## VFX 1 hàng: số frame và kích thước ô.
static func fx_info(name: String) -> Dictionary:
	var tx := tex(name)
	if tx == null:
		return {}
	var mt := meta(name)
	var cell := _v2(mt.get("cell"), Vector2(FX_CELL_W.get(name, tx.get_height()), tx.get_height()))
	var frames := int(mt.get("frames", max(1, int(tx.get_width() / max(1.0, cell.x)))))
	# sheet rộng > 4096 px xếp thành lưới nhiều hàng (GPU điện thoại/WebGL chỉ nhận ảnh ≤ 4096): số cột = rộng ảnh / ô
	var cols := maxi(1, int(tx.get_width() / max(1.0, cell.x)))
	return {"tex": tx, "cell": cell, "frames": frames, "fps": float(mt.get("fps", 12)), "cols": cols}


## Vẽ frame VFX tâm tại `pos` (đã xoay `ang`).
static func draw_fx(ci: CanvasItem, info: Dictionary, pos: Vector2, k: float, ang := 0.0, modulate := Color.WHITE, loop := false, t := 0.0, scl := 1.0) -> void:
	var frames: int = info.frames
	var f: int = (int(t * float(info.fps)) % frames) if loop else mini(frames - 1, int(k * frames))
	var cell: Vector2 = info.cell
	ci.draw_set_transform(pos, ang, Vector2(scl, scl))
	var cols: int = info.get("cols", frames)
	ci.draw_texture_rect_region(info.tex, Rect2(-cell / 2, cell), Rect2((f % cols) * cell.x, (f / cols) * cell.y, cell.x, cell.y), modulate)
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


static var _prop_metrics: Dictionary = {}


## Đo prop 1 lần (cache): `used` = vùng có hình (alpha > 40), `base0`/`base1` = cột trái/phải của phần rộng nhất
## trong 32 hàng dưới cùng (chân nhà / mặt tiền). Server (mapgen PROP_BASE) dùng cùng cách đo để đặt khối va chạm.
static func prop_metrics(code: String) -> Dictionary:
	if _prop_metrics.has(code):
		return _prop_metrics[code]
	var t := tex(code)
	var out := {}
	if t != null:
		var w := t.get_width()
		var h := t.get_height()
		out = {"used": Rect2(0, 0, w, h), "base0": 0.0, "base1": float(w)}
		var img := t.get_image()
		if img != null:
			if img.is_compressed():
				img.decompress()
			var ur := img.get_used_rect()  # native (nhanh); alpha > 0
			var x0 := ur.position.x
			var x1 := ur.end.x - 1
			var y0 := ur.position.y
			var y1 := ur.end.y - 1
			if x1 >= 0:
				var b0 := w
				var b1 := -1
				for y in range(maxi(y0, y1 - 31), y1 + 1):
					for x in range(x0, x1 + 1):
						if img.get_pixel(x, y).a > 0.16:
							b0 = mini(b0, x)
							b1 = maxi(b1, x)
				out = {"used": Rect2(x0, y0, x1 - x0 + 1, y1 - y0 + 1), "base0": float(b0), "base1": float(b1 + 1)}
	_prop_metrics[code] = out
	return out


static func icon(item_id: String) -> Texture2D:
	return tex("icon_" + item_id)


static func skill_icon(skill_id: String) -> Texture2D:
	return tex("skill_" + skill_id)
