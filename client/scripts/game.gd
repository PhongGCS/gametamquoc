extends Node
## Trạng thái game dùng chung (autoload "G").

signal me_changed
signal market_changed
signal guild_changed
signal chat_received(msg: Dictionary)
## NPC nói câu kết khi trả nhiệm vụ: {quest, npc, name, text}
signal quest_story(d: Dictionary)
signal toast(msg: String, kind: String)
## Sử Ký (PROTOCOL §5b)
signal quest_choose_res(d: Dictionary)
signal quest_escort(d: Dictionary)
signal codex_changed
signal codex_page(d: Dictionary)
signal npc_opened(npc_id: String)
signal channels_changed
signal scene_changed  # bản sao cảnh Sử Ký (PROTOCOL §5b)
signal map_changed
signal settings_changed

## Ô trang bị (thứ tự hiển thị trong túi đồ). 10 ô + thú cưỡi — docs/KE_HOACH_TRANG_BI.md §1.4.
const EQUIP_SLOTS := ["weapon", "helmet", "armor", "cape", "gloves", "belt", "boots", "ring", "neck", "jade", "mount"]
const EQUIP_NAMES := {"weapon": "Vũ khí", "armor": "Giáp", "helmet": "Mũ", "boots": "Giày", "ring": "Nhẫn", "mount": "Thú cưỡi",
	"neck": "Dây chuyền", "cape": "Áo choàng", "gloves": "Bao tay", "belt": "Đai lưng", "jade": "Ngọc bội"}
const PHAM_NAMES := ["", "Bố Y", "Bì Giáp", "Thiết Giáp", "Tinh Cương", "Long Văn", "Thiên Tướng"]
const KIND_NAMES := {"weapon": "Vũ khí", "armor": "Giáp", "helmet": "Mũ", "boots": "Giày", "ring": "Nhẫn",
	"mount": "Thú cưỡi", "neck": "Dây chuyền", "cape": "Áo choàng", "gloves": "Bao tay", "belt": "Đai lưng", "jade": "Ngọc bội",
	"material": "Nguyên liệu", "consumable": "Tiêu hao", "quest": "Nhiệm vụ"}
const STAT_NAMES := {"atk": "Công", "def": "Thủ", "hp": "Máu", "mp": "Nội lực", "crit": "Chí mạng %", "spd": "Tốc chạy %"}
const CLASS_COLORS := {"chien": Pal.CHIEN[0], "muu": Pal.MUU[0], "cung": Pal.CUNG[0]}

# Bảng màu UI (alias tới Pal — STYLE_GUIDE §6)
const C_BG := Pal.UI_PANEL
const C_BG2 := Pal.UI_WOOD
const C_BORDER := Pal.UI_GOLD
const C_GOLD := Pal.UI_TITLE
const C_TEXT := Pal.UI_TEXT
const C_DIM := Pal.UI_TEXT_DIM
const C_RED := Pal.UI_BAD
const C_GREEN := Pal.UI_GOOD
const C_BLUE := Pal.UI_INFO

var defs: Dictionary = {}
var server_ver: String = ""  # welcome.ver — giữ lại sau khi mất kết nối để màn đăng nhập hiện


## Phiên bản client: res://scripts/build_info.gd do deploy/gen-version.sh sinh lúc build (không vào git).
func client_ver() -> String:
	if ResourceLoader.exists("res://scripts/build_info.gd"):
		var bi = load("res://scripts/build_info.gd")
		return "%s (%s)" % [bi.REV, bi.DATE]
	return "dev"
## Lớp debug tìm đường (F3, chat "/nav", hoặc chạy với `-- --nav-debug`).
var nav_debug: bool = "--nav-debug" in OS.get_cmdline_user_args()
var map: Dictionary = {}  # bản đồ hiện tại (welcome.map / map_change.map)
## Bình dùng lại được lúc (Time.get_ticks_msec) — server gửi pot_cd sau mỗi lần uống.
var pot_ready := {"hp": 0, "mp": 0}
## Đồ nằm trên đất ở kênh hiện tại: [[id, item, qty, plus, x, y, locked], …] (server `ground`).
var ground_items: Array = []
signal ground_changed
var maps: Array = []  # chỉ mục bản đồ thế giới: [{id, name, lv_range, gx, gy, links}]
var my_id: int = -1
var me: Dictionary = {}
var me_time: int = 0  # ticks_msec khi nhận `me` (để tính cooldown/gathering cục bộ)
var cd_end: Dictionary = {}  # skill_id -> ticks_msec kết thúc hồi chiêu
var chat_log: Array = []
## Nhắn riêng: người vừa nhắn mình (cho /r) và số tin riêng chưa đọc (badge nút Chat).
var last_pm_from := ""
var pm_unread := 0
var market: Dictionary = {"listings": [], "mine": []}
var guild_info = null
var guild_list: Array = []
var ents: Dictionary = {}  # id -> thông tin tĩnh từ `ent` (tên, cấp, hệ, giới tính, bang, ngựa, loại quái)
var channels: Dictionary = {}  # {cur, list:[{id,count,cap}]}
var scene: Dictionary = {}  # {"quest","name","map","lv"} khi đang trong bản sao cảnh
## Sử Ký: danh sách trang (codex_list.pages) và đoàn hộ tống đang chạy {quest: gói quest_escort mới nhất}.
var codex_pages: Array = []
var escorts: Dictionary = {}

# Cài đặt người chơi (user://settings.cfg)
const SETTINGS_PATH := "user://settings.cfg"
## preload thay vì class_name Assets: autoload còn được nạp cả khi chạy công cụ build (tools/*.gd, --script), lúc bảng
## class_name có thể chưa có Assets
const _AS := preload("res://scripts/assets.gd")
var hide_others := false
## Điện thoại / máy tính bảng (bản web: theo trình duyệt) — mặc định bật 2 cài đặt nhẹ bộ nhớ dưới đây.
var phone := false
## "Ảnh nhẹ": ảnh to (hiệu ứng, nhà cửa / cây, chân dung, tranh) dùng bản nửa kích thước (Assets.low) — bộ nhớ ảnh
## giảm 4 lần; cũng giảm số người chơi khác được vẽ đủ lớp đồ (world.gd FULL_DRAW_LOW).
var low_tex := false
## "Ẩn hiệu ứng chiêu người khác" (world.gd skip_fx_of).
var hide_fx := false

var world = null  # world.gd
var hud = null  # hud.gd

var font: Font
var title_font: Font
var theme: Theme


func _ready() -> void:
	# STYLE_GUIDE §8: font nhúng sẵn (bản Web không có font hệ thống) — Be Vietnam Pro, giấy phép OFL.
	font = load("res://assets/fonts/BeVietnamPro-Regular.ttf")
	title_font = load("res://assets/fonts/BeVietnamPro-Bold.ttf")
	theme = _make_theme()
	phone = _is_phone()
	low_tex = phone
	hide_fx = phone
	var cfg := ConfigFile.new()
	if cfg.load(SETTINGS_PATH) == OK:
		hide_others = bool(cfg.get_value("view", "hide_others", false))
		low_tex = bool(cfg.get_value("view", "low_tex", phone))
		hide_fx = bool(cfg.get_value("view", "hide_fx", phone))
	_AS.low = low_tex
	Net.message.connect(_on_message)


func set_hide_others(v: bool) -> void:
	hide_others = v
	_save_view("hide_others", v)


## Ảnh đã tải giữ bản cũ; ảnh tải sau (qua cổng, vật mới vào khung hình) theo cài đặt mới.
func set_low_tex(v: bool) -> void:
	low_tex = v
	_AS.low = v
	_save_view("low_tex", v)


func set_hide_fx(v: bool) -> void:
	hide_fx = v
	_save_view("hide_fx", v)


func _save_view(key: String, v: bool) -> void:
	var cfg := ConfigFile.new()
	cfg.load(SETTINGS_PATH)
	cfg.set_value("view", key, v)
	cfg.save(SETTINGS_PATH)
	settings_changed.emit()


static func _is_phone() -> bool:
	if OS.has_feature("web"):
		if OS.has_feature("web_android") or OS.has_feature("web_ios"):
			return true
		# iPad (iPadOS 13+) báo là máy Mac: nhận ra qua màn cảm ứng
		return JavaScriptBridge.eval("navigator.maxTouchPoints > 1 && /Mac/.test(navigator.userAgent)", true) == true
	return OS.has_feature("mobile")


func reset() -> void:
	defs = {}
	map = {}
	maps = []
	my_id = -1
	me = {}
	cd_end = {}
	chat_log = []
	last_pm_from = ""
	pm_unread = 0
	market = {"listings": [], "mine": []}
	guild_info = null
	guild_list = []
	ents = {}
	channels = {}
	codex_pages = []
	escorts = {}


func _on_message(t: String, d: Dictionary) -> void:
	match t:
		"welcome":
			defs = d.get("defs", {}) if d.get("defs") is Dictionary else {}
			map = d.get("map", {}) if d.get("map") is Dictionary else {}
			maps = d.get("maps", []) if d.get("maps") is Array else []
			my_id = int(d.get("id", -1))
		"map_change":
			# sang bản đồ khác: entity cũ không còn ý nghĩa — server gửi lại `ent` cho mọi thứ trong tầm nhìn mới
			if d.get("map") is Dictionary:
				map = d["map"]
			ents = {}
			if d.has("ch"):
				me["ch"] = int(d["ch"])
			me["map"] = str(map.get("id", ""))
			me["x"] = d.get("x", 0)
			me["y"] = d.get("y", 0)
			map_changed.emit()
		"me":
			if d.get("partial", false) and not me.is_empty():
				for k in d:
					me[k] = d[k]
			else:
				me = d
			me_time = Time.get_ticks_msec()
			var cds = d.get("cds", {})
			cd_end.clear()
			if cds is Dictionary:
				for k in cds:
					var ms := int(cds[k])
					if ms > 0:
						cd_end[k] = me_time + ms
					else:
						cd_end.erase(k)
			me_changed.emit()
		"toast":
			toast.emit(str(d.get("msg", "")), str(d.get("kind", "info")))
		"ground":
			ground_items = d.get("items", []) if d.get("items") is Array else []
			ground_changed.emit()
		"pot_cd":
			pot_ready[str(d.get("k", "hp"))] = Time.get_ticks_msec() + int(d.get("ms", 0))
		"quest_story":
			quest_story.emit(d)
			chat_received.emit({"ch": "near", "from": str(d.get("name", "")), "text": str(d.get("text", ""))})
		"quest_choose_res":
			quest_choose_res.emit(d)
		"quest_escort":
			var qid := str(d.get("quest", ""))
			var st := str(d.get("state", ""))
			if st == "run":
				escorts[qid] = d
			else:
				escorts.erase(qid)
				if st == "fail":
					toast.emit("Hộ tống thất bại — quay lại điểm xuất phát để làm lại", "bad")
				elif st == "done":
					toast.emit("Hộ tống thành công!", "good")
			quest_escort.emit(d)
		"codex_list":
			codex_pages = _arr(d.get("pages"))
			codex_changed.emit()
		"codex_page":
			codex_page.emit(d)
		"codex_unlock":
			var cid := str(d.get("id", ""))
			var cx = me.get("codex", [])
			if cx is Array and not cx.has(cid):
				cx.append(cid)
				me["codex"] = cx
			for pg in codex_pages:
				if pg is Dictionary and str(pg.get("id", "")) == cid:
					pg["open"] = true
			toast.emit("Sử Ký mở trang mới: năm %d — %s" % [int(d.get("year", 0)), str(d.get("title", ""))], "good")
			codex_changed.emit()
		"loot":
			var parts: Array = []
			var items = d.get("items", [])
			if items is Array:
				for it in items:
					if it is Array and it.size() >= 2:
						parts.append("%s x%d" % [item_name(str(it[0])), int(it[1])])
			var g := int(d.get("gold", 0))
			if g > 0:
				parts.append("%d vàng" % g)
			if parts.size() > 0:
				toast.emit("Nhận: " + ", ".join(parts), "good")
		"market":
			market = {"listings": _arr(d.get("listings")), "mine": _arr(d.get("mine"))}
			market_changed.emit()
		"guild_info":
			guild_info = d.get("info", d) if d.has("info") else d
			# Server có thể gửi {t:"guild_info", info:null} hoặc {t:"guild_info", name:...}
			if guild_info is Dictionary and not guild_info.has("name"):
				guild_info = null
			guild_changed.emit()
		"guild_list":
			var l = d.get("list", d.get("guilds", []))
			guild_list = l if l is Array else []
			guild_changed.emit()
		"chat":
			chat_log.append(d)
			if str(d.get("ch", "")) == "pm" and str(d.get("from", "")) != str(me.get("name", "")):
				last_pm_from = str(d.get("from", ""))
				pm_unread += 1
			if chat_log.size() > 50:
				chat_log.pop_front()
			chat_received.emit(d)
		"npc_open":
			npc_opened.emit(str(d.get("npc", "")))
		"ent":
			var l = d.get("e", [])
			if l is Array:
				for e in l:
					if e is Dictionary:
						ents[int(e.get("id", -1))] = e
		"channels":
			channels = d
			channels_changed.emit()
		"scene":
			scene = d if str(d.get("state", "")) == "enter" else {}
			scene_changed.emit()


func _arr(v) -> Array:
	return v if v is Array else []


# ---------------- Helpers dữ liệu ----------------

func item_def(id) -> Dictionary:
	var items = defs.get("items", {})
	if items is Dictionary and items.has(str(id)):
		return items[str(id)]
	return {}


func item_name(id) -> String:
	var d := item_def(id)
	return str(d.get("name", str(id)))


## Icon vật phẩm: defs.items[id].icon (vd icon_boots_cung_p2 / weapon_dao_p3) → icon_alt (icon chung cũ) → icon_<id>.
func item_icon(id) -> Texture2D:
	var d := item_def(id)
	for k in ["icon", "icon_alt"]:
		var c := str(d.get(k, ""))
		if c != "":
			var t := SpriteSheets.tex(c)
			if t != null:
				return t
	return SpriteSheets.icon(str(id))


func item_color(id) -> Color:
	return Pal.rarity_of(item_def(id).get("color", null))


## Màu của một chồng đồ: đồ chế có phẩm chất (q ≥ 1: Xanh / Cam / Hoàn Mỹ) → màu phẩm chất, không thì màu vật phẩm.
func stack_color(st) -> Color:
	if st is Dictionary and int(st.get("q", 0)) > 0:
		var qc = defs.get("craft", {}).get("quality_colors", [])
		var q := int(st.q)
		if qc is Array and q < qc.size():
			return Pal.rarity_of(qc[q])
	return item_color(st.get("item", "") if st is Dictionary else "")


## "Bảo Thạch Hồng +24 Công" theo phẩm đồ.
func gem_text(gem: String, tier: int) -> String:
	for g in defs.get("craft", {}).get("gems", []):
		if g is Array and g.size() >= 3 and str(g[0]) == gem:
			var v := float(g[2]) * maxi(1, tier)
			return "%s +%s %s" % [item_name(gem), str(int(v)) if v == floorf(v) else "%.1f" % v, str(STAT_NAMES.get(str(g[1]), str(g[1])))]
	return item_name(gem)


## "Cam · Tam phẩm" (rỗng nếu đồ không có phẩm chất).
func quality_label(st) -> String:
	if not (st is Dictionary):
		return ""
	var cr = defs.get("craft", {})
	var d := item_def(st.get("item", ""))
	if not (cr is Dictionary) or int(d.get("tier", 0)) <= 0 or not is_equip_kind(str(d.get("kind", ""))) or str(d.kind) == "mount":
		return ""
	var q := int(st.get("q", 0))
	var qn: Array = cr.get("qualities", ["Trắng"])
	var s := str(qn[q]) if q < qn.size() else ""
	if q > 0:
		var gn: Array = cr.get("grades", [])
		var g := int(st.get("g", 0))
		if g > 0 and g < gn.size():
			s += " · " + str(gn[g])
	return s


## Các dòng phụ dạng chữ: ["Tấn công +4.2%", …].
func affix_lines(st) -> Array:
	var out: Array = []
	if not (st is Dictionary) or not (st.get("aff", null) is Array):
		return out
	var names := {}
	for a in defs.get("craft", {}).get("affixes", []):
		if a is Array and a.size() >= 3:
			names[str(a[0])] = [str(a[1]), str(a[2])]
	for a in st.aff:
		if a is Array and a.size() >= 2:
			var nm: Array = names.get(str(a[0]), [str(a[0]), ""])
			var v := float(a[1])
			out.append("%s +%s%s" % [nm[0], str(int(v)) if v == floorf(v) else "%.1f" % v, nm[1]])
	return out


## Vũ khí 2 loại mỗi hệ (server gear::weapon_types) + tên hiển thị.
const WEAPON_TYPES := {"chien": ["dao", "thuong"], "muu": ["quat", "truong"], "cung": ["cung", "no"]}
const WEAPON_TYPE_NAMES := {"dao": "Đại Đao", "thuong": "Trường Thương", "quat": "Quạt", "truong": "Pháp Trượng",
	"cung": "Cung", "no": "Nỏ"}
## Cấp mặc đầu tiên / cuối của từng phẩm (server gear::pham_of: P1 = 10–29, P2 = 30–59, …, P6 = 150–180).
const PHAM_LV := [[0, 0], [10, 29], [30, 59], [60, 89], [90, 119], [120, 149], [150, 180]]
## Ô có hình trên người (server gear::visual).
const VISUAL_SLOTS := ["weapon", "armor", "helmet", "cape"]


## Trang bị nhìn thấy, giống hệt server gear::visual: {w: "<loại>_p<n>", a, h, c, r}; {} = dáng gốc.
## r = màu phẩm chất cao nhất (Xanh / Cam / Hoàn Mỹ) trong các món hiện hình.
## Dùng để xem trước (mặc thử / xem bộ) mà không cần chờ server.
func visual_gear(eq: Dictionary) -> Dictionary:
	var o := {}
	var best := 0
	for slot in VISUAL_SLOTS:
		var st = eq.get(slot, null)
		if not (st is Dictionary):
			continue
		var d := item_def(st.get("item", ""))
		var tier := int(d.get("tier", 0))
		if tier <= 0:
			continue
		match slot:
			"weapon":
				if str(d.get("wtype", "")) != "":
					o["w"] = "%s_p%d" % [str(d.wtype), tier]
			"armor":
				o["a"] = tier
			"helmet":
				o["h"] = tier
			"cape":
				o["c"] = tier
		best = maxi(best, mini(3, int(st.get("q", 0))))
	var qc = defs.get("craft", {}).get("quality_colors", [])
	if best >= 1 and qc is Array and best < qc.size():
		o["r"] = str(qc[best]).to_upper()
	return o


## Chỉ số thật của 1 chồng đồ (gốc + cường hoá, giống item_detail_text).
func stack_stats(st) -> Dictionary:
	var out := {}
	if not (st is Dictionary):
		return out
	var stt = item_def(st.get("item", "")).get("stats", {})
	if not (stt is Dictionary):
		return out
	var pct := float(defs.get("enhance", {}).get("pct_per_plus", 8))
	var plus := int(st.get("plus", 0))
	for k in STAT_NAMES:
		var v := float(stt.get(k, 0))
		if v != 0:
			out[k] = v + round(v * pct * plus / 100.0)
	return out


func stack_label(st) -> String:
	if not (st is Dictionary):
		return ""
	var s := item_name(st.get("item", ""))
	var plus := int(st.get("plus", 0))
	if plus > 0:
		s += " +%d" % plus
	var q := int(st.get("qty", 1))
	if q > 1:
		s += " x%d" % q
	return s


func is_equip_kind(kind: String) -> bool:
	return kind in EQUIP_SLOTS


func skill_def(id) -> Dictionary:
	var sk = defs.get("skills", {})
	if sk is Dictionary and sk.has(str(id)):
		return sk[str(id)]
	return {}


## Kỹ năng của hệ, kỹ năng thường đứng đầu, còn lại theo cấp mở.
func class_skills(cls: String) -> Array:
	var out: Array = []
	var sk = defs.get("skills", {})
	if not (sk is Dictionary):
		return out
	for id in sk:
		if str(sk[id].get("cls", "")) == cls:
			out.append(id)
	out.sort_custom(func(a, b):
		var da: Dictionary = sk[a]
		var db: Dictionary = sk[b]
		var ba := 0 if da.get("basic", false) else 1
		var bb := 0 if db.get("basic", false) else 1
		if ba != bb:
			return ba < bb
		return int(da.get("unlock", 0)) < int(db.get("unlock", 0)))
	return out


func basic_skill() -> String:
	for id in class_skills(str(me.get("cls", ""))):
		if skill_def(id).get("basic", false):
			return id
	return ""


func skill_lv(id) -> int:
	var s = me.get("skills", {})
	if s is Dictionary:
		return int(s.get(str(id), 0))
	return 0


func cd_remaining(id) -> int:
	if not cd_end.has(id):
		return 0
	return max(0, int(cd_end[id]) - Time.get_ticks_msec())


func monster_def(id) -> Dictionary:
	var m = defs.get("monsters", {})
	if m is Dictionary and m.has(str(id)):
		return m[str(id)]
	return {}


func npcs() -> Array:
	var n = defs.get("npcs", [])
	return n if n is Array else []


func map_id() -> String:
	return str(map.get("id", "trac_quan"))


# ---- PK (me.pk: on / active / ready_ms / lock_ms / pts / red / killed_by)
const PK_MIN_LV := 10


func pk() -> Dictionary:
	var p = me.get("pk", {})
	return p if p is Dictionary else {}


## ms còn lại tính từ lúc nhận `me` (đếm ngược cục bộ).
func pk_ms(key: String) -> int:
	return maxi(0, int(pk().get(key, 0)) - (Time.get_ticks_msec() - me_time))


func pk_active() -> bool:
	var p := pk()
	return p.get("on", false) == true and (p.get("active", false) == true or pk_ms("ready_ms") <= 0)


## Thành Trác Quận: không PK được.
func in_town() -> bool:
	return map_id() == "trac_quan"


func map_name(id := "") -> String:
	if id == "" or id == map_id():
		return str(map.get("name", id))
	for m in maps:
		if m is Dictionary and str(m.get("id", "")) == id:
			return str(m.get("name", id))
	return id


## NPC đứng trong bản đồ hiện tại.
## NPC cung cấp `service` trên map này: [npc gần nhất, đang trong tầm 140 (như server near_service)?]
func service_npc(service: String) -> Array:
	var best = null
	var bd := INF
	var me: Vector2 = world.my_pos() if world else Vector2.ZERO
	for n in npcs_here():
		if service in n.get("services", []):
			var d := me.distance_to(Vector2(float(n.get("x", 0)), float(n.get("y", 0))))
			if d < bd:
				bd = d
				best = n
	return [best, best != null and bd <= 140.0]


func npcs_here() -> Array:
	var out: Array = []
	for n in npcs():
		if str(n.get("map", "trac_quan")) == map_id():
			out.append(n)
	return out


func npc_def(id) -> Dictionary:
	for n in npcs():
		if str(n.get("id", "")) == str(id):
			return n
	return {}


func quest_def(id) -> Dictionary:
	var q = defs.get("quests", {})
	if q is Dictionary and q.has(str(id)):
		return q[str(id)]
	return {}


func active_quests() -> Array:
	var q = me.get("quests", {})
	if q is Dictionary and q.get("active") is Array:
		return q["active"]
	return []


func done_quests() -> Array:
	var q = me.get("quests", {})
	if q is Dictionary and q.get("done") is Array:
		return q["done"]
	return []


func active_entry(qid) -> Dictionary:
	for a in active_quests():
		if a is Dictionary and str(a.get("id", "")) == str(qid):
			return a
	return {}


## Nhiệm vụ có thể nhận ở NPC này.
func available_quests(npc_id: String) -> Array:
	var out: Array = []
	var qs = defs.get("quests", {})
	if not (qs is Dictionary):
		return out
	var done := done_quests()
	var lv := int(me.get("lv", 1))
	for qid in qs:
		var q: Dictionary = qs[qid]
		if str(q.get("npc", "")) != npc_id:
			continue
		if not active_entry(qid).is_empty():
			continue
		if done.has(qid) and not q.get("repeat", false):
			continue
		if lv < int(q.get("lv", 1)):
			continue
		var prev = q.get("prev", null)
		if prev is String and prev != "" and not done.has(prev):
			continue
		out.append(qid)
	out.sort()
	return out


## Nhiệm vụ đang làm có thể trả ở NPC này (NPC giao, hoặc NPC đích của nhiệm vụ "talk").
func turnin_quests(npc_id: String, only_done := true) -> Array:
	var out: Array = []
	for a in active_quests():
		if not (a is Dictionary):
			continue
		var qid := str(a.get("id", ""))
		var q := quest_def(qid)
		var at_npc: bool = str(q.get("npc", "")) == npc_id or (str(q.get("kind", "")) == "talk" and str(q.get("target", "")) == npc_id)
		if at_npc and (a.get("done", false) or not only_done):
			out.append(qid)
	return out


func quest_progress_text(qid) -> String:
	var q := quest_def(qid)
	var a := active_entry(qid)
	var cnt := int(q.get("count", 1))
	var prog := int(a.get("prog", 0))
	var target := str(q.get("target", ""))
	var tname := target
	match str(q.get("kind", "")):
		"kill":
			tname = str(monster_def(target).get("name", target))
			return "Diệt %s: %d/%d" % [tname, prog, cnt]
		"talk":
			tname = str(npc_def(target).get("name", target))
			return "Nói chuyện với %s" % tname + (" ✔" if a.get("done", false) else "")
		"gather":
			return "Khai thác %s: %d/%d" % [item_name(target), prog, cnt]
		"craft":
			return "Đúc %s: %d/%d" % [item_name(target), prog, cnt]
		"collect":
			return "Thu thập %s: %d/%d" % [item_name(target), count_item(target), cnt]
		"duel":
			tname = str(monster_def(target).get("name", target))
			return "Đấu tướng %s" % tname + (" ✔" if a.get("done", false) else "")
		"reach":
			return "Đến %s" % sk_target_desc(q) + (" ✔" if a.get("done", false) else "")
		"defend":
			return "Giữ %s: %d/%d giây" % [sk_target_desc(q), mini(prog, cnt), cnt]
		"escort":
			var es := sk_escort_def(target)
			var run: Dictionary = escorts.get(str(qid), {})
			var hp := ""
			if not run.is_empty():
				hp = " — máu %d/%d" % [int(run.get("hp", 0)), int(run.get("max", 1))]
			return "Hộ tống %s%s" % [str(es.get("who", target)), hp] + (" ✔" if a.get("done", false) else "")
		"choose":
			return "Trả lời: %s" % str(sk_choice(target).get("question", "")) + (" ✔" if a.get("done", false) else "")
	return "%d/%d" % [prog, cnt]


func quest_goal_text(q: Dictionary) -> String:
	var target := str(q.get("target", ""))
	var cnt := int(q.get("count", 1))
	match str(q.get("kind", "")):
		"kill":
			return "Diệt %d %s" % [cnt, str(monster_def(target).get("name", target))]
		"talk":
			return "Nói chuyện với %s" % str(npc_def(target).get("name", target))
		"gather":
			return "Khai thác %d %s" % [cnt, item_name(target)]
		"craft":
			return "Đúc %d %s" % [cnt, item_name(target)]
		"collect":
			return "Thu thập %d %s" % [cnt, item_name(target)]
		"duel":
			return "Đấu tướng %s" % str(monster_def(target).get("name", target))
		"reach":
			return "Đến %s" % sk_target_desc(q)
		"defend":
			return "Giữ %s trong %d giây" % [sk_target_desc(q), cnt]
		"escort":
			return "Hộ tống %s" % str(sk_escort_def(target).get("who", target))
		"choose":
			return "Trả lời câu hỏi"
	return ""


# ---------------- Sử Ký ----------------

const QTYPE_NAMES := {"chinh_su": "Chính sử", "than_binh": "Thân binh", "da_su": "Dã sử"}
const QTYPE_COLORS := {"chinh_su": "#FFD34D", "than_binh": "#8FD3FF", "da_su": "#C9A0FF"}


func su_ky() -> Dictionary:
	var s = defs.get("su_ky", {})
	return s if s is Dictionary else {}


func sk_point(id: String) -> Dictionary:
	var p = su_ky().get("points", {})
	return p.get(id, {}) if p is Dictionary and p.get(id) is Dictionary else {}


func sk_escort_def(id: String) -> Dictionary:
	var p = su_ky().get("escorts", {})
	return p.get(id, {}) if p is Dictionary and p.get(id) is Dictionary else {}


func sk_choice(id: String) -> Dictionary:
	var p = su_ky().get("choices", {})
	return p.get(id, {}) if p is Dictionary and p.get(id) is Dictionary else {}


## Mô tả đích của reach / defend (desc của điểm, hoặc tên bản đồ).
func sk_target_desc(q: Dictionary) -> String:
	var pt := sk_point(str(q.get("target", "")))
	if not pt.is_empty():
		var d := str(pt.get("desc", ""))
		return d if d != "" else map_name(str(pt.get("map", "")))
	return str(q.get("target", ""))


## Vị trí đích của nhiệm vụ Sử Ký: {map, pos} (reach/defend: điểm; escort: đoàn đang đi, chưa đi thì điểm xuất phát). {} nếu không có.
func sk_goal(qid: String) -> Dictionary:
	var q := quest_def(qid)
	var t := str(q.get("target", ""))
	match str(q.get("kind", "")):
		"reach", "defend":
			var pt := sk_point(t)
			if not pt.is_empty():
				return {"map": str(pt.get("map", "")), "pos": Vector2(float(pt.get("x", 0)), float(pt.get("y", 0))), "r": float(pt.get("r", 0))}
		"escort":
			var es := sk_escort_def(t)
			if es.is_empty():
				return {}
			var run: Dictionary = escorts.get(qid, {})
			if not run.is_empty():
				var to = run.get("to", es.get("to", [0, 0]))
				return {"map": str(es.get("map", "")), "pos": Vector2(float(to[0]), float(to[1])), "r": 60.0}
			var fr = es.get("from", [0, 0])
			return {"map": str(es.get("map", "")), "pos": Vector2(float(fr[0]), float(fr[1])), "r": 200.0}
	return {}


## Chân dung hội thoại: portrait_<mã> → bỏ hậu tố mã cũ (_tt/_qt/_qd/_td/_tc/_gm) → portrait_<mã>_<năm gần nhất ≤ year>. null = ô mặc định.
func portrait(code: String, year := 0) -> Texture2D:
	if code == "":
		return null
	if year > 0:
		for y in range(year, 183, -1):
			var ty := SpriteSheets.tex("portrait_%s_%d" % [code, y])
			if ty != null:
				return ty
	var t := SpriteSheets.tex("portrait_" + code)
	if t != null:
		return t
	var base := code
	for suf in ["_tt", "_qt", "_qd", "_td", "_tc", "_gm"]:
		if code.ends_with(suf):
			base = code.left(-suf.length())
			return SpriteSheets.tex("portrait_" + base)
	return null


func reward_text(q: Dictionary) -> String:
	var r = q.get("rewards", {})
	if not (r is Dictionary):
		return ""
	var parts: Array = []
	if int(r.get("exp", 0)) > 0:
		parts.append("%d EXP" % int(r.get("exp", 0)))
	if int(r.get("gold", 0)) > 0:
		parts.append("%d vàng" % int(r.get("gold", 0)))
	var items = r.get("items", [])
	if items is Array:
		for it in items:
			if it is Array and it.size() >= 2:
				parts.append("%s x%d" % [item_name(it[0]), int(it[1])])
	return ", ".join(parts)


func bag() -> Array:
	var b = me.get("bag", [])
	return b if b is Array else []


func count_item(id) -> int:
	var n := 0
	for st in bag():
		if st is Dictionary and str(st.get("item", "")) == str(id):
			n += int(st.get("qty", 1))
	return n


func equip() -> Dictionary:
	var e = me.get("equip", {})
	return e if e is Dictionary else {}


func stats() -> Dictionary:
	var s = me.get("stats", {})
	return s if s is Dictionary else {}


func item_detail_text(st) -> String:
	if not (st is Dictionary):
		return ""
	var id = st.get("item", "")
	var d := item_def(id)
	var plus := int(st.get("plus", 0))
	var lines: Array = []
	lines.append("[b][color=#%s]%s%s[/color][/b]" % [stack_color(st).to_html(false), item_name(id), (" +%d" % plus) if plus > 0 else ""])
	var kind := str(d.get("kind", ""))
	var meta := str(KIND_NAMES.get(kind, kind))
	var tier := int(d.get("tier", 0))
	if tier > 0 and tier < PHAM_NAMES.size() and is_equip_kind(kind):
		meta += " · Phẩm %s" % PHAM_NAMES[tier]
	elif tier > 0 and kind == "material":
		meta += " · Cấp %d" % tier
	var ql := quality_label(st)
	if ql != "":
		meta += " · [color=#%s]%s[/color]" % [stack_color(st).to_html(false), ql]
	lines.append("[color=#B9A27E]%s[/color]" % meta)
	if is_equip_kind(kind):
		# yêu cầu cấp / hệ: đỏ khi mình chưa đạt
		var req: Array = []
		var lv := int(d.get("lv", 1))
		if lv > 1:
			var ok_lv := int(me.get("lv", 1)) >= lv
			req.append("[color=#%s]Yêu cầu cấp %d[/color]" % ["B9A27E" if ok_lv else "D9433A", lv])
		if d.get("cls") is String and d.get("cls") != "":
			var cdef = defs.get("classes", {}).get(d["cls"], {})
			var ok_c := str(me.get("cls", "")) == str(d["cls"])
			req.append("[color=#%s]Hệ: %s[/color]" % ["B9A27E" if ok_c else "D9433A", str(cdef.get("name", d["cls"]))])
		else:
			req.append("[color=#B9A27E]Hệ: mọi hệ[/color]")
		lines.append(" · ".join(req))
	elif int(d.get("lv", 1)) > 1:
		lines.append("[color=#B9A27E]Cấp %d[/color]" % int(d.get("lv", 1)))
	var stt = d.get("stats", {})
	var pct := float(defs.get("enhance", {}).get("pct_per_plus", 8))
	if stt is Dictionary:
		for k in STAT_NAMES:
			var v := float(stt.get(k, 0))
			if v != 0:
				var bonus := int(round(v * pct * plus / 100.0))
				var s := "%s +%d" % [STAT_NAMES[k], int(v)]
				if bonus > 0:
					s += " [color=#5FC95F](+%d)[/color]" % bonus
				lines.append(s)
	for a in affix_lines(st):
		lines.append("[color=#%s]◆ %s[/color]" % [stack_color(st).to_html(false), a])
	var cr = defs.get("craft", {})
	if cr is Dictionary:
		var el := int(st.get("el", 0))
		var els: Array = cr.get("elements", [])
		if el > 0 and el < els.size():
			lines.append("Hành: [b]%s[/b]" % str(els[el]))
		var sock = st.get("sock", [])
		if sock is Array and not sock.is_empty():
			var parts: Array = []
			for g in sock:
				parts.append("[%s]" % (gem_text(str(g), int(d.get("tier", 1))) if str(g) != "" else "lỗ trống"))
			lines.append("Khảm: " + " ".join(parts))
	if int(d.get("heal_hp", 0)) > 0:
		lines.append("Hồi %d máu" % int(d.get("heal_hp", 0)))
	if float(d.get("heal_pct", 0)) > 0:
		lines.append("Hồi %d%% máu và nội lực" % int(d.get("heal_pct", 0)))
	if int(d.get("heal_mp", 0)) > 0:
		lines.append("Hồi %d nội lực" % int(d.get("heal_mp", 0)))
	if str(d.get("desc", "")) != "":
		lines.append("[i]%s[/i]" % str(d.get("desc", "")))
	if int(d.get("price", 0)) > 0:
		lines.append("[color=#FFD34D]Giá: %d · Bán lại: %d[/color]" % [int(d.get("price", 0)), int(d.get("price", 0)) / 4])
	return "\n".join(lines)


func near_npc(npc_id: String, dist := 170.0) -> bool:
	if world == null:
		return false
	var n := npc_def(npc_id)
	if n.is_empty() or str(n.get("map", "trac_quan")) != map_id():
		return false
	return world.my_pos().distance_to(Vector2(float(n.get("x", 0)), float(n.get("y", 0)))) <= dist


func i(v) -> int:
	return int(v)


# ---------------- Theme ----------------

func _sb(bg: Color, border: Color, bw := 2, radius := 8, pad := 8) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.border_color = border
	s.set_border_width_all(bw)
	s.set_corner_radius_all(radius)
	s.content_margin_left = pad + 2
	s.content_margin_right = pad + 2
	s.content_margin_top = pad
	s.content_margin_bottom = pad
	return s


func _make_theme() -> Theme:
	var t := Theme.new()
	t.default_font = font
	t.default_font_size = 20
	var wood := Pal.UI_WOOD
	var wood_l := Pal.UI_WOOD_LIGHT
	t.set_stylebox("normal", "Button", _sb(wood, Pal.UI_GOLD, 2, 8, 6))
	t.set_stylebox("hover", "Button", _sb(wood_l, Pal.UI_GOLD, 2, 8, 6))
	t.set_stylebox("pressed", "Button", _sb(Pal.shade(wood), Pal.UI_TITLE, 3, 8, 6))
	t.set_stylebox("disabled", "Button", _sb(Pal.shade(Pal.UI_LOCKED), Pal.UI_LOCKED, 2, 8, 6))
	t.set_stylebox("focus", "Button", StyleBoxEmpty.new())
	# bộ ảnh UI (assets/ui): nút gỗ 9-slice 3 trạng thái, hover = normal sáng hơn
	var bn := _tex_box("ui_button_normal", Color.WHITE)
	if bn != null:
		t.set_stylebox("normal", "Button", bn)
		t.set_stylebox("hover", "Button", _tex_box("ui_button_normal", Color(1.12, 1.12, 1.12)))
		t.set_stylebox("pressed", "Button", _tex_box("ui_button_pressed", Color.WHITE, 2))
		t.set_stylebox("disabled", "Button", _tex_box("ui_button_disabled", Color.WHITE))
		t.set_stylebox("normal", "OptionButton", bn)
		t.set_stylebox("hover", "OptionButton", _tex_box("ui_button_normal", Color(1.12, 1.12, 1.12)))
		t.set_stylebox("pressed", "OptionButton", _tex_box("ui_button_pressed", Color.WHITE, 2))
	t.set_color("font_color", "Button", Pal.UI_TEXT)
	t.set_color("font_hover_color", "Button", Pal.UI_TITLE)
	t.set_color("font_pressed_color", "Button", Pal.UI_TITLE)
	t.set_color("font_disabled_color", "Button", Pal.UI_LOCKED)
	t.set_color("font_outline_color", "Button", Pal.OUTLINE)
	t.set_constant("outline_size", "Button", 3)
	t.set_stylebox("panel", "Panel", _sb(Pal.UI_PANEL, Pal.UI_GOLD, 3, 12))
	t.set_stylebox("panel", "PanelContainer", _sb(Pal.UI_PANEL, Pal.UI_GOLD, 3, 12, 12))
	t.set_stylebox("normal", "LineEdit", _sb(Pal.UI_PAPER, Pal.UI_WOOD, 2, 6, 6))
	t.set_stylebox("focus", "LineEdit", _sb(Pal.UI_PAPER, Pal.UI_GOLD, 2, 6, 6))
	t.set_color("font_color", "LineEdit", Pal.UI_INK)
	t.set_color("caret_color", "LineEdit", Pal.UI_INK)
	t.set_constant("caret_width", "LineEdit", 3)  # 1px mảnh, canvas thu nhỏ trên điện thoại là mất
	t.set_color("font_placeholder_color", "LineEdit", Pal.shade(Pal.UI_PAPER))
	t.set_color("font_color", "Label", Pal.UI_TEXT)
	t.set_color("default_color", "RichTextLabel", Pal.UI_TEXT)
	t.set_font("normal_font", "RichTextLabel", font)
	t.set_font("bold_font", "RichTextLabel", title_font)
	t.set_font("italics_font", "RichTextLabel", font)
	t.set_font_size("normal_font_size", "RichTextLabel", 18)
	t.set_font_size("bold_font_size", "RichTextLabel", 19)
	t.set_font_size("italics_font_size", "RichTextLabel", 17)
	t.set_stylebox("panel", "TabContainer", _sb(Pal.UI_PANEL, wood, 2, 8))
	t.set_stylebox("tab_selected", "TabContainer", _sb(wood_l, Pal.UI_GOLD, 2, 6, 6))
	t.set_stylebox("tab_unselected", "TabContainer", _sb(wood, Pal.shade(wood), 2, 6, 6))
	t.set_stylebox("tab_hovered", "TabContainer", _sb(wood_l, Pal.UI_GOLD, 2, 6, 6))
	t.set_color("font_selected_color", "TabContainer", Pal.UI_TITLE)
	t.set_color("font_unselected_color", "TabContainer", Pal.UI_TEXT)
	t.set_color("font_hovered_color", "TabContainer", Pal.UI_TITLE)
	t.set_font_size("font_size", "TabContainer", 20)
	t.set_stylebox("normal", "OptionButton", _sb(wood, Pal.UI_GOLD, 2, 8, 6))
	t.set_stylebox("hover", "OptionButton", _sb(wood_l, Pal.UI_GOLD, 2, 8, 6))
	t.set_stylebox("pressed", "OptionButton", _sb(Pal.shade(wood), Pal.UI_TITLE, 2, 8, 6))
	t.set_stylebox("focus", "OptionButton", StyleBoxEmpty.new())
	t.set_color("font_color", "OptionButton", Pal.UI_TEXT)
	t.set_stylebox("panel", "PopupMenu", _sb(Pal.UI_PANEL_SOLID, Pal.UI_GOLD, 2, 6))
	t.set_color("font_color", "PopupMenu", Pal.UI_TEXT)
	t.set_color("font_hover_color", "PopupMenu", Pal.UI_TITLE)
	t.set_stylebox("background", "ProgressBar", _sb(Pal.UI_PANEL_SOLID, Pal.OUTLINE, 1, 4, 0))
	t.set_stylebox("fill", "ProgressBar", _sb(Pal.UI_HP, Color(0, 0, 0, 0), 0, 4, 0))
	# thanh cuộn to: canvas 1280×720 thu nhỏ trên điện thoại (~0,55 dp/px) → thanh mặc định chỉ ~4 dp, gần như không
	# bấm trúng. Rộng 26 px, cục kéo dài tối thiểu 56 px. (Kéo thẳng trên danh sách cũng cuộn: ui/drag_scroll.gd)
	var track := _sb(Color(0, 0, 0, 0.35), Color(0, 0, 0, 0), 0, 8, 0)
	track.content_margin_left = 13
	track.content_margin_right = 13
	track.content_margin_top = 2
	track.content_margin_bottom = 2
	t.set_stylebox("scroll", "VScrollBar", track)
	t.set_stylebox("scroll_focus", "VScrollBar", track)
	for st in [["grabber", Color(Pal.UI_GOLD, 0.75)], ["grabber_highlight", Color(Pal.UI_GOLD, 0.95)], ["grabber_pressed", Pal.UI_TITLE]]:
		var g := _sb(st[1], Pal.OUTLINE, 2, 8, 0)
		g.content_margin_left = 13
		g.content_margin_right = 13
		g.content_margin_top = 28
		g.content_margin_bottom = 28
		t.set_stylebox(st[0], "VScrollBar", g)
	var pd := UI.ui_box("ui_panel_dark", 22)
	if pd != null:
		t.set_stylebox("panel", "Panel", pd)
		t.set_stylebox("panel", "PanelContainer", pd)
	t.set_constant("separation", "VBoxContainer", 8)
	t.set_constant("separation", "HBoxContainer", 8)
	t.set_constant("h_separation", "GridContainer", 6)
	t.set_constant("v_separation", "GridContainer", 6)
	if UI.ui_tex("ui_button_disabled") != null:
		t.set_color("font_disabled_color", "Button", Color("#D8D2C4"))  # chữ sáng trên nút xám khoá
	return t


## Hộp giấy cổ (chữ mực) — dùng cho lời thoại NPC, chi tiết vật phẩm. Có ảnh `ui_panel` thì dùng khung gỗ + giấy.
func paper_box() -> StyleBox:
	var p := UI.ui_box("ui_panel", 24)
	return p if p != null else _sb(Pal.UI_PAPER, Pal.UI_WOOD, 3, 8, 10)


## Nút 9-slice từ ảnh (lề nội dung 14 ngang / 8 dọc; `down` = dịch chữ xuống khi nhấn).
func _tex_box(name: String, mod: Color, down := 0) -> StyleBox:
	var t := UI.ui_tex(name)
	if t == null:
		return null
	var sb := StyleBoxTexture.new()
	sb.texture = t
	sb.texture_margin_left = 24
	sb.texture_margin_top = 24
	sb.texture_margin_right = 24
	sb.texture_margin_bottom = 24
	sb.content_margin_left = 10
	sb.content_margin_right = 10
	sb.content_margin_top = 4 + down
	sb.content_margin_bottom = 4 - down
	sb.modulate_color = mod
	return sb
