"""Tranh sách Sử Ký cho các năm chưa có tranh → Muse (mẫu phong cách: sk_190_ho_lao).

  uv run --python 3.12 --with pillow python art/su_ky/muse_sk/gen.py [--years 193,194] [--install]

Ra: raw/sk_<năm>_<tên>.png; --install → client/assets/su_ky/sk_<năm>_<tên>.webp (1024×683, q82).
"""
import glob, os, re, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

H = Path(__file__).resolve().parent
R = H.parents[2]
sys.path.insert(0, str(R / 'art/gear_v2'))
import muse  # noqa: E402

SK = R / 'client/assets/su_ky'
CX = R / 'server/content/su_ky/codex'


def slug(s):
    s = unicodedata.normalize('NFD', s.replace('đ', 'd').replace('Đ', 'D'))
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()
    return re.sub(r'[^a-z0-9]+', '_', s).strip('_')[:24]


def todo():
    have = {int(n.split('_')[1]) for n in os.listdir(SK) if n.startswith('sk_') and n.endswith('.webp')}
    out = []
    for f in sorted(glob.glob(str(CX / '*.md'))):
        y = int(Path(f).stem)
        if y in have:
            continue
        t = open(f, encoding='utf-8').read().split('\n')
        title = t[0].split('—', 1)[-1].strip()
        body = next((l for l in t[1:] if l.strip()), '')
        who = next((l for l in t if l.startswith('**Nhân vật:**')), '')
        out.append((y, title, body[:1400], who[:400]))
    return out


def gen(job):
    y, title, body, who = job
    out = H / f'raw/sk_{y}_{slug(title)}.png'
    if out.exists():
        return
    muse.gen(str(out), f'Illustration for the year {y} page of a Three Kingdoms history book in a game. Event: "{title}". '
             f'Vietnamese summary of the year: {body}\n{who}\n'
             'Draw ONE dramatic scene: the single most famous moment of this year from the summary, with the key named '
             'characters in Three Kingdoms costume and a fitting landscape / city / battlefield background. '
             'Match EXACTLY the art style of the reference image: chibi heroes with big heads, thick dark outlines, '
             'warm painted cel shading, golden light, wide landscape composition. No text, no letters, no frame, no border.',
             size='1536x1024', refs=[str(SK / 'sk_190_ho_lao.webp')])


def install(p):
    from PIL import Image
    im = Image.open(p).convert('RGB').resize((1024, 683), Image.LANCZOS)
    im.save(SK / (Path(p).stem + '.webp'), 'WEBP', quality=82)


if __name__ == '__main__':
    os.makedirs(H / 'raw', exist_ok=True)
    jobs = todo()
    if '--years' in sys.argv:
        ys = {int(x) for x in sys.argv[sys.argv.index('--years') + 1].split(',')}
        jobs = [j for j in jobs if j[0] in ys]
    print(len(jobs), 'năm')
    if '--install' in sys.argv:
        for p in sorted(glob.glob(str(H / 'raw/sk_*.png'))):
            install(p)
    else:
        with ThreadPoolExecutor(int(os.environ.get('PAR', '6'))) as ex:
            list(ex.map(gen, jobs))
    print('DONE')
