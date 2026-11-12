"""art/tools/make_npc_breath.py — sheet idle "thở" cho NPC đứng từ 1 ảnh tĩnh.

  uv run -q --with pillow python art/tools/make_npc_breath.py <out_dir> <npc.png>... [--height 96] [--gif ma1,ma2]

Định dạng giống client/assets/sprites/npc_luu_bi_down.png: 512×256 = 8 khung 128×128 (4 cột × 2 hàng),
nhân vật căn giữa ngang, chân (pivot) cách đáy 8 px, cao ~96 px (đo từ npc_luu_bi_down khung 0: bbox y 24..120).
Thở: phần thân trên (trên đường hông, 42% chiều cao tính từ đáy) giãn dọc 0 → 2% theo sin qua 8 khung,
neo ở đường hông nên chân đứng yên; biến dạng làm ở độ phân giải gốc rồi mới thu nhỏ.
Đầu ra: <out_dir>/npc_<mã>_down.png (mã = tên file ảnh), --gif thêm preview_<mã>.gif (phóng 2x).
"""
import argparse
import math
from pathlib import Path

from PIL import Image

FW = FH = 128
COLS, ROWS, N = 4, 2, 8
FOOT = 8          # px từ đáy khung tới chân
HIP = 0.42        # tỉ lệ chiều cao (từ đáy) giữ cố định
AMP = 0.02


def frames(src: Image.Image, height: int):
    src = src.convert("RGBA")
    src = src.crop(src.getbbox())
    w, h = src.size
    hip_y = round(h * (1 - HIP))
    legs = src.crop((0, hip_y, w, h))
    upper = src.crop((0, 0, w, hip_y))
    scale = min(height / h, (FW - 8) / w)
    out = []
    for k in range(N):
        s = 1 + AMP * (1 - math.cos(2 * math.pi * k / N)) / 2
        uh = round(hip_y * s)
        up = upper.resize((w, uh), Image.LANCZOS)
        big = Image.new("RGBA", (w, uh + legs.height), (0, 0, 0, 0))
        big.paste(up, (0, 0))
        big.alpha_composite(legs, (0, uh))      # chân đè lên mép nối
        # thu nhỏ: chiều cao theo khung 0 để chân cố định, phần trên dài thêm khi hít vào
        nw = max(1, round(w * scale))
        nh = max(1, round(big.height * scale))
        sm = big.resize((nw, nh), Image.LANCZOS)
        fr = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
        fr.alpha_composite(sm, ((FW - nw) // 2, FH - FOOT - nh))
        out.append(fr)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("srcs", nargs="+")
    ap.add_argument("--height", type=int, default=96)
    ap.add_argument("--gif", default="")
    a = ap.parse_args()
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    gifs = set(filter(None, a.gif.split(",")))
    for p in a.srcs:
        ma = Path(p).stem
        fr = frames(Image.open(p), a.height)
        sheet = Image.new("RGBA", (FW * COLS, FH * ROWS), (0, 0, 0, 0))
        for i, f in enumerate(fr):
            sheet.paste(f, ((i % COLS) * FW, (i // COLS) * FH))
        sheet.save(out / f"npc_{ma}_down.png")
        if ma in gifs:
            g = []
            for f in fr:
                bg = Image.new("RGBA", (FW, FH), (110, 120, 100, 255))
                bg.alpha_composite(f)
                g.append(bg.convert("RGB").resize((FW * 2, FH * 2), Image.NEAREST))
            g[0].save(out / f"preview_{ma}.gif", save_all=True, append_images=g[1:], duration=150, loop=0)
        print(ma, fr[0].getbbox())


if __name__ == "__main__":
    main()
