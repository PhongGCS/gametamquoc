extends VBoxContainer
## Chợ giao dịch: xem/mua tin đăng, quản lý tin của mình, đăng bán từ túi.

const ItemSlot := preload("res://scripts/ui/item_slot.gd")
const KINDS := ["", "weapon", "armor", "helmet", "boots", "ring", "mount", "material", "consumable"]

var tabs: TabContainer
var kind_opt: OptionButton
var search: LineEdit
var browse_list: VBoxContainer
var mine_list: VBoxContainer
var sell_grid: GridContainer
var sell_info: RichTextLabel
var qty_edit: LineEdit
var price_edit: LineEdit
var sel := -1


func _init() -> void:
	size_flags_vertical = Control.SIZE_EXPAND_FILL


func _ready() -> void:
	tabs = TabContainer.new()
	tabs.size_flags_vertical = Control.SIZE_EXPAND_FILL
	add_child(tabs)
	# --- Mua
	var buy := UI.vbox()
	buy.name = "Mua"
	tabs.add_child(buy)
	var fh := UI.hbox()
	buy.add_child(fh)
	kind_opt = OptionButton.new()
	kind_opt.custom_minimum_size = Vector2(180, 48)
	for k in KINDS:
		kind_opt.add_item("Tất cả" if k == "" else str(G.KIND_NAMES.get(k, k)))
	fh.add_child(kind_opt)
	search = LineEdit.new()
	search.placeholder_text = "Tìm tên vật phẩm..."
	search.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	search.custom_minimum_size = Vector2(0, 48)
	search.text_submitted.connect(func(_s): query())
	fh.add_child(search)
	fh.add_child(UI.btn("Tìm", query, 100))
	browse_list = UI.vbox(6)
	buy.add_child(UI.scroll(browse_list))
	# --- Của tôi
	var mine := UI.vbox()
	mine.name = "Tin của tôi"
	tabs.add_child(mine)
	mine_list = UI.vbox(6)
	mine.add_child(UI.scroll(mine_list))
	# --- Đăng bán
	var sell := UI.hbox(12)
	sell.name = "Đăng bán"
	tabs.add_child(sell)
	sell_grid = GridContainer.new()
	sell_grid.columns = 6
	sell.add_child(UI.scroll(sell_grid))
	var r := UI.vbox()
	r.custom_minimum_size = Vector2(320, 0)
	sell.add_child(r)
	sell_info = UI.rich("Chọn vật phẩm trong túi.")
	r.add_child(sell_info)
	var qh := UI.hbox()
	qh.add_child(UI.field_label("Số lượng", 18, 110))
	qty_edit = UI.num_edit(1)
	qh.add_child(qty_edit)
	r.add_child(qh)
	var ph := UI.hbox()
	ph.add_child(UI.field_label("Giá (vàng)", 18, 110))
	price_edit = UI.num_edit(100)
	ph.add_child(price_edit)
	r.add_child(ph)
	r.add_child(UI.label("Chợ thu thuế %d%% khi bán được." % int(G.defs.get("market_tax_pct", 5)), 15, Pal.UI_TEXT_DIM))
	r.add_child(UI.btn("Đăng bán", _list_item, 180))
	query()
	refresh()


func query() -> void:
	var d := {}
	var k: String = KINDS[kind_opt.selected] if kind_opt.selected >= 0 else ""
	if k != "":
		d["kind"] = k
	if search.text.strip_edges() != "":
		d["q"] = search.text.strip_edges()
	Net.send("market_query", d)


func refresh() -> void:
	if browse_list == null:
		return
	UI.clear(browse_list)
	var me_name := str(G.me.get("name", ""))
	for l in G.market.get("listings", []):
		if l is Dictionary:
			_listing_row(browse_list, l, str(l.get("seller", "")) == me_name)
	if browse_list.get_child_count() == 0:
		browse_list.add_child(UI.label("Chưa có tin đăng nào.", 18, Pal.UI_TEXT_DIM))
	UI.clear(mine_list)
	for l in G.market.get("mine", []):
		if l is Dictionary:
			_listing_row(mine_list, l, true)
	if mine_list.get_child_count() == 0:
		mine_list.add_child(UI.label("Bạn chưa đăng bán gì (tối đa 10 tin).", 18, Pal.UI_TEXT_DIM))
	var b := G.bag()
	while sell_grid.get_child_count() < max(30, b.size()):
		var sl := ItemSlot.new()
		sl.custom_minimum_size = Vector2(64, 64)
		sl.pressed.connect(_pick.bind(sell_grid.get_child_count()))
		sell_grid.add_child(sl)
	for i in sell_grid.get_child_count():
		var s = sell_grid.get_child(i)
		s.set_stack(b[i] if i < b.size() else null)
		s.selected = i == sel
	var st = b[sel] if sel >= 0 and sel < b.size() else null
	sell_info.text = G.item_detail_text(st) if st is Dictionary else "Chọn vật phẩm trong túi."


func _listing_row(parent: Control, l: Dictionary, mine: bool) -> void:
	var p := UI.row_panel()
	var h := UI.hbox(10)
	p.add_child(h)
	var st = l.get("item", {})
	h.add_child(ItemSlot.new(st if st is Dictionary else null))
	h.add_child(UI.rich("[b]%s[/b]\n[color=#B9A27E]Người bán: %s[/color]" % [G.stack_label(st), str(l.get("seller", ""))]))
	h.add_child(UI.field_label("%d vàng" % int(l.get("price", 0)), 20, 0.0, Pal.UI_TITLE))
	var lid := int(l.get("id", 0))
	if mine:
		h.add_child(UI.btn("Huỷ tin", func(): Net.send("market_cancel", {"id": lid}); query(), 120))
	else:
		h.add_child(UI.btn("Mua", func(): Net.send("market_buy", {"id": lid}); query(), 100))
	parent.add_child(p)


func _pick(i: int) -> void:
	sel = i
	var b := G.bag()
	if i < b.size() and b[i] is Dictionary:
		qty_edit.text = str(int(b[i].get("qty", 1)))
		price_edit.text = str(max(1, int(G.item_def(b[i].get("item", "")).get("price", 4)) / 2))
	refresh()


func _list_item() -> void:
	var b := G.bag()
	if sel < 0 or sel >= b.size() or not (b[sel] is Dictionary):
		sell_info.text = "[color=#E5735C]Hãy chọn một vật phẩm trong túi bên trái trước.[/color]"
		return
	var sv := G.service_npc("market")
	if not sv[1]:
		if sv[0] == null:
			sell_info.text = "[color=#E5735C]Map này không có Thương nhân. Hãy về Thành Trác Quận để đăng bán.[/color]"
		else:
			sell_info.text = "[color=#E5735C]Phải đứng gần %s mới đăng bán được.[/color] Đang tự đi tới đó…" % str(sv[0].get("name", "Thương nhân"))
			if G.world:
				G.world.go_to_npc(str(sv[0].get("id", "")))
			var n: Node = self
			while n and not n.has_method("close"):
				n = n.get_parent()
			if n:
				n.close()
		return
	var q: int = clamp(UI.to_int(qty_edit, 1), 1, int(b[sel].get("qty", 1)))
	var price: int = max(1, UI.to_int(price_edit, 1))
	Net.send("market_list", {"slot": sel, "qty": q, "price": price})
	sel = -1
	query()
