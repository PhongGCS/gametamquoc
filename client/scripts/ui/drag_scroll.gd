extends Node
## Kéo để cuộn cho ScrollContainer / RichTextLabel (UI.scroll tự gắn; chỗ khác gắn bằng UI.drag_scroll(control)).
## Bấm giữ ở BẤT KỲ đâu trong vùng (kể cả trên nút / ô đồ) rồi kéo lên xuống → cuộn; thả tay còn trôi theo quán tính.
## Kéo quá DEADZONE thì nút bên dưới không bị bấm nhầm khi thả tay.
## Lý do: Godot tự kéo được chỉ trên máy có màn cảm ứng VÀ khi bấm vào chỗ trống (nút giữ sự kiện cho riêng nó) →
## máy tính kéo chuột không cuộn, điện thoại kéo trên danh sách nút / ô đồ cũng không cuộn.
## Cách làm: _input (chạy TRƯỚC GUI) thấy cú bấm trong vùng → móc tín hiệu gui_input của mọi control con; GUI gửi cú bấm
## cho control trên cùng → biết cú bấm thuộc danh sách này (không phải cửa sổ đè lên, không phải danh sách lồng bên trong).

const DEADZONE := 10.0  # px (toạ độ của danh sách) trước khi tính là kéo
const FRICTION := 4.0  # quán tính giảm e lần mỗi 1/FRICTION giây
const MIN_FLING := 60.0  # px/s — chậm hơn thì thả tay là dừng
const MAX_FLING := 5000.0
const META := "drag_scroll"
const FAKE_DEVICE := 0x7D5C  # sự kiện giả do chính file này gửi (huỷ cú bấm của nút) — mọi DragScroll bỏ qua
const FAR := Vector2(-100000, -100000)

var target: Control
var bar: VScrollBar
var _armed := false  # vừa có cú bấm trong vùng, chờ GUI cho biết control nào nhận
var _down := false
var _drag := false
var _press := Vector2.ZERO  # vị trí bấm (toạ độ như _input nhận)
var _start_y := 0.0
var _start_v := 0.0
var _last_y := 0.0
var _last_t := 0
var _vel := 0.0  # px/s, dương = cuộn xuống
var _pos := 0.0  # vị trí cuộn (số thực) khi đang trôi
var _hooked := {}  # instance id control con đã móc gui_input


func _init(t: Control = null) -> void:
	target = t


func _ready() -> void:
	if target == null:
		target = get_parent() as Control
	if target == null:
		return
	target.set_meta(META, true)
	if target is ScrollContainer:
		# tắt kiểu kéo có sẵn của Godot (chỉ chạy trên máy cảm ứng) cho khỏi cuộn hai lần
		(target as ScrollContainer).scroll_deadzone = 1 << 20
		bar = (target as ScrollContainer).get_v_scroll_bar()
	elif target is RichTextLabel:
		bar = (target as RichTextLabel).get_v_scroll_bar()
	set_process(false)


func _local(p: Vector2) -> Vector2:
	return target.get_global_transform_with_canvas().affine_inverse() * p


func _input(e: InputEvent) -> void:
	if target == null or bar == null or e.device == FAKE_DEVICE:
		return
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed:
			_armed = false
			_down = false
			_drag = false
			# nội dung ngắn hơn khung (không cuộn được) → không bắt, nút bấm như thường
			if target.is_visible_in_tree() and bar.max_value - bar.page > 0.5 \
					and Rect2(Vector2.ZERO, target.size).has_point(_local(e.position)):
				_vel = 0.0  # chạm khi đang trôi → dừng
				set_process(false)
				_press = e.position
				_armed = true
				_hook(target)
		elif _down:
			_down = false
			_armed = false
			if _drag:
				_drag = false
				get_viewport().set_input_as_handled()  # nút dưới tay không nhận cú thả này → không bấm nhầm
				_send_far.call_deferred(e)
				if Time.get_ticks_msec() - _last_t > 90:
					_vel = 0.0  # giữ yên tay rồi mới thả → không trôi
				if absf(_vel) >= MIN_FLING:
					_vel = clampf(_vel, -MAX_FLING, MAX_FLING)
					_pos = bar.value
					set_process(true)
	elif e is InputEventMouseMotion and _down:
		var p := _local(e.position)
		if not _drag:
			var d := p - _local(_press)
			if absf(d.y) < DEADZONE and absf(d.x) < DEADZONE:
				return
			if absf(d.x) > absf(d.y):
				_down = false  # kéo ngang (thanh trượt…) → không phải cuộn
				return
			_drag = true
			# nút đang bị giữ chỉ biết tay đã rời nó qua sự kiện di chuyển (mà từ giờ bị chặn) → báo "tay ở rất xa":
			# nút hết sáng, thả tay sẽ không phát `pressed`
			var far := InputEventMouseMotion.new()
			far.button_mask = MOUSE_BUTTON_MASK_LEFT
			_send_far.call_deferred(far)
			_start_y = p.y
			_start_v = bar.value
			_last_y = p.y
			_last_t = Time.get_ticks_msec()
			_vel = 0.0
		var now := Time.get_ticks_msec()
		var dt := (now - _last_t) / 1000.0
		if dt > 0.0:
			var v := (_last_y - p.y) / dt
			_vel = v if dt > 0.1 else lerpf(_vel, v, 0.5)
			_last_y = p.y
			_last_t = now
		bar.value = _start_v + (_start_y - p.y)
		get_viewport().set_input_as_handled()


## Móc gui_input của target + mọi control con (danh sách đổi nội dung liên tục → móc lại ở mỗi cú bấm, bỏ qua cái đã móc).
func _hook(n: Node) -> void:
	if n == target and _hooked.size() > 3000:
		for id in _hooked.keys():
			if not is_instance_id_valid(id):
				_hooked.erase(id)  # control con đã bị xoá (danh sách dựng lại)
	if n is Control:
		var id := n.get_instance_id()
		if not _hooked.has(id):
			_hooked[id] = true
			(n as Control).gui_input.connect(_on_gui.bind(n))
	for c in n.get_children(true):
		_hook(c)


func _on_gui(e: InputEvent, c: Control) -> void:
	if not _armed or not (e is InputEventMouseButton) or not e.pressed or e.button_index != MOUSE_BUTTON_LEFT:
		return
	_armed = false
	if c == bar or bar.is_ancestor_of(c):
		return  # bấm vào thanh cuộn: để thanh cuộn tự xử lý
	# danh sách lồng bên trong có kéo-cuộn riêng → để nó lo
	var n: Node = c
	while n != null and n != target:
		if n is Control and n.has_meta(META):
			return
		n = n.get_parent()
	if n != target:
		return
	_down = true
	_drag = false


## Gửi bản sao sự kiện ở rất xa cho GUI: cú di chuyển (lúc bắt đầu kéo) → nút đang bị giữ thôi "đang nhấn trong nút";
## cú thả (lúc thả tay) → nút bỏ trạng thái nhấn mà không phát `pressed`.
func _send_far(e: InputEventMouse) -> void:
	if not is_inside_tree():
		return
	var r := e.duplicate() as InputEventMouse
	r.device = FAKE_DEVICE
	r.position = FAR
	r.global_position = FAR
	get_viewport().push_input(r, true)


func _process(delta: float) -> void:
	if _down or absf(_vel) < 15.0 or bar == null:
		_vel = 0.0
		set_process(false)
		return
	_pos += _vel * delta
	var lo := bar.min_value
	var hi := bar.max_value - bar.page
	if _pos <= lo or _pos >= hi:
		_pos = clampf(_pos, lo, maxf(lo, hi))
		_vel = 0.0
	bar.value = _pos
	_vel *= exp(-FRICTION * delta)
