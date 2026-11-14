"""Chân dung hội thoại còn thiếu → Muse (ảnh mẫu: phong cách portrait_quan_vu + khung đứng npc_<mã>_down).

  uv run --python 3.12 --with pillow --with numpy --with scipy python art/su_ky/muse_portraits/gen.py [--cut]

Ra: raw/<mã>.png, out/portrait_<mã>.png (cạnh dài 256, nền trong suốt).
"""
import os, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

H = Path(__file__).resolve().parent
R = H.parents[2]
sys.path.insert(0, str(R / 'art/gear_v2'))
import muse  # noqa: E402

SP = R / 'client/assets/sprites'
WHO = {
    'bang_thong': 'Pang Tong (Bàng Thống), brilliant but famously ugly strategist, swarthy face, thick brows, short scruffy beard, black scholar cap',
    'dao_khiem': 'Tao Qian (Đào Khiêm), elderly governor of Xu province, white hair and long white beard, kind tired face, dark official hat',
    'hoang_trung': 'Huang Zhong (Hoàng Trung), old veteran general, white hair, long white beard, fierce eyes, iron helmet and armor',
    'mi_truc': 'Mi Zhu (Mi Trúc), wealthy merchant turned official, round gentle face, neat black moustache, rich brown silk robe and cap',
    'phap_chinh': 'Fa Zheng (Pháp Chính), sharp clever strategist, thin face, narrow cunning eyes, short black beard, dark blue scholar robe',
    'tran_dang': 'Chen Deng (Trần Đăng), young scholar-official, calm smart face, short black beard, black official hat, grey-blue robe',
    'truong_lieu': 'Zhang Liao (Trương Liêu), fearsome Wei general, stern face, black beard, steel helmet with blue tassel, dark blue armor',
    'tu_thu': 'Xu Shu (Từ Thứ), former swordsman turned strategist, earnest face, short black beard, green scholar robe and headband',
    'tuan_du': 'Xun Yu (Tuân Úc), elegant noble chief advisor of Cao Cao, handsome refined face, thin moustache, tall black guan hat, purple robe',
}


def ref_npc(k):
    from PIL import Image
    im = Image.open(SP / f'npc_{k}_down.png').convert('RGBA').crop((0, 0, 128, 128))
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    p = H / f'raw/ref_{k}.png'
    bg.convert('RGB').resize((384, 384), Image.NEAREST).save(p)
    return str(p)


def gen(k):
    out = H / f'raw/{k}.png'
    if out.exists():
        return
    muse.gen(str(out), 'Dialogue portrait bust (head and shoulders, facing slightly left) of ' + WHO[k] +
             '. Match EXACTLY the art style of the first reference image (chibi-ish painted game portrait, thick dark outline, '
             'cel shading, rich colors). Keep the clothing colors and hairstyle of the small game sprite in the second reference '
             'image. Single character, no text, no frame. Flat solid magenta #FF00FF background.',
             size='1024x1024', refs=[str(SP / 'portrait_quan_vu.png'), ref_npc(k)])


def cut(k):
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    import importlib.util  # dùng chung tách nền / khử viền hồng với icon
    sp = importlib.util.spec_from_file_location('icon_gen', H.parent / 'muse_icons/gen.py')
    ig = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(ig)
    magmask, despill = ig.magmask, ig.despill
    a = np.asarray(Image.open(H / f'raw/{k}.png').convert('RGB'))
    m = ndimage.binary_opening(~magmask(a.astype(int)), iterations=1)
    lab, n = ndimage.label(m)
    if n:  # giữ khối lớn nhất (bỏ đốm lẻ)
        m = lab == (np.bincount(lab.ravel())[1:].argmax() + 1)
    ys, xs = np.nonzero(m)
    rgba = despill(np.dstack([a, m * 255]).astype(np.uint8)[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
    t = Image.fromarray(rgba, 'RGBA')
    k2 = 256 / max(t.size)
    os.makedirs(H / 'out', exist_ok=True)
    t.resize((round(t.width * k2), round(t.height * k2)), Image.LANCZOS).save(H / f'out/portrait_{k}.png')


if __name__ == '__main__':
    os.makedirs(H / 'raw', exist_ok=True)
    if '--cut' not in sys.argv:
        with ThreadPoolExecutor(int(os.environ.get('PAR', '5'))) as ex:
            list(ex.map(gen, WHO))
    for k in WHO:
        cut(k)
    print('DONE')
