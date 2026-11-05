class_name SpriteSheets
extends RefCounted
## Tra sprite sheet thật trong res://assets/sprites (xem docs/YEU_CAU_SPRITE.md).
## Không có file → trả null, entity_view tự vẽ placeholder.

const DIR := "res://assets/sprites/"

## Bố cục hàng: tên animation -> [hàng, số frame]
const HERO_ROWS := {"idle": [0, 4], "walk": [1, 6], "atk": [2, 6], "cast": [3, 6], "hurt": [4, 2],
	"dead": [5, 6], "gather": [6, 4], "ride_idle": [7, 4], "ride_walk": [8, 6]}
const MON_ROWS := {"idle": [0, 4], "walk": [1, 6], "atk": [2, 6], "hurt": [3, 2], "dead": [4, 6], "skill": [5, 8]}
const NPC_ROWS := {"idle": [0, 4], "talk": [1, 4]}
const MOUNT_ROWS := {"idle": [0, 4], "walk": [1, 6]}

static var _cache: Dictionary = {}


static func tex(code: String) -> Texture2D:
	if _cache.has(code):
		return _cache[code]
	var path := DIR + code + ".png"
	var t: Texture2D = null
	if ResourceLoader.exists(path):
		t = load(path) as Texture2D
	_cache[code] = t
	return t


static func rows_for(code: String) -> Dictionary:
	if code.begins_with("hero_"):
		return HERO_ROWS
	if code.begins_with("npc_"):
		return NPC_ROWS
	if code.begins_with("mount_"):
		return MOUNT_ROWS
	return MON_ROWS


## Vẽ 1 frame lên `ci` tại gốc (chân), lật ngang nếu flip. Trả false nếu không có sprite.
static func draw_frame(ci: CanvasItem, code: String, dir: String, anim: String, t: float, flip: bool,
		loop := true, fps := 10.0, modulate := Color.WHITE) -> bool:
	var tx := tex("%s_%s" % [code, dir])
	if tx == null and dir != "down":
		tx = tex("%s_down" % code)
	if tx == null:
		return false
	var rows := rows_for(code)
	var row_count := 0
	for k in rows:
		row_count = max(row_count, int(rows[k][0]) + 1)
	if code.begins_with("mon_") or code.begins_with("boss_"):
		# Quái thường 5 hàng, boss 6 hàng: suy ra từ tỉ lệ ảnh
		row_count = 6 if code.begins_with("boss_") else 5
	var spec = rows.get(anim, rows.get("idle", [0, 1]))
	var row := int(spec[0])
	var frames := int(spec[1])
	var ch := float(tx.get_height()) / row_count
	var cw := ch * (1.25 if code.begins_with("mount_") else 1.0)
	var f := int(t * fps)
	f = (f % frames) if loop else min(f, frames - 1)
	var src := Rect2(f * cw, row * ch, cw, ch)
	var scale := 128.0 / ch * (2.0 if code.begins_with("boss_") else 1.0)
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2(-scale if flip else scale, scale))
	ci.draw_texture_rect_region(tx, Rect2(-cw / 2, -ch + 8, cw, ch), src, modulate)
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	return true


static func icon(item_id: String) -> Texture2D:
	return tex("icon_" + item_id)
