"""muse.py — gọi Muse (muse2api local, miễn phí) sinh ảnh. Key/URL đọc từ pagoda/.env (MUSE_API, MUSE_BASE_API).
Dùng: python muse.py out.png "prompt" [--size 1536x1024] [--ref a.png ...]"""
import argparse, base64, json, os, sys, time, urllib.request
from pathlib import Path

ENV = Path(__file__).resolve().parents[3] / '.env'


def env(k):
    if os.environ.get(k):
        return os.environ[k]
    for line in ENV.read_text().splitlines():
        if line.startswith(k + '='):
            return line.split('=', 1)[1].strip()
    sys.exit(f'thiếu {k} trong {ENV}')


def gen(out, prompt, size='1536x1024', refs=(), retries=2):
    body = {"model": "muse-image", "prompt": prompt, "size": size, "response_format": "b64_json", "n": 1}
    if refs:
        body["image"] = ['data:image/png;base64,' + base64.b64encode(open(f, 'rb').read()).decode() for f in refs]
    for i in range(retries + 1):
        try:
            req = urllib.request.Request(env('MUSE_BASE_API').rstrip('/') + '/v1/images/generations', data=json.dumps(body).encode(),
                                         headers={'Authorization': 'Bearer ' + env('MUSE_API'), 'Content-Type': 'application/json'})
            t = time.time()
            r = json.load(urllib.request.urlopen(req, timeout=900))
            Path(out).parent.mkdir(parents=True, exist_ok=True)
            open(out, 'wb').write(base64.b64decode(r['data'][0]['b64_json']))
            print(f'Muse: {out} ({round(time.time() - t)}s)')
            return out
        except Exception as e:
            print(f'Muse lỗi lần {i + 1}: {e}', file=sys.stderr)
            time.sleep(3)
    sys.exit(1)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('prompt')
    ap.add_argument('--size', default='1536x1024')
    ap.add_argument('--ref', nargs='*', default=[])
    a = ap.parse_args()
    gen(a.out, a.prompt, a.size, a.ref)
