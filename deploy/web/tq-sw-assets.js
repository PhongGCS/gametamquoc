
// --- Anh Hùng Tam Quốc: ảnh / nhạc tải theo nhu cầu (thư mục a/ — client/scripts/assets.gd, client/tools/export_assets.gd).
// deploy/build-web-server.sh (và docker/web.Dockerfile) nối đoạn này vào cuối index.service.worker.js: service worker
// của Godot chỉ lo index.*, còn file trong a/ thì đi thẳng ra mạng.
// Tên file trong a/ có mã băm nội dung nên không bao giờ đổi → lấy từ Cache Storage nếu có (mở game lần sau không tải
// lại, mạng chập chờn vẫn chơi được), chưa có thì tải rồi cất. Bản mới kích hoạt → xoá file không còn trong a/list.txt.
(() => {
	const TQ_CACHE = 'tq-assets-v1';
	const TQ_DIR = new URL('a/', self.registration.scope).href;

	self.addEventListener('fetch', (event) => {
		const req = event.request;
		if (req.method !== 'GET' || !req.url.startsWith(TQ_DIR) || req.url.endsWith('/list.txt')) {
			return;
		}
		event.respondWith((async () => {
			const cache = await caches.open(TQ_CACHE);
			const hit = await cache.match(req);
			if (hit) {
				return hit;
			}
			const res = await fetch(req);
			if (res.ok) {
				// hết chỗ / lỗi cất: vẫn trả ảnh, lần sau tải lại
				event.waitUntil(cache.put(req, res.clone()).catch(() => {}));
			}
			return res;
		})());
	});

	self.addEventListener('activate', (event) => {
		event.waitUntil((async () => {
			try {
				const res = await fetch(TQ_DIR + 'list.txt', { cache: 'no-store' });
				if (!res.ok) {
					return;
				}
				const keep = new Set((await res.text()).split('\n').map((s) => s.trim()).filter(Boolean));
				if (keep.size === 0) {
					return;
				}
				const cache = await caches.open(TQ_CACHE);
				for (const req of await cache.keys()) {
					if (!keep.has(req.url.slice(TQ_DIR.length))) {
						await cache.delete(req);
					}
				}
			} catch (e) {
				// mạng lỗi: để lần kích hoạt sau
			}
		})());
	});
})();
