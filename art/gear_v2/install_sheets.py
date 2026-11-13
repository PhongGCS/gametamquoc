"""install_sheets.py: out/sheets/g2_<name>_<dir>.png (1x, ô 128) → client/assets/sprites/hero_g2_<name>_<dir>.png"""
import glob, os, re, shutil
n = 0
for f in glob.glob('out/sheets/g2_*_*.png'):
    b = os.path.basename(f)
    if '@2x' in b or not re.search(r'_(down|side|up)\.png$', b): continue
    shutil.copy(f, f'../../client/assets/sprites/hero_{b}'); n += 1
print('đã chép', n, 'sheet')
