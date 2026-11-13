"""Va chạm phủ THÂN vật (nhà, lều, tháp, cây lớn) trong server/assets/collision.json.

uv run --with pillow python tools/gen_collision_body.py

Nhìn 3/4 từ trên: thân / mái nhà và tán cây vẽ lên phía Bắc chân đế. Nếu va chạm chỉ là chân đế thì người chơi,
quái, NPC đi được ra "sau" nhà / cây (đứng đè lên mái). Script đặt hình box cho các loại dưới đây phủ gần hết
khung ảnh thật (bỏ viền trong suốt, ở tỉ lệ vẽ 1.0, gốc = giữa chân):
  nhà / lều / tháp / công trình: rộng 90% · cao 80% khung ảnh (chừa mép mái / ngọn cờ);
  cây: rộng 45% · cao 70% (thân + tán, chừa mép tán cho đỡ vướng).
Cổng (gate*, *_gate, camp_gate, thach_mon), cầu, cờ, lửa, bụi... không đổi (đi qua được).
Dòng khác trong collision.json giữ nguyên. Chạy lại sau khi thêm ảnh nhà / cây mới, rồi build lại server.
"""
import glob, json, os, re
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPR = os.path.join(ROOT, 'client/assets/sprites')
COL = os.path.join(ROOT, 'server/assets/collision.json')

BUILD = re.compile(r'(^|_)(house|hut|tent|yurt|stable|granary|yamen|hall|pavilion|phu_thai_thu|cong_duong|dich_quan|nha_nguc|'
                   r'cung_mon|chuong_ngua|watchtower|beacon|tower|shop|forge|warehouse|guild_hall|store|shelter|lau|'
                   r'flooded_house|burnt_house|fish_store|market_stall|xinye_stall)(_\d)?$')
TREE = re.compile(r'(^|_)(tree|pine|willow|bamboo|camphor|poplar|ancient_tree|cay|dead_tree)(_burnt|_swamp)?$')
SKIP = re.compile(r'gate|thach_mon|bridge|cau$|_anim$|^wall|palace_wall')


def frame(k):
    f = os.path.join(SPR, f'prop_{k}.png')
    if not os.path.exists(f):
        return None
    im = Image.open(f)
    if os.path.exists(os.path.join(SPR, f'prop_{k}_anim.png')) and im.width > im.height * 1.5:
        im = im.crop((0, 0, im.height, im.height))
    b = im.getchannel('A').point(lambda a: 255 if a > 40 else 0).getbbox()
    return None if not b else (b[2] - b[0], b[3] - b[1])


def main():
    txt = open(COL, encoding='utf-8').read()
    props = json.loads(txt)['props']
    keys = set(props)
    for f in glob.glob(os.path.join(SPR, 'prop_*.png')):
        keys.add(os.path.basename(f)[5:-4])
    new = {}
    for k in sorted(keys):
        if SKIP.search(k) or not (BUILD.search(k) or TREE.search(k)):
            continue
        fr = frame(k)
        if not fr:
            continue
        w, h = fr
        if TREE.search(k):
            new[k] = {"shape": "box", "w": max(24, round(w * 0.45)), "h": max(30, round(h * 0.7)), "dy": -2}
        else:
            new[k] = {"shape": "box", "w": round(w * 0.9), "h": round(h * 0.8), "dy": -4}
    lines = txt.split('\n')
    done = set()
    for i, l in enumerate(lines):
        m = re.match(r'(\s*)"([^"]+)":\s*(\{.*\})(,?)\s*$', l)
        if m and m.group(2) in new and m.group(2) in props:
            lines[i] = '%s%s %s%s' % (m.group(1), (json.dumps(m.group(2)) + ':').ljust(17), json.dumps(new[m.group(2)]), m.group(4))
            done.add(m.group(2))
    add = [k for k in new if k not in done]
    out = '\n'.join(lines)
    if add:
        anchor = out.index('\n  },\n  "forbidden"')
        out = out[:anchor] + ',\n' + ',\n'.join('    %s %s' % ((json.dumps(k) + ':').ljust(17), json.dumps(new[k])) for k in add) + out[anchor:]
    json.loads(out)
    open(COL, 'w', encoding='utf-8').write(out)
    print(f'{len(done)} sửa, {len(add)} thêm')


if __name__ == '__main__':
    main()
