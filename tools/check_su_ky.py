#!/usr/bin/env python3
"""Kiểm tra dữ liệu nhiệm vụ Sử Ký (server/content/su_ky) theo docs/su_ky/DINH_DANG_DU_LIEU.md.

python3 tools/check_su_ky.py [--quiet]
In lỗi theo nhóm; mã thoát 1 nếu có lỗi.
"""
import csv, glob, os, re, sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = os.path.join(ROOT, 'server/content/su_ky')
COLS = ['id', 'year', 'event', 'type', 'name', 'npc', 'kind', 'target', 'count', 'map', 'scene', 'lv',
        'prereq', 'rk', 'items', 'faction', 'desc', 'done', 'lines']
KINDS = {'talk', 'kill', 'collect', 'gather', 'craft', 'reach', 'escort', 'defend', 'duel', 'choose'}
TYPES = {'chinh_su', 'than_binh', 'da_su'}
RKS = {'talk', 'normal', 'elite', 'boss', 'side', 'repeat'}
FACTIONS = {'han', 'vien', 'tao', 'ngo', 'thuc', 'tan', 'luong', 'man'}
errs = defaultdict(list)


def read(p):
    return open(p, encoding='utf-8').read()


def tsv(p):
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


# ---- mã có sẵn trong game + danh mục
src = read(os.path.join(ROOT, 'server/src/data.rs')) + read(os.path.join(ROOT, 'server/src/data/gd2.rs'))
mapgen = ''.join(read(p) for p in glob.glob(os.path.join(ROOT, 'server/src/mapgen*.rs')) + glob.glob(os.path.join(ROOT, 'server/src/mapgen/*.rs')))
cat = read(os.path.join(ROOT, 'docs/su_ky/00_DANH_MUC.md'))
old_npcs = set(re.findall(r'NpcSpot \{ id: "([a-z0-9_]+)"', mapgen)) | set(re.findall(r'\bn\("([a-z0-9_]+)"', src))
old_items = set(re.findall(r'self\.item\(\s*"([a-z0-9_]+)"', src)) | set(re.findall(r'\bitem\(\s*"([a-z0-9_]+)"', src))
old_mons = set(re.findall(r'\bmon\("([a-z0-9_]+)"', src)) | set(re.findall(r'id: "([a-z0-9_]+)"', src))
old_quests = set(re.findall(r'self\.q(?:uest)?\("([a-z0-9_]+)"', src))
cat_codes = set(re.findall(r'`([a-z0-9_]+)`', cat))
cat_maps = set(re.findall(r'`([a-z0-9_]+(?:@[a-z0-9_]+)?)`', cat))
# số NV từng năm (mục 1)
want = {int(y): int(n) for y, n in re.findall(r'\| (\d{3}) \| (\d+) ', cat.split('## 2.')[0])}

# ---- file đăng ký
reg = defaultdict(set)
for f in glob.glob(os.path.join(C, 'reg/*/*.tsv')):
    kind = os.path.basename(f)[:-4]
    rows = tsv(f)
    for r in rows[1:]:
        if r and r[0]:
            reg[kind].add(r[0])

# ---- nhiệm vụ
quests, by_year, by_event = {}, Counter(), Counter()
for f in sorted(glob.glob(os.path.join(C, 'quests/*.tsv'))):
    rows = tsv(f)
    if rows[0] != COLS:
        errs['tiêu đề cột'].append(f'{os.path.basename(f)}: {rows[0][:5]}…')
        continue
    for i, r in enumerate(rows[1:], 2):
        loc = f'{os.path.basename(f)}:{i}'
        if len(r) != 19:
            errs['số cột ≠ 19'].append(f'{loc} ({len(r)})')
            continue
        q = dict(zip(COLS, r)); q['_loc'] = loc
        if q['id'] in quests:
            errs['trùng id'].append(f"{q['id']} ({loc}, {quests[q['id']]['_loc']})")
        quests[q['id']] = q
        by_year[int(q['year'])] += 1
        by_event[q['event']] += 1
        if q['type'] not in TYPES: errs['type sai'].append(f"{loc} {q['type']}")
        if q['kind'] not in KINDS: errs['kind sai'].append(f"{loc} {q['kind']}")
        rk = q['rk']
        if rk not in RKS and not re.fullmatch(r'fixed:\d+:\d+', rk): errs['rk sai'].append(f'{loc} {rk}')
        if q['type'] == 'than_binh' and (q['scene'] != '1' or q['faction'] not in FACTIONS):
            errs['than_binh thiếu scene/faction'].append(loc)
        if q['faction'] and q['faction'] not in FACTIONS: errs['faction sai'].append(f"{loc} {q['faction']}")
        if not q['desc'] or (not q['done'] and q['id'] not in old_quests): errs['thiếu desc/done'].append(loc)
        if not q['lv'].isdigit(): errs['lv sai'].append(loc)
        m = q['map']
        if m and m not in cat_maps and m.split('@')[0] not in cat_maps:
            errs['map lạ'].append(f'{loc} {m}')
        t, k = q['target'], q['kind']
        ok = {
            'talk': lambda: t in old_npcs or t in reg['npcs'],
            'kill': lambda: t in old_mons or t in cat_codes,
            'duel': lambda: t in old_mons or t in cat_codes,
            'collect': lambda: t in old_items or t in reg['items'],
            'craft': lambda: t in old_items or t in reg['items'],
            'gather': lambda: t in old_items or t in reg['nodes'] or t in old_mons,
            'reach': lambda: t in reg['points'],
            'defend': lambda: t in reg['points'],
            'escort': lambda: t in reg['escorts'],
            'choose': lambda: t in reg['choices'],
        }.get(k, lambda: True)()
        if not ok: errs[f'target {k} không tồn tại'].append(f'{loc} {t}')
        if q['npc'] not in old_npcs and q['npc'] not in reg['npcs']:
            errs['npc giao không tồn tại'].append(f"{loc} {q['npc']}")

# ---- prereq + chuỗi Chính sử
for q in quests.values():
    p = q['prereq']
    if p.startswith('qd'):
        errs['prereq trỏ vào nhiệm vụ lặp lại'].append(f"{q['_loc']} {q['id']} → {p}")
    if p and p not in quests:
        errs['prereq trỏ tới id không có'].append(f"{q['_loc']} {q['id']} → {p}")
children = defaultdict(list)
for q in quests.values():
    if q['prereq']: children[q['prereq']].append(q['id'])
# đi theo chuỗi chính sử từ q1
cur, seen = 'q1', 0
last_year = 0
while cur:
    seen += 1
    last_year = int(quests[cur]['year']) if cur in quests else last_year
    nxt = [c for c in children.get(cur, []) if quests[c]['type'] == 'chinh_su' and not c.startswith('qd')]
    cur = nxt[0] if nxt else None
    if len(nxt) > 1: errs['chuỗi Chính sử rẽ nhánh'].append(f'{cur}: {nxt}')
cs_total = sum(1 for q in quests.values() if q['type'] == 'chinh_su' and not q['id'].startswith('qd'))

# ---- số lượng
for y, n in sorted(want.items()):
    if by_year.get(y, 0) != n:
        errs['số NV năm lệch danh mục'].append(f'{y}: có {by_year.get(y, 0)} / cần {n}')
miss_codex = [y for y in want if not os.path.exists(os.path.join(C, f'codex/{y}.md'))]
if miss_codex: errs['thiếu codex'].append(' '.join(map(str, miss_codex)))
missing_old = sorted(old_quests - set(quests))
if missing_old: errs['nhiệm vụ cũ chưa có trong TSV'].append(' '.join(missing_old))

print(f'Nhiệm vụ: {len(quests)} / 2000 · năm có dữ liệu: {len(by_year)} / {len(want)} · sự kiện: {len(by_event)}')
print(f'Chuỗi Chính sử từ q1: {seen} / {cs_total} nhiệm vụ Chính sử, tới năm {last_year}')
print('Loại:', dict(Counter(q["type"] for q in quests.values())), '· Kiểu:', dict(Counter(q["kind"] for q in quests.values())))
print('Mã mới:', {k: len(v) for k, v in reg.items()})
quiet = '--quiet' in sys.argv
for k, v in errs.items():
    print(f'\n[{k}] {len(v)}')
    for x in v[: 5 if quiet else 30]: print('  ', x)
sys.exit(1 if errs else 0)
