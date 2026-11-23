"""work/manifest.tsv: 1 dòng / quái. python manifest.py set <id> key=value ... | show"""
import sys, os
P = '/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/v3/work/manifest.tsv'
COLS = ['name', 'template', 'class', 'lv', 'i23d_task', 'rig_task', 'anim_tasks', 'credits', 'qa', 'notes']
def load():
    if not os.path.exists(P):
        return []
    lines = open(P).read().splitlines()
    return [dict(zip(COLS, l.split('\t') + [''] * (len(COLS) - len(l.split('\t'))))) for l in lines[1:] if l.strip()]
def save(rows):
    open(P, 'w').write('\t'.join(COLS) + '\n' + ''.join('\t'.join(r.get(c, '') for c in COLS) + '\n' for r in rows))
def set_(name, **kv):
    rows = load()
    for r in rows:
        if r['name'] == name:
            r.update(kv); break
    else:
        rows.append(dict({c: '' for c in COLS}, name=name, **kv))
    save(rows)
if __name__ == '__main__':
    if sys.argv[1] == 'set':
        set_(sys.argv[2], **dict(a.split('=', 1) for a in sys.argv[3:]))
    else:
        print(open(P).read())
