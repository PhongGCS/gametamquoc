"""Sinh job render Godot cho 1 quái người theo mẫu vũ khí. python jobgen.py <mon_id> [--fit] → work/godot/jobs/<id>.json
Mẫu (template): blade | spear | bow | brute | caster  (đọc work/manifest.tsv hoặc art/v3/classify_149.tsv).
--fit: job nhỏ chỉ hàng idle (đo dáng để tự khớp tỉ lệ thân, fit.py)."""
import json, os, sys
R = '/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc'
W = R + '/art/v3/work'
SPR = R + '/client/assets/sprites'
H = 'res://glb/hero/anims.glb'      # clip của tướng v3 (pilot 1): Idle_02, Right_Hand_Sword_Slash, Attack, mage_soell_cast, Hit_Reaction_1, dying_backwards
C = 'res://glb/clips_v3.glb'        # mua 1 lần (pilot 2 / Phase A): Archery_Shot_1, Thrust_Slash, Punch_Forward_with_Both_Fists, Charged_Ground_Slam, Charged_Spell_Cast_1
MON_ROWS = [['idle', 4], ['walk', 6], ['atk', 6], ['hurt', 2], ['dead', 6]]
RA = ['RightShoulder', 'RightArm', 'RightForeArm', 'RightHand']
LA = ['LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand']
HEAD = ['neck', 'Head']
DAMP = {'idle': 0.3, 'walk': 0.3, 'hurt': 0.3, 'dead': 0.5}
CLAMP = {'yaw_min': -35, 'yaw_max': 15, 'pitch_max': 25}
W_ = lambda f: 'res://w/' + f
TEMPLATES = {
    'blade': {'weapon': {'tex': W_('weapon_dao_p1.png'), 'grip': [40.21, 76.68], 'len': 0.8, 'want': [-0.1, 1, 0.2]},
              'lock': [], 'atk': (H, 'Right_Hand_Sword_Slash', 0.09, 0.62), 'skill': (H, 'Attack', 0.05, 0.75)},
    'spear': {'weapon': {'tex': W_('weapon_thuong_p1.png'), 'grip': [39.86, 75.92], 'len': 0.88, 'want': [-0.08, 1, 0.15]},
              'lock': RA, 'atk': (C, 'Thrust_Slash', 0.0, 0.35), 'skill': (C, 'Thrust_Slash', 0.0, 0.6)},
    'bow':   {'weapon': {'tex': W_('weapon_cung_p1.png'), 'grip': [40.13, 55.8], 'len': 0.7, 'want': [0.05, 1, 0.1], 'bone': 'LeftHand'},
              'lock': LA, 'atk': (C, 'Archery_Shot_1', 0.2, 0.75), 'skill': (C, 'Archery_Shot_1', 0.1, 0.9)},
    'brute': {'weapon': None, 'lock': [], 'atk': (C, 'Punch_Forward_with_Both_Fists', 0.25, 0.7),
              'skill': (C, 'Charged_Ground_Slam', 0.05, 0.6), 'head': 1.2},
    'caster': {'weapon': {'tex': W_('weapon_truong_p1.png'), 'grip': [39.75, 65.84], 'len': 0.85, 'want': [-0.08, 1, 0.15]},
               'lock': RA, 'atk': (C, 'Charged_Spell_Cast_1', 0.1, 0.55), 'skill': (H, 'mage_soell_cast', 0.08, 0.72)},
}

def sheet_rows(mid):
    meta = json.load(open(SPR + '/sprites.json')).get('mon_' + mid, {})
    rows = meta.get('rows')
    if rows:
        out = [[k, v[1]] for k, v in sorted(rows.items(), key=lambda kv: kv[1][0])]
    else:
        out = [r[:] for r in MON_ROWS]
    return out, meta.get('cell', [128, 128]), meta.get('pivot')

def template_of(mid):
    p = W + '/manifest.tsv'
    if os.path.exists(p):
        for line in open(p).read().splitlines()[1:]:
            c = line.split('\t')
            if c[0] == mid and c[1]:
                return c[1]
    for line in open(R + '/art/v3/classify_149.tsv').read().splitlines()[1:]:
        c = line.split('\t')
        if c[1] == mid:
            return c[7]
    raise SystemExit('không rõ mẫu của ' + mid)

def build(mid, fit_only=False):
    t = template_of(mid)
    T = TEMPLATES[t]
    fitp = f'{W}/fit/{mid}.json'
    fit = json.load(open(fitp)) if os.path.exists(fitp) else {}
    rows_spec, cell, pivot = sheet_rows(mid)
    Rg = f'res://glb/{mid}_rigged.glb'
    Wk = f'res://glb/{mid}_walking.glb'
    rows = []
    lock = T['lock']
    rows.append({'row': 'idle', 'glb': Rg, 'src': H, 'clip': 'Idle_02', 'frames': 2 if fit_only else 4, 'mode': 'loop', 'rest_bones': HEAD + lock})
    if not fit_only:
        for name, n in rows_spec:
            if name == 'idle':
                continue
            if name == 'walk':
                rows.append({'row': 'walk', 'glb': Wk, 'clip': 'walking', 'frames': n, 'mode': 'loop', 'rest_bones': HEAD})
            elif name in ('atk', 'skill'):
                src, clip, t0, t1 = T[name]
                rows.append({'row': name, 'glb': Rg, 'src': src, 'clip': clip, 'frames': n, 'mode': 'once', 't0': t0, 't1': t1,
                             'face_fix': False, 'face_clamp': CLAMP})
            elif name == 'hurt':
                rows.append({'row': 'hurt', 'glb': Rg, 'src': H, 'clip': 'Hit_Reaction_1', 'frames': n, 'mode': 'once', 't0': 0.02, 't1': 0.07,
                             'face_fix': False, 'face_clamp': CLAMP})
            elif name == 'dead':
                rows.append({'row': 'dead', 'glb': Rg, 'src': H, 'clip': 'dying_backwards', 'frames': n, 'mode': 'once', 't0': 0.12, 't1': 0.98,
                             'inplace': True, 'face_fix': False, 'face_clamp': CLAMP})
            else:
                raise SystemExit(f'hàng lạ {name} ở {mid}')
    job = {'size': 384 if fit_only else 512, 'pitch': 12, 'ortho': 2.6, 'center_y': 0.9, 'outline': 0.03,
           'dirs': {'down': 0, 'side': 70, 'up': 180}, 'rows': rows,
           'bone_scale': {'Head': fit.get('head', T.get('head', 1.28))},
           'model_scale': fit.get('model_scale', [1, 1, 1]), 'template': t, 'cell': cell, 'pivot': pivot, 'rows_spec': rows_spec}
    if T['weapon']:
        job['weapon'] = dict(T['weapon'], damp=DAMP)
    name = f'{mid}_fit' if fit_only else mid
    os.makedirs(W + '/godot/jobs', exist_ok=True)
    json.dump(job, open(f'{W}/godot/jobs/{name}.json', 'w'), indent=1)
    return f'res://jobs/{name}.json'

if __name__ == '__main__':
    print(build(sys.argv[1], '--fit' in sys.argv))
