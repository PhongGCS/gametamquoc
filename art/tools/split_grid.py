"""Cắt ảnh lưới (GPT Image: nhiều nhân vật trong 1 ảnh) thành từng PNG nền trong suốt.

uv run --with pillow python art/tools/split_grid.py grid.png 3x3 outdir ten1 ten2 ... [--pad 8]
- Xoá nền magenta (#FF00FF, có dung sai) → alpha.
- Chia theo ô đều, rồi lấy khối hình lớn nhất trong mỗi ô (vùng không trong suốt),
  cắt sát + chừa --pad px. Phần của ô bên cạnh lấn vào bị bỏ.
- Báo ô nào chạm mép ô (có thể bị cụt) để kiểm tra lại.
"""
import sys
from collections import deque
from PIL import Image

def key_magenta(img):
    img = img.convert('RGBA'); px = img.load(); w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if r > 180 and b > 180 and g < 110 and abs(r - b) < 70:
                px[x, y] = (0, 0, 0, 0)
            elif r > 150 and b > 150 and g < r - 60 and g < b - 60:  # viền ám hồng → làm mờ
                px[x, y] = (r, g, b, 128)
    return img

def biggest_blob(cell):
    w, h = cell.size; a = cell.getchannel('A').load(); seen = bytearray(w * h); best = None
    for sy in range(h):
        for sx in range(w):
            if a[sx, sy] < 100 or seen[sy * w + sx]: continue
            q = deque([(sx, sy)]); seen[sy * w + sx] = 1; n = 0; x0, y0, x1, y1 = sx, sy, sx, sy
            while q:
                x, y = q.popleft(); n += 1
                x0, y0, x1, y1 = min(x0, x), min(y0, y), max(x1, x), max(y1, y)
                for nx, ny in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx] and a[nx, ny] >= 100:
                        seen[ny * w + nx] = 1; q.append((nx, ny))
            if not best or n > best[0]: best = (n, (x0, y0, x1 + 1, y1 + 1))
    return best[1] if best else None

def main():
    args = [x for x in sys.argv[1:]]; pad = 8
    if '--pad' in args: i = args.index('--pad'); pad = int(args[i + 1]); del args[i:i + 2]
    src, grid, out, names = args[0], args[1], args[2], args[3:]
    cols, rows = map(int, grid.lower().split('x'))
    img = key_magenta(Image.open(src)); W, H = img.size; cw, ch = W / cols, H / rows
    import os; os.makedirs(out, exist_ok=True)
    for k in range(min(len(names), cols * rows)):
        c, r = k % cols, k // cols
        box = (round(c * cw), round(r * ch), round((c + 1) * cw), round((r + 1) * ch))
        cell = img.crop(box); bb = biggest_blob(cell)
        if not bb: print(f'{names[k]}: ô trống'); continue
        edge = bb[0] <= 1 or bb[1] <= 1 or bb[2] >= cell.size[0] - 1 or bb[3] >= cell.size[1] - 1
        part = cell.crop(bb); res = Image.new('RGBA', (part.size[0] + 2 * pad, part.size[1] + 2 * pad))
        res.paste(part, (pad, pad)); res.save(f'{out}/{names[k]}.png')
        print(f'{names[k]}: {res.size[0]}x{res.size[1]}' + ('  ⚠ chạm mép ô, kiểm tra' if edge else ''))

main()
