extends VBoxContainer
## Kho gửi đồ: chạm ô trong túi để gửi cả chồng, chạm ô trong kho để rút về.

const ItemSlot := preload("res://scripts/ui/item_slot.gd")

var bag_grid: GridContainer
var st_grid: GridContainer


func _init() -> void:
	size_flags_vertical = Control.SIZE_EXPAND_FILL


func _ready() -> void:
	add_child(UI.label("Chạm vật phẩm trong túi để gửi vào kho, chạm vật phẩm trong kho để rút ra.", 16, Pal.UI_TEXT_DIM))
	var h := UI.hbox(16)
	h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	add_child(h)
	var l := UI.vbox()
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(l)
	l.add_child(UI.label("Túi đồ", 18, Pal.UI_TITLE))
	bag_grid = GridContainer.new()
	bag_grid.columns = 6
	l.add_child(UI.scroll(bag_grid))
	var r := UI.vbox()
	r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(r)
	r.add_child(UI.label("Kho (40 ô)", 18, Pal.UI_TITLE))
	st_grid = GridContainer.new()
	st_grid.columns = 6
	r.add_child(UI.scroll(st_grid))
	refresh()


func _fill(grid: GridContainer, arr: Array, n: int, cb: Callable) -> void:
	while grid.get_child_count() < n:
		var sl := ItemSlot.new()
		sl.custom_minimum_size = Vector2(64, 64)
		sl.pressed.connect(cb.bind(grid.get_child_count()))
		grid.add_child(sl)
	for i in grid.get_child_count():
		grid.get_child(i).set_stack(arr[i] if i < arr.size() else null)


func refresh() -> void:
	if bag_grid == null:
		return
	var b := G.bag()
	var s = G.me.get("storage", [])
	if not (s is Array):
		s = []
	_fill(bag_grid, b, max(30, b.size()), _put)
	_fill(st_grid, s, max(40, s.size()), _take)


func _put(i: int) -> void:
	var b := G.bag()
	if i < b.size() and b[i] is Dictionary:
		Net.send("storage_put", {"slot": i, "qty": int(b[i].get("qty", 1))})


func _take(i: int) -> void:
	var s = G.me.get("storage", [])
	if s is Array and i < s.size() and s[i] is Dictionary:
		Net.send("storage_take", {"slot": i, "qty": int(s[i].get("qty", 1))})
