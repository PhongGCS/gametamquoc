class_name FakeData
extends RefCounted
## Dữ liệu giả theo PROTOCOL.md cho smoke test và tools/mock_server.gd.


static func defs() -> Dictionary:
	return {
		"classes": {"chien": {"name": "Mãnh Tướng"}, "muu": {"name": "Quân Sư"}, "cung": {"name": "Thần Xạ"}},
		"items": {
			"binh_hp": {"name": "Bình Máu Nhỏ", "kind": "consumable", "stack": 99, "price": 20, "heal_hp": 150, "color": "#E8E4D8"},
			"binh_hp_pct": {"name": "Linh Đan", "kind": "consumable", "stack": 99, "price": 200, "heal_pct": 30, "color": "#4AA3FF"},
			"binh_mp": {"name": "Bình Nội Lực", "kind": "consumable", "stack": 99, "price": 20, "heal_mp": 100, "color": "#E8E4D8"},
			"dao_sat": {"name": "Đại Đao Sắt", "kind": "weapon", "cls": "chien", "lv": 1, "stack": 1, "price": 150, "stats": {"atk": 15}, "color": "#5FC95F", "desc": "Đao rèn từ sắt Trác Quận."},
			"ao_vai": {"name": "Áo Vải", "kind": "armor", "stack": 1, "price": 80, "stats": {"def": 5}, "color": "#E8E4D8"},
			"ngua_nau": {"name": "Ngựa Nâu", "kind": "mount", "stack": 1, "price": 1000, "stats": {"spd": 40, "hp": 100}, "color": "#4AA3FF"},
			"quang_sat": {"name": "Quặng Sắt", "kind": "material", "stack": 99, "price": 8, "color": "#E8E4D8"},
			"da_cuong_hoa": {"name": "Đá Cường Hóa", "kind": "material", "stack": 99, "price": 50, "color": "#4AA3FF"},
			"da_cuong_hoa_cao": {"name": "Đá Cường Hóa Cao", "kind": "material", "stack": 99, "price": 300, "color": "#B36BFF"},
			"khan_vang": {"name": "Khăn Vàng", "kind": "quest", "stack": 99, "price": 0, "color": "#E8E4D8"},
		},
		"skills": {
			"c_basic": {"name": "Đao Khí", "cls": "chien", "unlock": 1, "mp": 0, "cd": 700, "range": 240, "kind": "single", "mult": 1.0, "basic": true},
			"c_1": {"name": "Cuồng Phong Trảm", "cls": "chien", "unlock": 1, "mp": 15, "cd": 5000, "range": 260, "kind": "aoe_target", "radius": 120, "mult": 1.6},
			"c_2": {"name": "Trảm Kích", "cls": "chien", "unlock": 3, "mp": 20, "cd": 8000, "range": 320, "kind": "single", "mult": 2.2},
			"c_3": {"name": "Chiến Thần Giáng Lâm", "cls": "chien", "unlock": 6, "mp": 25, "cd": 20000, "range": 0, "kind": "buff"},
			"c_4": {"name": "Vẫn Thạch Hỏa Vũ", "cls": "chien", "unlock": 10, "mp": 40, "cd": 25000, "range": 280, "kind": "aoe_target", "radius": 180, "mult": 3.5},
			"m_basic": {"name": "Băng Châm", "cls": "muu", "unlock": 1, "mp": 0, "cd": 900, "range": 260, "kind": "single", "mult": 1.0, "basic": true},
			"m_1": {"name": "Tam Long Băng Phá", "cls": "muu", "unlock": 1, "mp": 20, "cd": 6000, "range": 260, "kind": "aoe_target", "radius": 110, "mult": 1.8},
			"m_2": {"name": "Băng Long Xuất Hải", "cls": "muu", "unlock": 3, "mp": 25, "cd": 7000, "range": 260, "kind": "single", "mult": 2.8},
			"m_3": {"name": "Băng Long Hộ Thể", "cls": "muu", "unlock": 6, "mp": 30, "cd": 15000, "range": 0, "kind": "heal"},
			"m_4": {"name": "Băng Tinh Vẫn Lạc", "cls": "muu", "unlock": 10, "mp": 50, "cd": 25000, "range": 260, "kind": "aoe_target", "radius": 200, "mult": 3.2},
			"k_basic": {"name": "Bắn Tên", "cls": "cung", "unlock": 1, "mp": 0, "cd": 750, "range": 300, "kind": "single", "mult": 1.0, "basic": true},
			"k_2": {"name": "Vạn Tiễn Tề Phát", "cls": "cung", "unlock": 3, "mp": 22, "cd": 7000, "range": 300, "kind": "aoe_target", "radius": 130, "mult": 1.6},
			"k_4": {"name": "Thiên Tiễn Giáng Thế", "cls": "cung", "unlock": 10, "mp": 40, "cd": 22000, "range": 300, "kind": "single", "mult": 4.5},
		},
		"monsters": {
			"tho_rung": {"name": "Thỏ Rừng", "lv": 1, "hp": 60},
			"soi_xam": {"name": "Sói Xám", "lv": 3, "hp": 140},
			"son_tac": {"name": "Sơn Tặc", "lv": 5, "hp": 260},
			"khan_vang": {"name": "Khăn Vàng Binh", "lv": 8, "hp": 480},
			"trinh_vien_chi": {"name": "Trình Viễn Chí", "lv": 12, "hp": 6000, "boss": true},
			"la": {"name": "Quái lạ", "lv": 2, "hp": 10, "color": "#8a8a8a"},
		},
		"npcs": [
			{"id": "luu_bi", "name": "Lưu Bị", "title": "Nhiệm vụ", "x": 1600, "y": 1180, "services": ["quest"]},
			{"id": "truong_phi", "name": "Trương Phi", "title": "Nhiệm vụ", "x": 1500, "y": 1200, "services": ["quest"]},
			{"id": "quan_vu", "name": "Quan Vũ", "x": 1300, "y": 1200, "services": []},
			{"id": "tap_hoa", "name": "Lão Trương", "title": "Tạp hóa", "x": 1700, "y": 1250, "services": ["shop"]},
			{"id": "tho_ren", "name": "Thợ rèn Mã", "title": "Lò rèn", "x": 1750, "y": 1300, "services": ["forge"]},
			{"id": "ma_phu", "name": "Mã phu Tô Song", "title": "Thú cưỡi", "x": 1450, "y": 1300, "services": ["mount"]},
			{"id": "thu_kho", "name": "Thủ kho Lý", "title": "Kho", "x": 1550, "y": 1350, "services": ["storage"]},
			{"id": "thuong_nhan", "name": "Thương nhân Chân", "title": "Chợ", "x": 1650, "y": 1350, "services": ["market"]},
			{"id": "bang_hoi", "name": "Quan bang hội", "title": "Bang hội", "x": 1600, "y": 1400, "services": ["guild"]},
		],
		"quests": {
			"q1": {"name": "Bảng cáo thị", "npc": "luu_bi", "kind": "talk", "target": "truong_phi", "count": 1, "lv": 1, "rewards": {"exp": 50, "gold": 100, "items": [["binh_hp", 5]]}},
			"q2": {"name": "Luyện tay", "npc": "truong_phi", "kind": "kill", "target": "tho_rung", "count": 5, "lv": 1, "rewards": {"exp": 100}},
			"q3": {"name": "Sói dữ hại dân", "npc": "luu_bi", "kind": "kill", "target": "soi_xam", "count": 8, "lv": 1, "rewards": {"exp": 250}},
			"q7": {"name": "Khăn vàng phủ đất", "npc": "luu_bi", "kind": "collect", "target": "khan_vang", "count": 10, "lv": 1, "rewards": {"exp": 1000, "items": [["ngua_nau", 1]]}},
		},
		"recipes": [{"id": "r_dao", "out": "dao_sat", "qty": 1, "gold": 100, "need": [["quang_sat", 5]], "lv": 1}],
		"shops": {"tap_hoa": ["binh_hp", "binh_mp", "ao_vai", "da_cuong_hoa"], "ma_phu": ["ngua_nau"]},
		"nodes_kinds": {"quang_sat": {"name": "Mỏ Sắt", "item": "quang_sat"}, "cay_co_thu": {"name": "Cây Cổ Thụ"},
			"mach_ngoc": {"name": "Mạch Ngọc"}, "huyen_thiet": {"name": "Huyền Thiết"}, "linh_chi": {"name": "Linh Chi"}, "la": {"name": "Lạ", "color": "#4AA3FF"}},
		"enhance": {"max": 10, "rates": [100, 95, 90, 80, 70, 60, 50, 40, 30, 20], "stone": "da_cuong_hoa", "stone_high": "da_cuong_hoa_cao", "high_from": 5,
			"gold": [50, 200, 450, 800, 1250, 1800, 2450, 3200, 4050, 5000], "pct_per_plus": 8},
		"guild": {"create_lv": 5, "create_gold": 1000, "max_lv": 5, "exp": [0, 1000, 3000, 7000, 15000], "buff_pct": 2},
		"market_tax_pct": 5,
		"exp_table": [0, 100, 260],
	}


static func map() -> Dictionary:
	var deco: Array = []
	for k in ["tree", "rock", "tent", "fire", "flag", "house", "well", "lantern", "unknown"]:
		deco.append({"k": k, "x": 1300 + deco.size() * 60, "y": 1000})
	return {
		"id": "trac_quan", "name": "Trác Quận", "w": 3200, "h": 2400, "spawn": [1600, 1300],
		"camps": [{"mon": "tho_rung", "x": 400, "y": 400, "r": 200, "n": 4}, {"mon": "tho_rung", "x": 2800, "y": 400, "r": 200, "n": 4},
			{"mon": "tho_rung", "x": 400, "y": 2000, "r": 200, "n": 4}, {"mon": "soi_xam", "x": 2800, "y": 2000, "r": 260, "n": 6}],
		"safe": [1200, 950, 800, 600],
		"zones": [
			{"name": "Thành", "rect": [1200, 950, 800, 600], "ground": "town"},
			{"name": "Rừng Đông", "rect": [2200, 800, 1000, 900], "ground": "forest"},
			{"name": "Đồi Bắc", "rect": [1100, 0, 1000, 800], "ground": "hill"},
			{"name": "Mỏ Nam", "rect": [1100, 1700, 1000, 700], "ground": "mine"},
			{"name": "Trại", "rect": [0, 700, 1000, 1000], "ground": "camp"},
			{"name": "Gò", "rect": [2300, 1800, 600, 500], "ground": "hill", "poly": [[2300, 2000], [2600, 1800], [2900, 2050], [2700, 2300], [2400, 2250]]},
		],
		"portals": [{"id": "to_rung_dong", "rect": [3110, 1040, 90, 320], "to": "rung_dong", "to_pos": [230, 1200], "label": "Rừng Đông"},
			{"id": "to_doi_bac", "rect": [1440, 0, 320, 90], "to": "doi_bac", "to_pos": [1600, 2170], "label": "Đồi Bắc"}],
		"walls": [[1250, 980, 160, 70], [600, 400, 200, 60]],
		"deco": deco,
		"nodes": [{"id": 1, "kind": "quang_sat", "x": 1620, "y": 1340}, {"id": 2, "kind": "cay_co_thu", "x": 1700, "y": 1500},
			{"id": 3, "kind": "mach_ngoc", "x": 1800, "y": 1500}, {"id": 4, "kind": "huyen_thiet", "x": 1900, "y": 1500},
			{"id": 5, "kind": "linh_chi", "x": 2000, "y": 1500}, {"id": 6, "kind": "la", "x": 2100, "y": 1500},
			{"id": 7, "kind": "cay", "x": 2200, "y": 1500}, {"id": 8, "kind": "thao_duoc", "x": 2300, "y": 1500}],
	}


static func maps() -> Array:
	return [
		{"id": "trac_quan", "name": "Trác Quận", "lv_range": [1, 1], "gx": 1, "gy": 1, "links": ["rung_dong", "doi_bac"], "ground": "town"},
		{"id": "rung_dong", "name": "Rừng Đông", "lv_range": [1, 3], "gx": 2, "gy": 1, "links": ["trac_quan"], "ground": "forest"},
		{"id": "doi_bac", "name": "Đồi Bắc", "lv_range": [5, 5], "gx": 1, "gy": 0, "links": ["trac_quan"], "ground": "hill"},
	]


static func me(cls: String) -> Dictionary:
	var bag: Array = []
	for i in 30:
		bag.append(null)
	bag[0] = {"item": "binh_hp", "qty": 7, "plus": 0}
	bag[1] = {"item": "binh_mp", "qty": 3, "plus": 0}
	bag[2] = {"item": "dao_sat", "qty": 1, "plus": 6}
	bag[3] = {"item": "quang_sat", "qty": 12, "plus": 0}
	bag[4] = {"item": "da_cuong_hoa_cao", "qty": 2, "plus": 0}
	bag[5] = {"item": "binh_hp_pct", "qty": 1, "plus": 0}
	var storage: Array = []
	for i in 40:
		storage.append(null)
	storage[0] = {"item": "khan_vang", "qty": 4, "plus": 0}
	return {"t": "me", "name": "TuongQuan", "cls": cls, "gender": "nu", "lv": 6, "exp": 120, "exp_next": 500, "gold": 3000,
		"hp": 300, "mhp": 420, "mp": 80, "mmp": 120, "stats": {"atk": 40, "def": 20, "crit": 5, "spd": 0, "hp": 420, "mp": 120},
		"power": 1234, "sp": 2, "skills": {"c_basic": 1, "c_1": 2, "c_2": 1, "c_3": 1, "c_4": 0}, "cds": {"c_1": 3000},
		"bag": bag, "equip": {"weapon": {"item": "dao_sat", "plus": 3}, "armor": null, "helmet": null, "boots": null, "ring": null, "mount": {"item": "ngua_nau", "plus": 0}},
		"riding": false, "storage": storage,
		"quests": {"active": [{"id": "q1", "prog": 1, "done": true}, {"id": "q2", "prog": 2, "done": false}], "done": []},
		"guild": "Đào Viên", "buffs": [], "dead": false, "gathering": {"node": 1, "ms": 1500, "total": 2000},
		"pk": {"on": true, "active": false, "ready_ms": 3000, "lock_ms": 0, "pts": 1, "red": false, "killed_by": null}}


static func snap(t: float) -> Dictionary:
	var e: Array = [
		{"id": 1, "k": "p", "x": 1600, "y": 1300, "hp": 300, "mhp": 420, "a": "idle", "f": 1, "d": "down", "n": "TuongQuan", "lv": 6, "c": "chien", "s": "nu", "m": null, "g": "Đào Viên"},
		{"id": 2, "k": "p", "x": 1680 + t * 50, "y": 1320, "hp": 200, "mhp": 300, "a": "walk", "f": -1, "d": "side", "n": "QuanSu", "lv": 4, "c": "muu", "s": "nu", "m": "xich_tho", "g": null, "pk": true},
		{"id": 3, "k": "p", "x": 1520, "y": 1340, "hp": 200, "mhp": 300, "a": "cast", "f": 1, "d": "up", "n": "XaThu", "lv": 4, "c": "cung", "m": "ngua_o", "pk": true, "red": true},
		{"id": 4, "k": "p", "x": 1560, "y": 1260, "hp": 0, "mhp": 300, "a": "dead", "f": 1, "d": "down", "n": "Chet", "lv": 4, "c": "cung", "s": "nu"},
		{"id": 5, "k": "p", "x": 1640, "y": 1220, "hp": 200, "mhp": 300, "a": "gather", "f": 1, "d": "side", "n": "Dao", "lv": 4, "c": "muu", "s": "nam"},
	]
	var mons := ["tho_rung", "soi_xam", "son_tac", "khan_vang", "trinh_vien_chi", "la"]
	var anims := ["idle", "walk", "atk", "hurt", "idle", "dead"]
	for i in mons.size():
		e.append({"id": 100 + i, "k": "m", "x": 1450 + i * 70, "y": 1450, "hp": 50, "mhp": 100, "a": anims[i], "f": -1 if i % 2 else 1, "d": "side", "n": mons[i], "lv": i + 1, "mt": mons[i]})
	return {"t": "snap", "ts": 0, "e": e, "nodes": [[1, 1], [2, 1], [3, 0], [4, 1], [5, 1], [6, 1], [7, 0], [8, 1]]}
