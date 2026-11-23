"""Tự khớp dáng thân (tỉ lệ theo trục) để tỉ lệ rộng/cao bóng 3D trong ±7% sheet cũ ở từng hướng (đích QA ±10%).
python fit.py <mon_id> [--iters 4]  → work/fit/<id>.json {model_scale:[sx,1,sz], head, history}"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import jobgen
R = jobgen.R; W = jobgen.W; SPR = jobgen.SPR
TOL = 0.03  # đích chặt hơn QA (±10%) vì co khung toàn sheet (≤~10%) cộng thêm vào bề rộng tuyệt đối
TOOLS = os.path.dirname(os.path.abspath(__file__))

def bb(a):
    m = a[:, :, 3] > 127
    ys, xs = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]
    return (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None

def old_ratio(mid, d, cell, n):
    a = np.array(Image.open(f'{SPR}/mon_{mid}_{d}.png').convert('RGBA'))
    rs = []
    for f in range(n):
        b = bb(a[0:cell[1], f * cell[0]:(f + 1) * cell[0]])
        if b:
            rs.append((b[2] - b[0] + 1) / (b[3] - b[1] + 1))
    return float(np.median(rs))

def new_ratio(mid, d):
    rs = []
    for f in range(2):
        b = bb(np.array(Image.open(f'{W}/fr/{mid}_fit/idle_{d}_{f}.png')))
        rs.append((b[2] - b[0] + 1) / (b[3] - b[1] + 1))
    return float(np.median(rs))

def main(mid, iters=4):
    os.makedirs(W + '/fit', exist_ok=True)
    p = f'{W}/fit/{mid}.json'
    fit = json.load(open(p)) if os.path.exists(p) else {'model_scale': [1.0, 1.0, 1.0], 'history': []}
    json.dump(fit, open(p, 'w'))
    rows, cell, _ = jobgen.sheet_rows(mid)
    n_idle = dict((r[0], r[1]) for r in rows)['idle']
    old = {d: old_ratio(mid, d, cell, n_idle) for d in ['down', 'side', 'up']}
    for it in range(iters):
        job = jobgen.build(mid, fit_only=True)
        subprocess.run(['bash', f'{TOOLS}/run3d.sh', 'render2', f'{mid}_fit', job], check=True, capture_output=True)
        new = {d: new_ratio(mid, d) for d in old}
        e = {d: old[d] / new[d] for d in old}
        fit['history'].append({'model_scale': fit['model_scale'][:], 'err': {d: round(e[d] - 1, 3) for d in e}})
        print(mid, 'iter', it, 'scale', [round(x, 3) for x in fit['model_scale']], 'ratio err', {d: f'{(e[d]-1)*100:+.1f}%' for d in e})
        if all(abs(v - 1) <= TOL for v in e.values()):
            break
        ex = float(np.clip((e['down'] * e['up']) ** 0.5, 0.85, 1.2))
        ez = float(np.clip(e['side'] / ex ** 0.35, 0.85, 1.2))
        sx, sy, sz = fit['model_scale']
        fit['model_scale'] = [float(np.clip(sx * ex, 0.75, 1.7)), sy, float(np.clip(sz * ez, 0.75, 1.7))]
        json.dump(fit, open(p, 'w'), indent=1)
    fit['final_err'] = fit['history'][-1]['err']
    json.dump(fit, open(p, 'w'), indent=1)
    return fit

if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[sys.argv.index('--iters') + 1]) if '--iters' in sys.argv else 4)
