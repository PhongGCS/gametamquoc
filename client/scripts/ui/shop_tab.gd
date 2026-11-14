extends VBoxContainer
## Cửa hàng NPC: mua (defs.shops[npc_id]) hoặc bán vật phẩm trong túi (giá = price/4).

const ItemSlot := preload("res://scripts/ui/item_slot.gd")

var npc_id := ""
var mode := "buy"
var list: VBoxContainer
var grid: GridContainer
var info: RichTextLabel
var qty_edit: LineEdit
var sell_btn: Button
var sel := -1
var gold_label: Label


func _init(nid := "", m := "buy") -> void:
	npc_id = nid
	mode = m
	size_flags_vertical = Control.SIZE_EXPAND_FILL


func _ready() -> void:
	gold_label = UI.label("", 18, Pal.UI_TITLE)
	add_child(gold_label)
	if mode == "buy":
		list = UI.vbox(6)
		add_child(UI.scroll(list))
		_build_buy()
	else:
		var h := UI.hbox(12)
		h.size_flags_vertical = Control.SIZE_EXPAND_FILL
		add_child(h)
		grid = GridContainer.new()
		grid.columns = 8
		var sc := UI.scroll(grid)
		h.add_child(sc)
		var right := UI.vbox()
		right.custom_minimum_size = Vector2(300, 0)
		h.add_child(right)
		info = UI.rich("Chọn vật phẩm để bán.")
		right.add_child(info)
		var qh := UI.hbox()
		qh.add_child(UI.field_label("Số lượng:"))
		qty_edit = UI.num_edit(1)
		qh.add_child(qty_edit)
		right.add_child(qh)
		sell_btn = UI.btn("Bán", _sell, 160)
		right.add_child(sell_btn)
	refresh()


func _build_buy() -> void:
	var items = G.defs.get("shops", {}).get(npc_id, [])
	if not (items is Array):
		items = []
	for id in items:
		var d := G.item_def(id)
		if int(d.get("tier", 0)) > 0 and d.get("cls") is String and str(d.get("cls")) != str(G.me.get("cls", "")):
			continue  # đồ trang bị mới của hệ khác: ẩn cho gọn danh sách thợ rèn
		var p := UI.row_panel()
		var h := UI.hbox(12)
		p.add_child(h)
		var sl := ItemSlot.new({"item": id, "qty": 1, "plus": 0})
		h.add_child(sl)
		var bb := G.item_detail_text({"item": id, "qty": 1, "plus": 0})
		var r := UI.rich(bb)
		h.add_child(r)
		var q := UI.num_edit(1, 80)
		var stack := int(d.get("stack", 1))
		q.visible = stack > 1
		h.add_child(q)
		var price := int(d.get("price", 0))
		h.add_child(UI.btn("Mua\n%d vàng" % price, func(): Net.send("shop_buy", {"shop": npc_id, "item": id, "qty": clamp(UI.to_int(q, 1), 1, 999)}), 130, 64))
		list.add_child(p)
	if list.get_child_count() == 0:
		list.add_child(UI.label("Cửa hàng chưa có hàng nào hợp với hệ của bạn.", 18, Pal.UI_TEXT_DIM))


func refresh() -> void:
	if gold_label == null:
		return
	gold_label.text = "Vàng: %d" % int(G.me.get("gold", 0))
	if mode != "sell":
		return
	var b := G.bag()
	while grid.get_child_count() < max(30, b.size()):
		var sl := ItemSlot.new()
		sl.pressed.connect(_pick.bind(grid.get_child_count()))
		grid.add_child(sl)
	for i in grid.get_child_count():
		var s = grid.get_child(i)
		s.set_stack(b[i] if i < b.size() else null)
		s.selected = i == sel
		s.queue_redraw()
	var st = b[sel] if sel >= 0 and sel < b.size() else null
	if st is Dictionary:
		var each := int(G.item_def(st.get("item", "")).get("price", 0)) / 4
		info.text = G.item_detail_text(st) + "\n[color=#FFD34D]Bán: %d vàng / cái[/color]" % each
		sell_btn.disabled = false
	else:
		info.text = "Chọn vật phẩm để bán."
		sell_btn.disabled = true


func _pick(i: int) -> void:
	sel = i
	var b := G.bag()
	if i < b.size() and b[i] is Dictionary:
		qty_edit.text = str(int(b[i].get("qty", 1)))
	refresh()


func _sell() -> void:
	var b := G.bag()
	if sel < 0 or sel >= b.size() or not (b[sel] is Dictionary):
		return
	var q: int = clamp(UI.to_int(qty_edit, 1), 1, int(b[sel].get("qty", 1)))
	Net.send("shop_sell", {"slot": sel, "qty": q})
