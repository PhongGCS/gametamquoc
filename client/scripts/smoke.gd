extends Node
## Chạy thử headless không cần server: `Godot --headless --path client -- --smoke`
## Bơm message giả theo PROTOCOL.md, mở mọi cửa sổ, bắn mọi loại hiệu ứng rồi thoát. In "SMOKE OK" nếu xong.

var main = null


func _emit(d: Dictionary) -> void:
	Net.message.emit(str(d.get("t", "")), d)


func _wait(sec: float) -> void:
	await get_tree().create_timer(sec).timeout


func run(m) -> void:
	main = m
	print("SMOKE start")
	_emit({"t": "welcome", "id": 1, "defs": FakeData.defs(), "map": FakeData.map(), "maps": FakeData.maps()})
	await _wait(0.1)
	for cls in ["chien"]:
		_emit(FakeData.me(cls))
	for i in 6:
		_emit(FakeData.snap(i * 0.1))
		await _wait(0.1)
	var w = G.world
	assert(w != null, "world not created")
	# hiệu ứng
	for sk in ["c_basic", "c_1", "c_2", "c_3", "c_4", "m_basic", "m_1", "m_2", "m_3", "m_4", "k_basic", "k_2", "k_4", "mon_atk", "boss_slam"]:
		_emit({"t": "fx", "k": "skill", "src": 1 if sk.begins_with("c") else (104 if sk.begins_with("boss") else 2), "skill": sk, "x": 1500, "y": 1450, "tid": 101})
	_emit({"t": "fx", "k": "dmg", "id": 101, "v": 123, "crit": true, "heal": false})
	_emit({"t": "fx", "k": "dmg", "id": 1, "v": 40, "crit": false, "heal": false})
	_emit({"t": "fx", "k": "dmg", "id": 1, "v": 60, "crit": false, "heal": true})
	_emit({"t": "fx", "k": "miss", "id": 101})
	_emit({"t": "fx", "k": "lvup", "id": 1})
	# thanh kỹ năng + auto battle (docs/AUTO_BATTLE.md)
	var h2 = G.hud
	assert(h2.skill_bar.slot_skills().size() == 4, "skill bar slots")
	h2.skill_bar.press_slot(0)
	_emit({"t": "cast_res", "req": 1, "skill": "c_1", "ok": false, "reason": "mp", "msg": "Không đủ nội lực", "ms": 0})
	_emit({"t": "cast_res", "req": 2, "skill": "c_1", "ok": true, "cd": 5000, "mp": 10})
	h2.auto.set_enabled(true)
	await _wait(0.5)
	print("SMOKE auto status=%s target=%d" % [h2.auto.status, w.target_id])
	h2.auto.set_enabled(false)
	_emit({"t": "toast", "msg": "Thử thông báo", "kind": "good"})
	_emit({"t": "loot", "items": [["quang_sat", 2]], "gold": 15})
	_emit({"t": "chat", "ch": "world", "from": "A", "text": "Xin chào [b]"})
	_emit({"t": "chat", "ch": "guild", "from": "B", "text": "Bang ơi"})
	if not w.entities.has(G.my_id):  # snap giả dạng dict không tạo entity → tự thêm nhân vật mình để thử bong bóng
		var ev0 = load("res://scripts/entity_view.gd").new()
		ev0.setup_from({"id": G.my_id, "k": "p", "x": 1600, "y": 1300, "n": str(G.me.get("name", "")), "lv": 6, "c": "chien", "s": "nu", "g": "Đào Viên"})
		ev0.position = Vector2(1600, 1300)
		w.ysort.add_child(ev0)
		w.entities[G.my_id] = ev0
	# trang bị nhìn thấy (ent.gear): ghép lớp 3 hệ, cưỡi ngựa, chết, phẩm thiếu ảnh → sheet gốc, nữ → sheet gốc
	var gears := [["chien", "nam", {"w": "dao_p3", "a": 3, "h": 3, "r": "#4AA3FF"}, "atk", "side", null],
		["muu", "nam", {"w": "truong_p2", "a": 1, "h": 1, "r": "#B36BFF"}, "walk", "up", null],
		["cung", "nam", {"w": "no_p4", "a": 1, "r": "#FF9A2E"}, "walk", "side", "ngua_nau"],
		["chien", "nam", {"w": "thuong_p1", "a": 2, "h": 4}, "dead", "down", null],
		["cung", "nu", {"a": 1, "h": 1}, "gather", "down", null]]
	for i in gears.size():
		var g: Array = gears[i]
		var gv = load("res://scripts/entity_view.gd").new()
		gv.setup_from({"id": 900 + i, "k": "p", "x": 1480 + i * 50, "y": 1360, "n": "G%d" % i, "lv": 30, "c": g[0], "s": g[1],
			"gear": g[2], "a": g[3], "d": g[4], "f": -1, "m": g[5]})
		w.ysort.add_child(gv)
		w.entities[900 + i] = gv
	_emit({"t": "ent", "e": [{"id": 900, "k": "p", "n": "G0", "lv": 30, "c": "chien", "s": "nam", "m": null}]})
	assert(not w.entities[900].info.has("gear"), "ent without gear must clear gear")
	# trang bị v2 (bộ v1 đã bỏ): thân 2 giới, lớp đồ có ảnh (lùi phẩm thấp hơn nếu thiếu), vũ khí theo hệ khi chưa cầm
	for gd in ["nam", "nu"]:
		for d in ["down", "side", "up"]:
			assert(SpriteSheets.tex("hero_g2_body_%s_%s" % [gd, d]) != null, "thân v2 %s %s" % [gd, d])
	assert(GearDraw._v2_tex("armor", "chien", "nam", 3, "side") != null, "giáp v2 chien nam p3")
	assert(GearDraw._v2_tex("helmet", "muu", "nu", 6, "up") != null, "mũ v2 muu nu p6")
	assert(GearDraw._weapon_plan("chien", "dao_p3", 1, "side").weapon != null, "vũ khí đao p3")
	assert(GearDraw._weapon_plan("chien", "cung_p1", 1, "down").wtype == "cung", "vũ khí cung p1")
	await _wait(0.3)
	print("SMOKE gear ok")
	_emit({"t": "chat", "ch": "near", "from": str(G.me.get("name", "")), "eid": G.my_id, "text": "Chào mọi người, hôm nay đi đánh boss Trình Viễn Chí không? Ai đi thì vào tổ đội nhé!"})
	_emit({"t": "chat", "ch": "pm", "from": "B", "to": str(G.me.get("name", "")), "text": "Nhắn riêng nè"})
	_emit({"t": "chat", "ch": "pm", "from": str(G.me.get("name", "")), "to": "B", "text": "Ừ"})
	var mev = w.entities.get(G.my_id)
	assert(mev != null and mev.bubble_t > 0.0, "chat bubble not shown")
	assert(G.last_pm_from == "B" and G.pm_unread == 1, "pm unread/last_pm_from")
	G.hud.open_panel("chat", "B")
	await _wait(0.2)
	assert(G.hud.current_panel.ch == "pm" and G.hud.current_panel.to_input.text == "B", "chat panel pm tab")
	G.hud.current_panel.input.text = "/r xin chào"
	G.hud.current_panel._send()
	print("SMOKE chat bubble=%s pm_unread=%d" % [mev != null and mev.bubble_t > 0.0, G.pm_unread])
	_emit({"t": "market", "listings": [{"id": 1, "seller": "X", "item": {"item": "dao_sat", "qty": 1, "plus": 2}, "price": 500}],
		"mine": [{"id": 2, "seller": "TuongQuan", "item": {"item": "quang_sat", "qty": 5, "plus": 0}, "price": 50}]})
	_emit({"t": "guild_info", "name": "Đào Viên", "leader": "TuongQuan", "lv": 2, "exp": 1500, "exp_next": 3000, "notice": "Kết nghĩa!",
		"members": [{"name": "TuongQuan", "rank": "leader", "contrib": 100, "online": true, "lv": 6}, {"name": "B", "rank": "member", "contrib": 5, "online": false, "lv": 3}],
		"applicants": ["C"]})
	_emit({"t": "guild_list", "list": [{"name": "Đào Viên", "lv": 2, "members": 2, "leader": "TuongQuan"}]})
	# PK: nút PK (đếm ngược), tên cam/đỏ, khung mục tiêu, thành Trác Quận = không đánh được người, AUTO chỉ đánh quái
	# đặt lại mốc đếm ngược ngay trước khi kiểm (các bước trên có thể đã quá 3 s)
	G.me["pk"] = {"on": true, "active": false, "ready_ms": 3000, "lock_ms": 0, "pts": 1, "red": false, "killed_by": null}
	G.me_time = Time.get_ticks_msec()
	G.hud._update_pk_btn()
	assert(G.hud.pk_btn.sub.ends_with("s"), "pk countdown")
	var pkme := FakeData.me("chien")
	pkme["pk"] = {"on": true, "active": true, "ready_ms": 0, "lock_ms": 20000, "pts": 3, "red": true, "killed_by": "QuanSu"}
	_emit(pkme)
	G.hud._update_pk_btn()
	assert(G.hud.pk_btn.sub == "BẬT" and G.hud.pk_safe_lbl.visible, "pk on + safe zone label")
	if w.entities.has(2):
		w.set_target(2)
		assert(not w.pk_can_attack(2), "no PvP in town")
		G.hud.target_frame.queue_redraw()
		await _wait(0.1)
	h2.auto.set_enabled(true)
	await _wait(0.3)
	assert(w.target_id == -1 or w.entities[w.target_id].kind == "m", "AUTO targeted a player")
	h2.auto.set_enabled(false)
	_emit(FakeData.me("chien"))
	# kỹ năng + chạm
	w.cast("c_basic")
	w.cast("c_2")
	w.cast("c_3")
	w._tap(Vector2(1450, 1410))
	w._tap(Vector2(1620, 1320))
	w._tap(Vector2(2500, 2000))
	w.go_to_npc("tap_hoa")
	await _wait(0.4)
	# mọi cửa sổ
	var hud = G.hud
	for p in ["inventory", "skills", "quests", "chat", "market", "guild", "channels", "worldmap"]:
		hud.open_panel(p)
		await _wait(0.15)
	# Sử Ký: hội thoại nhiều người, câu hỏi, sách, hộ tống
	G.defs["su_ky"] = {"points": {}, "escorts": {"esc_t": {"who": "dân chạy loạn", "map": G.map_id(), "from": [1500, 1400], "to": [1900, 1400]}},
		"choices": {"ch_t": {"question": "Ba anh em thề gì?", "options": ["A", "B", "C"]}},
		"codex": [{"id": "sk_184", "year": 184, "title": "Khăn Vàng"}, {"id": "sk_185", "year": 185, "title": "?"}]}
	G.defs["quests"]["sk_t"] = {"name": "Thử", "npc": "luu_bi", "kind": "choose", "target": "ch_t", "count": 1, "year": 184, "qtype": "chinh_su"}
	_emit({"t": "quest_story", "quest": "sk_t", "npc": "luu_bi", "name": "Lưu Bị", "text": "(Trương Phi) Đi thôi!", "portrait": "luu_bi",
		"lines": [{"speaker": "chu_tuan", "name": "Chu Tuấn", "text": "Giặc đến!", "portrait": "chu_tuan"}, {"speaker": "x", "name": "X", "text": "…", "portrait": "x"}]})
	await _wait(0.15)
	hud.current_panel._next()
	hud.open_panel("choose", {"quest": "sk_t"})
	await _wait(0.1)
	_emit({"t": "quest_choose_res", "quest": "sk_t", "ok": false, "explain": "Sai rồi"})
	hud.open_panel("codex")
	_emit({"t": "codex_list", "pages": [{"id": "sk_184", "year": 184, "title": "Khăn Vàng", "open": true}]})
	_emit({"t": "codex_unlock", "id": "sk_185", "year": 185, "title": "Thử"})
	_emit({"t": "codex_page", "id": "sk_184", "year": 184, "title": "Khăn Vàng", "text": "# Tiêu đề\n**Đậm** và *nghiêng*\n- dòng"})
	_emit({"t": "quest_escort", "quest": "sk_e", "state": "run", "who": "dân chạy loạn", "x": 1500, "y": 1400, "hp": 80, "max": 100, "to": [1900, 1400]})
	await _wait(0.2)
	_emit({"t": "quest_escort", "quest": "sk_e", "state": "fail"})
	_emit({"t": "scene", "state": "enter", "quest": "sk_s", "name": "Phá trại Khăn Vàng", "map": "lac_duong", "lv": 20})
	await _wait(0.1)
	assert(G.hud.scene_btn.visible, "scene: nút rời cảnh hiện")
	_emit({"t": "scene", "state": "leave", "quest": "sk_s", "result": "done"})
	await _wait(0.1)
	assert(not G.hud.scene_btn.visible, "scene: nút rời cảnh ẩn")
	hud.open_panel("quests")
	await _wait(0.1)
	print("SMOKE su_ky ok")
	await _quest_flow(hud)
	for n in G.npcs():
		_emit({"t": "npc_open", "npc": n.id})
		await _wait(0.15)
		var cp = hud.current_panel
		if cp and cp.get("tabs"):
			for i in cp.tabs.get_tab_count():
				cp.tabs.current_tab = i
				await _wait(0.05)
				_check_layout(cp, "npc %s tab %d" % [n.id, i])
	# forge enhance chọn món +6 trong túi (dùng stone_high)
	_emit({"t": "npc_open", "npc": "tho_ren"})
	await _wait(0.1)
	var fp = hud.current_panel
	var ft = null
	for i in fp.tabs.get_tab_count():
		var tc = fp.tabs.get_child(i)
		if tc.get("mode") == "enhance":
			ft = tc
			fp.tabs.current_tab = i
		elif tc.get("mode") in ["craft", "merge", "refine"]:
			fp.tabs.current_tab = i  # dựng thử từng tab lò rèn (không có defs.craft vẫn không lỗi)
			tc.refresh()
	assert(ft != null, "tab cường hóa")
	fp.tabs.current_tab = ft.get_index()
	ft.sel = 2
	ft.refresh()
	assert(ft.info.text.contains("Đá Cường Hóa Cao"), "stone_high not used")
	hud.open_panel("inventory")
	var ip = hud.current_panel
	ip._select("bag", 5)
	assert(ip.detail.text.contains("30%"), "heal_pct not shown")
	ip._select("equip", "weapon")
	# hình nhân: mặc thử / xem bộ (thêm vài món phẩm vào defs giả)
	G.defs.items["eq_armor_chien_60"] = {"name": "Chiến Giáp Thiết Giáp I", "kind": "armor", "cls": "chien", "lv": 60,
		"tier": 3, "wtype": "", "color": "#E8E4D8", "stats": {"def": 137, "hp": 750}}
	G.defs.items["eq_dao_60"] = {"name": "Đại Đao Thiết Giáp I", "kind": "weapon", "cls": "chien", "lv": 60,
		"tier": 3, "wtype": "dao", "color": "#4AA3FF", "stats": {"atk": 250, "hp": 180}}
	G.defs.items["eq_helmet_muu_10"] = {"name": "Mũ Nho Bố Y II", "kind": "helmet", "cls": "muu", "lv": 10,
		"tier": 1, "wtype": "", "color": "#4AA3FF", "stats": {"def": 15}}
	var tme := FakeData.me("chien")
	tme.bag[10] = {"item": "eq_armor_chien_60", "qty": 1, "plus": 0}
	tme.bag[11] = {"item": "eq_dao_60", "qty": 1, "plus": 0}
	tme.bag[12] = {"item": "eq_helmet_muu_10", "qty": 1, "plus": 0}
	_emit(tme)
	ip._select("bag", 10)
	assert(ip.view_title.text == "Mặc thử" and int(ip.preview.gear.get("a", 0)) == 3, "mặc thử giáp P3")
	assert(ip.equip_slots["armor"].hint, "ô đích giáp")
	assert(ip.detail.text.contains("Ô Giáp đang trống") and ip.detail.text.contains("Thủ +137"), "so chỉ số với ô trống")
	ip._select("bag", 2)  # Đại Đao Sắt +6 so với Đại Đao Sắt +3 đang cầm
	assert(ip.detail.text.contains("So với đang mặc: [color=#2E7D32]Công +"), "so chỉ số có cường hoá")
	ip._select("bag", 11)
	assert(ip.view_sub.text == "Đại Đao Thiết Giáp I" and ip.preview.gear.get("w", "") == "dao_p3", "vũ khí phẩm khi chưa có giáp (thân P0)")
	assert(SpriteSheets.tex("hero_g2_body_nu_side") != null, "chưa có đồ → thân v2 trần")
	ip._select("bag", 12)
	assert(ip.view_sub.text.contains("Khác hệ"), "mũ khác hệ")
	ip._cycle_view(1)
	assert(ip.view_title.text == "Bộ Bố Y" and int(ip.preview.gear.get("a", 0)) == 1, "xem bộ P1")
	ip._swap_set_weapon()
	assert(ip.preview.gear.get("w", "") == "thuong_p1", "đổi loại vũ khí khi xem bộ")
	ip._cycle_view(-2)
	assert(ip.view_title.text == "Bộ Thiên Tướng", "◀ từ P1 về Đang mặc rồi P6")
	var tap := InputEventMouseButton.new()
	tap.button_index = MOUSE_BUTTON_LEFT
	tap.pressed = false
	ip.preview._gui_input(tap)
	assert(ip.preview.dir_i == 1, "chạm hình để xoay")
	await _wait(0.6)
	print("SMOKE doll ok")
	# bố cục giao diện vật phẩm: tên rất dài, số lượng 999, +15 — không nhãn nào bị bóp còn vài px
	G.defs.items["zz_long"] = {"name": "Thanh Long Yển Nguyệt Đao Thiên Tướng Hoàn Mỹ Truyền Thuyết Bất Diệt", "kind": "weapon",
		"cls": "chien", "lv": 1, "tier": 6, "wtype": "dao", "color": "#FF9A2E", "stats": {"atk": 9999, "hp": 9999, "crit": 9.5}, "stack": 1}
	G.defs.items["zz_pot"] = {"name": "Đại Hoàn Đan Cửu Chuyển Tục Mệnh Thần Dược", "kind": "consumable", "heal_hp": 9999, "stack": 999}
	var lme := FakeData.me("chien")
	lme.bag[20] = {"item": "zz_long", "qty": 1, "plus": 15}
	lme.bag[21] = {"item": "zz_pot", "qty": 999, "plus": 0}
	lme["storage"] = [{"item": "zz_pot", "qty": 999, "plus": 0}, {"item": "zz_long", "qty": 1, "plus": 15}]
	_emit(lme)
	_emit({"t": "market", "listings": [{"id": 3, "seller": "NguoiBanCoTenRatDaiDaiDai", "item": {"item": "zz_long", "qty": 1, "plus": 15}, "price": 999999999}],
		"mine": [{"id": 4, "seller": "TuongQuan", "item": {"item": "zz_pot", "qty": 999, "plus": 0}, "price": 99999}]})
	hud.open_panel("inventory")
	for k in [20, 21]:
		hud.current_panel._select("bag", k)
		await _wait(0.1)
		_check_layout(hud.current_panel, "inventory bag %d" % k)
	hud.current_panel._select("equip", "weapon")
	await _wait(0.1)
	_check_layout(hud.current_panel, "inventory weapon")
	hud.open_panel("market")
	var mp = hud.current_panel
	var mt = mp.find_children("*", "TabContainer", true, false)
	for tcn in mt:
		for i in tcn.get_tab_count():
			tcn.current_tab = i
			for gc in tcn.get_child(i).find_children("*", "GridContainer", true, false):
				if gc.get_child_count() > 20:
					gc.get_child(20).pressed.emit()
			await _wait(0.1)
			_check_layout(mp, "market tab %d" % i)
	for n in G.npcs():  # kho / cửa hàng / lò rèn với dữ liệu dài
		_emit({"t": "npc_open", "npc": n.id})
		await _wait(0.1)
		var np = hud.current_panel
		if np and np.get("tabs"):
			for i in np.tabs.get_tab_count():
				np.tabs.current_tab = i
				await _wait(0.05)
				_check_layout(np, "npc %s tab %d (dài)" % [n.id, i])
	print("SMOKE item layout ok")
	# màn chọn / tạo nhân vật (account.rs `chars`)
	var cs = load("res://scripts/char_select.gd").new()
	add_child(cs)
	cs.set_chars({"acc": "tk", "max": 4, "chars": [
		{"name": "Luu_Bi", "cls": "chien", "gender": "nam", "lv": 12, "map": "Trác Quận", "gear": {"s": {"a": 3, "h": 2}, "hs": "bui_khan", "hc": 1}},
		{"name": "Dieu_Thuyen", "cls": "muu", "gender": "nu", "lv": 3, "map": "Trác Quận", "gear": {"s": {}, "hs": "bui_mai_bang", "hc": 4}}]})
	assert(cs._cards.get_child_count() == 3, "2 thẻ + nút tạo")
	await _wait(0.3)
	cs._show_create(true)
	cs._set_gender("nu")
	cs._set_hair("buoc_nua")
	cs._set_color(3)
	await _wait(0.3)
	assert(cs._preview.gear.get("hs") == "buoc_nua" and cs._preview.gender == "nu", "xem trước tóc")
	cs.set_chars({"acc": "tk", "max": 4, "chars": []})
	assert(cs._create_box.visible, "tài khoản mới → màn tạo")
	cs.queue_free()
	print("SMOKE chars ok")
	# guild khi không có bang
	var me2 := FakeData.me("chien")
	me2["guild"] = null
	me2["dead"] = true
	me2["riding"] = true
	_emit(me2)
	hud.open_panel("guild")
	await _wait(0.2)
	hud.close_panel()
	# sang bản đồ khác qua cổng
	var m2 := FakeData.map()
	m2["id"] = "rung_dong"
	m2["name"] = "Rừng Đông"
	m2["safe"] = [0, 0, 0, 0]
	_emit({"t": "map_change", "map": m2, "x": 230, "y": 1200, "ch": 1})
	_emit(FakeData.snap(0.0))
	await _wait(0.8)
	assert(G.map_id() == "rung_dong" and w.npc_views.is_empty(), "map_change not applied")
	# lớp khác
	_emit(FakeData.me("muu"))
	await _wait(0.2)
	print("SMOKE OK")
	get_tree().quit(0)


## Kiểm bố cục: nhãn có chữ (> 3 ký tự) mà rộng < 20 px = bị HBox bóp (chữ dựng đứng); cửa sổ phải nằm trong màn hình.
func _check_layout(root: Node, tag: String) -> void:
	var vs: Vector2 = get_viewport().get_visible_rect().size
	if root.get("window") is Control:
		var wr: Rect2 = root.window.get_global_rect()
		assert(wr.size.x <= vs.x + 1 and wr.size.y <= vs.y + 1, "%s: cửa sổ %s vượt màn hình %s" % [tag, wr.size, vs])
	for c in root.find_children("*", "Control", true, false):
		if not c.is_visible_in_tree():
			continue
		var txt := ""
		if c is Label or c is Button:
			txt = c.text
		elif c is RichTextLabel:
			txt = c.get_parsed_text()
		if txt.strip_edges().length() > 3 and c.size.x < 20:
			push_error("%s: nhãn bị bóp %.0fpx: %s" % [tag, c.size.x, txt.left(40)])
			assert(false, "%s: label squeezed" % tag)


## Tìm Button theo chữ trong cây node.
func _find_btn(n: Node, text: String) -> Button:
	if n is Button and (n as Button).text == text and (n as Button).is_visible_in_tree():
		return n
	for c in n.get_children():
		var b := _find_btn(c, text)
		if b:
			return b
	return null


func _me_quests(active: Array, done: Array) -> void:
	_emit({"t": "me", "partial": true, "quests": {"active": active, "done": done}})
	await _wait(0.1)


## Luồng nhiệm vụ qua UI: mở NPC → bấm "Nhận" → (server) đang làm → xong → bấm "Trả nhiệm vụ" → biến mất khỏi NPC.
func _quest_flow(hud) -> void:
	var sent: Array = []
	var rec := func(t: String, d: Dictionary): sent.append([t, d])
	Net.sent.connect(rec)
	hud.close_panel()
	await _me_quests([], [])
	assert(not hud.tracker.visible, "quest flow: không nhiệm vụ → ẩn thẻ theo dõi")
	_emit({"t": "npc_open", "npc": "luu_bi"})
	await _wait(0.15)
	var panel = hud.current_panel
	assert(panel != null, "quest flow: mở bảng NPC")
	var b := _find_btn(panel, "Nhận")
	assert(b != null, "quest flow: có nút Nhận ở Lưu Bị")
	b.pressed.emit()
	assert(sent.size() > 0 and sent[-1][0] == "quest_accept" and str(sent[-1][1].get("quest", "")) == "q1", "quest flow: Nhận gửi quest_accept q1, gửi: %s" % [sent])
	# server: đã nhận, chưa xong
	await _me_quests([{"id": "q1", "prog": 0, "done": false}], [])
	assert(hud.tracker.visible, "quest flow: nhận xong → hiện thẻ theo dõi")
	assert(_find_btn(hud.current_panel, "Huỷ") != null, "quest flow: bảng NPC tự cập nhật → dòng Đang làm có nút Huỷ")
	assert(_find_btn(hud.current_panel, "Trả nhiệm vụ") == null, "quest flow: chưa xong thì chưa có nút Trả")
	# server: xong mục tiêu
	await _me_quests([{"id": "q1", "prog": 1, "done": true}], [])
	var tb := _find_btn(hud.current_panel, "Trả nhiệm vụ")
	assert(tb != null, "quest flow: xong → có nút Trả nhiệm vụ")
	tb.pressed.emit()
	assert(sent[-1][0] == "quest_turnin" and str(sent[-1][1].get("quest", "")) == "q1", "quest flow: Trả gửi quest_turnin q1, gửi: %s" % [sent])
	# server: trả xong + câu chuyện + thưởng
	await _me_quests([], ["q1"])
	_emit({"t": "loot", "items": [["binh_hp", 5]], "gold": 0})
	await _wait(0.1)
	assert(_find_btn(hud.current_panel, "Trả nhiệm vụ") == null, "quest flow: trả xong → hết nút Trả")
	assert(not G.available_quests("luu_bi").has("q1"), "quest flow: q1 không còn để nhận lại")
	# nhiệm vụ chọn đáp án: nút Trả lời mở bảng câu hỏi
	if G.quest_def("sk_t").size() > 0:
		await _me_quests([{"id": "sk_t", "prog": 0, "done": false}], ["q1"])
		hud.close_panel()
		_emit({"t": "npc_open", "npc": "luu_bi"})
		await _wait(0.15)
		var ab := _find_btn(hud.current_panel, "Trả lời")
		assert(ab != null, "quest flow: nhiệm vụ choose có nút Trả lời")
		ab.pressed.emit()
		await _wait(0.1)
		assert(hud.current_panel != null, "quest flow: Trả lời mở bảng câu hỏi")
	hud.close_panel()
	Net.sent.disconnect(rec)
	print("SMOKE quest flow ok")
