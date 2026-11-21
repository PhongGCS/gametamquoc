/* Nhật ký lỗi bản web Anh Hùng Tam Quốc — nạp TRƯỚC Godot (client/export_presets.cfg html/head_include), build copy
 * file này cạnh index.html (deploy/build-web-server.sh, docker/web.Dockerfile).
 * Điện thoại hết bộ nhớ thì trình duyệt giết tab, game không kịp báo gì → ghi liên tục vào localStorage (log console của
 * Godot, lỗi JS, mất WebGL, ẩn/hiện trang, sự kiện + số đo bộ nhớ do game gửi). Lần mở sau thấy lần trước tắt ngang khi
 * đang mở trang (không qua pagehide) → hiện bảng có nút Sao chép. Mở lại bảng: Kênh & cài đặt → Nhật ký lỗi.
 * Godot gọi (scripts/web_log.gd): tqLog.add(kind, msg) / tqLog.state({...}) / tqLog.show(). */
(function () {
	'use strict';
	if (window.tqLog) return;
	var KEY = 'tq_log', CRASH = 'tq_log_crash', MAX = 300, LEN = 500;
	var lines = [], st = {}, fatal = '', box = null, lost = false, n = 0;
	var hidden = document.visibilityState === 'hidden';
	var info = {
		ua: navigator.userAgent,
		scr: screen.width + 'x' + screen.height + ' @' + (window.devicePixelRatio || 1),
		ram: navigator.deviceMemory ? navigator.deviceMemory + ' GB' : '?',
		url: location.pathname + location.search
	};

	function ls(k, v) {
		try {
			if (v === undefined) return JSON.parse(localStorage.getItem(k) || 'null');
			if (v === null) localStorage.removeItem(k);
			else localStorage.setItem(k, JSON.stringify(v));
		} catch (e) {}
		return null;
	}
	function pad(x, w) { x = String(x); while (x.length < (w || 2)) x = '0' + x; return x; }
	function clock(t) {
		var d = new Date(t);
		return pad(d.getHours()) + ':' + pad(d.getMinutes()) + ':' + pad(d.getSeconds()) + '.' + pad(d.getMilliseconds(), 3);
	}
	function text(args) {
		var out = [];
		for (var i = 0; i < args.length; i++) {
			var x = args[i];
			if (x instanceof Error) x = x.name + ': ' + x.message + (x.stack ? ' | ' + String(x.stack).split('\n').slice(0, 3).join(' | ') : '');
			else if (x && typeof x === 'object') { try { x = JSON.stringify(x); } catch (e) { x = String(x); } }
			out.push(String(x));
		}
		var s = out.join(' ');
		return s.length > LEN ? s.slice(0, LEN) + '…' : s;
	}
	// dòng = [giờ, loại, nội dung, số lần lặp liên tiếp] — Godot báo cùng một lỗi mỗi khung hình thì gộp lại
	function add(kind, msg) {
		var p = lines[lines.length - 1];
		if (p && p[1] === kind && p[2] === msg) { p[3]++; p[0] = Date.now(); return; }
		lines.push([Date.now(), kind, msg, 1]);
		if (lines.length > MAX) lines.splice(0, lines.length - MAX);
	}
	function mem() {
		var m = {};
		try { if (engine && engine.rtenv && engine.rtenv.HEAPU8) m.wasm_mb = Math.round(engine.rtenv.HEAPU8.length / 1048576); } catch (e) {}
		try { if (performance.memory) m.js_mb = Math.round(performance.memory.usedJSHeapSize / 1048576); } catch (e) {}
		return m;
	}
	function snap(clean) {
		var m = mem();
		for (var k in st) m[k] = st[k];
		return { t: Date.now(), clean: !!clean, hidden: hidden, fatal: fatal, info: info, st: m, lines: lines };
	}
	var saved = 0, pending = false;
	function save(clean) { saved = Date.now(); ls(KEY, snap(clean)); }
	// lỗi console có thể lặp mỗi khung hình → lưu tối đa 2 lần / giây (không làm giật game)
	function saveSoon() {
		if (pending) return;
		var wait = 500 - (Date.now() - saved);
		if (wait <= 0) { save(false); return; }
		pending = true;
		setTimeout(function () { pending = false; save(false); }, wait);
	}

	// ---- lần trước có tắt ngang không (ghi dở, không qua pagehide)
	var prev = ls(KEY);
	var crashed = prev && !prev.clean && prev.lines && prev.lines.length ? prev : null;
	if (crashed) ls(CRASH, crashed);
	add('page', 'mở trang ' + info.url);
	save(false);

	// ---- console (Godot in ra console.log / console.error), lỗi JS, promise
	['log', 'info', 'warn', 'error'].forEach(function (k) {
		var orig = console[k];
		if (typeof orig !== 'function') return;
		console[k] = function () {
			try {
				var s = text(arguments);
				add(k === 'error' ? 'ERR' : k === 'warn' ? 'WARN' : 'log', s);
				if (k === 'error') {
					saveSoon();
					if (/Aborted\(|RuntimeError|out of memory/i.test(s)) die(s);
				}
			} catch (e) {}
			return orig.apply(console, arguments);
		};
	});
	window.addEventListener('error', function (e) {
		var tg = e && e.target;
		if (tg && tg !== window && (tg.src || tg.href)) { add('ERR', 'không tải được ' + (tg.src || tg.href)); save(false); return; }
		var s = (e.message || 'error') + (e.filename ? ' @' + String(e.filename).split('/').pop() + ':' + e.lineno : '') +
			(e.error && e.error.stack ? ' | ' + String(e.error.stack).split('\n').slice(0, 3).join(' | ') : '');
		add('ERR', s);
		save(false);
		if (/RuntimeError|Aborted|out of memory/i.test(s)) die(s);
	}, true);
	window.addEventListener('unhandledrejection', function (e) { add('ERR', 'promise: ' + text([e.reason])); save(false); });

	// ---- vòng đời trang: pagehide = đóng / tải lại bình thường → "sạch"; bị giết vì hết bộ nhớ thì không có pagehide
	document.addEventListener('visibilitychange', function () {
		hidden = document.visibilityState === 'hidden';
		add('page', hidden ? 'ẩn (khoá màn hình / chuyển app)' : 'hiện lại');
		save(false);
	});
	window.addEventListener('pagehide', function () { add('page', 'đóng / tải lại trang'); save(true); });
	window.addEventListener('pageshow', function (e) { if (e.persisted) { add('page', 'mở lại từ bộ đệm trang'); save(false); } });

	// ---- mỗi 2 s lưu lại (kèm số đo bộ nhớ), mỗi 30 s ghi 1 dòng bộ nhớ để thấy xu hướng
	setInterval(function () {
		if (++n % 15 === 0) add('mem', JSON.stringify(snap(false).st));
		save(false);
	}, 2000);

	function hookCanvas() {
		var c = document.getElementById('canvas');
		if (!c) return;
		c.addEventListener('webglcontextlost', function () {
			lost = true;
			add('ERR', 'WebGL mất ngữ cảnh (GPU hết bộ nhớ?)');
			save(false);
			setTimeout(function () { if (lost) die('Mất ngữ cảnh WebGL, không khôi phục được'); }, 4000);
		});
		c.addEventListener('webglcontextrestored', function () { lost = false; add('page', 'WebGL khôi phục'); save(false); });
	}

	// ---- bảng xem / sao chép
	function fmt(s, head) {
		var o = [head];
		o.push('Ghi lần cuối: ' + new Date(s.t).toLocaleString('vi-VN') + (s.hidden ? ' (trang đang ẩn)' : ' (đang mở trang)'));
		if (s.fatal) o.push('Lỗi: ' + s.fatal);
		o.push('Máy: ' + s.info.ua);
		o.push('Màn hình ' + s.info.scr + ' · RAM ' + s.info.ram);
		o.push('Trạng thái: ' + JSON.stringify(s.st || {}));
		o.push('--- ' + s.lines.length + ' dòng cuối ---');
		for (var i = 0; i < s.lines.length; i++) {
			var l = s.lines[i];
			o.push(clock(l[0]) + ' ' + l[1] + ' ' + l[2] + (l[3] > 1 ? ' (x' + l[3] + ')' : ''));
		}
		return o.join('\n');
	}
	function report() {
		var c = ls(CRASH), out = [];
		if (c) out.push(fmt(c, '=== Lần tắt bất thường gần nhất ==='));
		out.push(fmt(snap(false), '=== Phiên hiện tại ==='));
		return out.join('\n\n');
	}
	function el(tag, txt, css) {
		var e = document.createElement(tag);
		if (txt) e.textContent = txt;
		if (css) e.setAttribute('style', css);
		return e;
	}
	function button(txt, fn) {
		var b = el('button', txt, 'font:600 15px system-ui,sans-serif;padding:10px 16px;border-radius:8px;border:1px solid #c9a24a;' +
			'background:#4a3820;color:#ffe9b0;cursor:pointer');
		b.addEventListener('click', fn);
		return b;
	}
	function copy(ta, b) {
		function done(ok) { b.textContent = ok ? 'Đã sao chép ✓' : 'Bôi đen ô trên rồi sao chép tay'; }
		function legacy() {
			try { ta.focus(); ta.select(); ta.setSelectionRange(0, ta.value.length); return document.execCommand('copy'); } catch (e) { return false; }
		}
		if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(ta.value).then(function () { done(true); }, function () { done(legacy()); });
		else done(legacy());
	}
	function show(title, note, reload) {
		if (!document.body) { document.addEventListener('DOMContentLoaded', function () { show(title, note, reload); }); return; }
		if (box) box.remove();
		box = el('div', '', 'position:fixed;left:0;top:0;right:0;bottom:0;z-index:2147483647;background:rgba(0,0,0,.72);display:flex;' +
			'align-items:center;justify-content:center;padding:12px;box-sizing:border-box;font:14px/1.45 system-ui,sans-serif');
		var p = el('div', '', 'background:#2a2118;color:#f3e6c8;border:2px solid #c9a24a;border-radius:10px;width:100%;max-width:760px;' +
			'max-height:100%;display:flex;flex-direction:column;gap:8px;padding:14px;box-sizing:border-box');
		p.appendChild(el('div', title || 'Nhật ký lỗi', 'font-weight:700;font-size:17px;color:#ffd34d'));
		p.appendChild(el('div', note || 'Bấm Sao chép rồi gửi nội dung cho người phát triển.', 'color:#d8c9a8'));
		var ta = el('textarea', '', 'flex:1;min-height:200px;width:100%;box-sizing:border-box;font:11px/1.35 ui-monospace,Menlo,monospace;' +
			'background:#120e0a;color:#e8dcc0;border:1px solid #5a4a30;border-radius:6px;padding:6px;resize:none');
		ta.readOnly = true;
		ta.value = report();
		p.appendChild(ta);
		var row = el('div', '', 'display:flex;gap:8px;justify-content:flex-end;flex-wrap:wrap');
		var cb = button('Sao chép', function () { copy(ta, cb); });
		row.appendChild(cb);
		if (reload) row.appendChild(button('Tải lại game', function () { location.reload(); }));
		row.appendChild(button('Đóng', function () { if (box) box.remove(); box = null; }));
		p.appendChild(row);
		box.appendChild(p);
		['pointerdown', 'touchstart', 'keydown', 'wheel'].forEach(function (t) { box.addEventListener(t, function (e) { e.stopPropagation(); }); });
		document.body.appendChild(box);
	}
	function die(msg) {
		if (fatal) return;
		fatal = msg;
		save(false);
		show('Game gặp lỗi và đã dừng', 'Bấm Sao chép rồi gửi nội dung cho người phát triển, sau đó Tải lại game.', true);
	}

	document.addEventListener('DOMContentLoaded', function () {
		hookCanvas();
		// tắt ngang lúc trang đang ẩn (khoá màn hình lâu) thường chỉ là trình duyệt dọn tab nền → không bật bảng, vẫn xem được
		if (crashed && (!crashed.hidden || crashed.fatal))
			show('Lần trước game bị tắt bất thường', 'Thường do điện thoại hết bộ nhớ. Bấm Sao chép rồi gửi nội dung cho người phát ' +
				'triển. Xem lại bảng này: Kênh & cài đặt → Nhật ký lỗi.');
	});

	window.tqLog = {
		// sự kiện của game: lưu ngay (bị giết tab ngay sau đó vẫn còn dòng này)
		add: function (kind, msg) { add(String(kind), text([msg])); save(false); },
		state: function (o) { if (o && typeof o === 'object') for (var k in o) st[k] = o[k]; },
		show: function () { show('Nhật ký lỗi', 'Bấm Sao chép rồi gửi nội dung cho người phát triển.'); },
		report: report
	};
})();
