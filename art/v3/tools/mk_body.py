"""body json cho multi-image-to-3d. python mk_body.py <name> <7|lite> <view>... (ảnh: work/muse/<name>_<view>.png)"""
import json, sys, base64
W = '/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/v3/work'
name, model = sys.argv[1], sys.argv[2]
views = [v for v in sys.argv[3:] if not v.startswith('--')]
du = lambda p: 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
b = {'image_urls': [du(f'{W}/muse/{name}_{v}.png') for v in views], 'should_texture': True, 'texture_resolution': '2k',
     'should_remesh': True, 'topology': 'quad', 'target_polycount': 20000, 'multi_view_thumbnails': True, 'target_formats': ['glb']}
if model == '7':
    b.update(ai_model='meshy-7.1', image_enhancement=False)
else:
    b.update(ai_model='meshy-6-lite', texture_model='meshy-7')
if '--no-apose' not in sys.argv:
    b['pose_mode'] = 'a-pose'
json.dump(b, open(f'{W}/meshy/{name}_i23d.json', 'w'))
print(name, model, [v for v in views if not v.startswith('--')])
