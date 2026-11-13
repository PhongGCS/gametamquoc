"""art/tools/su_ky_to_client.py — chép ảnh Sử Ký (art/su_ky/) vào client (T11–T16).

  uv run -q --with pillow python art/tools/su_ky_to_client.py

- portraits/*.png      → client/assets/sprites/portrait_<mã>.png (cạnh dài 256)
- sheets/npc_*_down    → client/assets/sprites/ (giữ nguyên 512×256; không ghi đè sprite NPC đã có)
- icons/*.png          → icon_<mã>.png 64×64
- mon/mon_<mã>_<hướng> → sheet 1 hàng 4 khung "thở" (ô 128, kỵ binh 160×128), cao ~ quái cũ cùng loại
- map/**/terrain_*     → 512×512 (tile), prop_* → ô vuông 128/256/384/512 (tường dọc 128×384), chân cách đáy 8 px
- sk_*.png             → client/assets/su_ky/sk_<năm>_*.webp (rộng 1024, q=80)
Meta ghi vào client/assets/sprites/sprites.json: một dòng mỗi mục, mục cũ giữ nguyên, mục mới thêm cuối.
Chạy lại bao nhiêu lần cũng được.
"""
import glob
import json
import math
import os
import re

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ART = os.path.join(ROOT, "art/su_ky")
SPR = os.path.join(ROOT, "client/assets/sprites")
SK = os.path.join(ROOT, "client/assets/su_ky")
MANIFEST = os.path.join(SPR, "sprites.json")
LOTS = ["test", "mau184", "lo2_184_191", "lo3_192", "lo4_193_208", "lo5_209_222", "lo6_222_235", "lo7_228_280"]  # sau ghi đè trước

meta = {}
count = {}


def bump(k):
    count[k] = count.get(k, 0) + 1


def crop(im):
    im = im.convert("RGBA")
    bb = im.getbbox()
    return im.crop(bb) if bb else im


def fit(im, w, h):
    s = min(w / im.width, h / im.height)
    return im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)


def portraits():
    for lot in LOTS:
        for f in sorted(glob.glob(os.path.join(ART, lot, "portraits/*.png"))):
            ma = os.path.splitext(os.path.basename(f))[0]
            im = Image.open(f).convert("RGBA")
            s = 256 / max(im.size)
            if s < 1:
                im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
            im.save(os.path.join(SPR, f"portrait_{ma}.png"), optimize=True)
            bump("portrait")


def npcs():
    for f in sorted(glob.glob(os.path.join(ART, "sheets/npc_*_down.png"))):
        name = os.path.basename(f)
        code = name[:-4]
        dst = os.path.join(SPR, name)
        if os.path.exists(dst) and os.system(f"git -C '{ROOT}' ls-files --error-unmatch '{dst}' >/dev/null 2>&1") == 0:
            print("bỏ (đã có trong git):", name)
            continue
        Image.open(f).save(dst, optimize=True)
        meta[code] = {"cell": [128, 128], "pivot": [64, 120]}
        bump("npc")


def icons():
    for lot in LOTS:
        for f in sorted(glob.glob(os.path.join(ART, lot, "icons/*.png"))):
            ma = os.path.splitext(os.path.basename(f))[0]
            im = fit(crop(Image.open(f)), 60, 60)
            out = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            out.alpha_composite(im, ((64 - im.width) // 2, (64 - im.height) // 2))
            out.save(os.path.join(SPR, f"icon_{ma}.png"), optimize=True)
            meta[f"icon_{ma}"] = {"cell": [64, 64], "pivot": [32, 32]}
            bump("icon")


# quái: cao hiển thị theo quái cũ (lính ~98 px trong ô 128), tinh anh cao hơn, kỵ binh ô 160
MON_H = {"thap_thuong_thi": 110, "khuong_ky": 112, "khuong_cung_ky": 112}
MON_WIDE = {"khuong_ky", "khuong_cung_ky"}


def breath(src, fw, fh, height, n=4, amp=0.02, hip=0.42, foot=8):
    src = crop(src)
    w, h = src.size
    hip_y = round(h * (1 - hip))
    legs = src.crop((0, hip_y, w, h))
    upper = src.crop((0, 0, w, hip_y))
    scale = min(height / h, (fw - 6) / w)
    out = []
    for k in range(n):
        s = 1 + amp * (1 - math.cos(2 * math.pi * k / n)) / 2
        uh = round(hip_y * s)
        big = Image.new("RGBA", (w, uh + legs.height), (0, 0, 0, 0))
        big.paste(upper.resize((w, uh), Image.LANCZOS), (0, 0))
        big.alpha_composite(legs, (0, uh))
        sm = big.resize((max(1, round(w * scale)), max(1, round(big.height * scale))), Image.LANCZOS)
        fr = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        fr.alpha_composite(sm, ((fw - sm.width) // 2, fh - foot - sm.height))
        out.append(fr)
    return out


def mons():
    rows = {"idle": [0, 4], "walk": [0, 4], "atk": [0, 4], "hurt": [0, 2], "dead": [0, 1]}
    for lot in LOTS:
        for f in sorted(glob.glob(os.path.join(ART, lot, "mon/mon_*_*.png"))):
            code = os.path.splitext(os.path.basename(f))[0]
            m = re.match(r"mon_(.+)_(down|side|up)$", code)
            if not m:
                continue
            ma = m.group(1)
            fw = 160 if ma in MON_WIDE else 128
            fr = breath(Image.open(f), fw, 128, MON_H.get(ma, 98))
            sheet = Image.new("RGBA", (fw * 4, 128), (0, 0, 0, 0))
            for i, x in enumerate(fr):
                sheet.paste(x, (i * fw, 0))
            sheet.save(os.path.join(SPR, code + ".png"), optimize=True)
            e = {"cell": [fw, 128], "pivot": [fw // 2, 120], "rows": rows, "fps": 4, "note": "Sử Ký: ảnh tĩnh + thở (chưa có khung đi/đánh)"}
            meta[code] = e
            meta[f"mon_{ma}"] = e
            bump("mon")


BIG = ("wall", "watchtower", "beacon", "palace", "vach", "granary", "stable", "phu_thai_thu", "cung_mon", "thach_mon",
       "_cau", "go_lan", "corner")
SMALL = ("rock", "saddles", "trough", "baskets", "lu_huong", "ding", "coc_go", "bao_cat", "lu_dau", "campfire",
         "weapon_rack", "thorn_bush", "tea_bushes", "stone_lions", "que_pillars", "cot_ngua", "khien_ten", "gieng", "bia_tap")


def prop_cell(code):
    if code.endswith("_v") and code.startswith("prop_wall"):
        return (128, 384)
    if code.startswith("prop_gate"):
        return (512, 512)
    if any(k in code for k in BIG):
        return (384, 384)
    if any(k in code for k in SMALL):
        return (128, 128)
    return (256, 256)


# ảnh đã chỉnh sau khi chép (art/tools/su_ky_walls.py, su_ky_terrain.py đọc bản gốc ở art/su_ky/walls_src, terrain_src):
# không chép đè nữa
POST = {f"prop_wall_{s}{x}" for s in ("uyen", "truong_sa", "dich_kinh", "truong_an") for x in ("", "_v", "_corner")} | {
    "terrain_uyen_thanh", "terrain_luong_chau"}


def maps():
    files = sorted(glob.glob(os.path.join(ART, "*/map/**/*.png"), recursive=True))
    files.append(os.path.join(ART, "mau184/terrain_uyen_thanh.png"))
    for f in files:
        code = os.path.splitext(os.path.basename(f))[0]
        if code.endswith("_2x2") or code in POST:
            continue
        im = Image.open(f).convert("RGBA")
        if code.startswith("terrain_"):
            if im.size != (512, 512):
                im = im.resize((512, 512), Image.LANCZOS)
            im.save(os.path.join(SPR, code + ".png"), optimize=True)
            meta[code] = {"cell": [512, 512], "pivot": [256, 256], "tile": True}
            bump("terrain")
            continue
        if not code.startswith("prop_"):
            continue
        cw, ch = prop_cell(code)
        if (cw, ch) == (128, 384):
            # tường dọc @2x 256×768 → 128×384, giữ nguyên bố cục (không cắt bbox)
            out = im.resize((128, 384), Image.LANCZOS)
        else:
            sm = fit(crop(im), cw - 4, ch - 10)
            out = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
            out.alpha_composite(sm, ((cw - sm.width) // 2, ch - 8 - sm.height))
        out.save(os.path.join(SPR, code + ".png"), optimize=True)
        meta[code] = {"cell": [cw, ch], "pivot": [cw // 2, ch - 8]}
        bump("prop")


def sk():
    os.makedirs(SK, exist_ok=True)
    files = sorted(glob.glob(os.path.join(ART, "*/sk/sk_*.png")) + glob.glob(os.path.join(ART, "mau184/sk_*.png")))
    for f in files:
        name = os.path.splitext(os.path.basename(f))[0]
        im = Image.open(f).convert("RGB")
        if im.width > 1024:
            im = im.resize((1024, round(im.height * 1024 / im.width)), Image.LANCZOS)
        im.save(os.path.join(SK, name + ".webp"), "WEBP", quality=80, method=6)
        bump("sk")


def write_manifest():
    lines = open(MANIFEST, encoding="utf-8").read().rstrip().splitlines()
    assert lines[0].strip() == "{" and lines[-1].strip() == "}"
    body = [l.rstrip().rstrip(",") for l in lines[1:-1] if l.strip()]
    keys = [json.loads("{" + l + "}") for l in body]
    idx = {list(k)[0]: i for i, k in enumerate(keys)}
    for k, v in meta.items():
        l = "  " + json.dumps(k, ensure_ascii=False) + ": " + json.dumps(v, ensure_ascii=False)
        if k in idx:
            body[idx[k]] = l
        else:
            idx[k] = len(body)
            body.append(l)
    open(MANIFEST, "w", encoding="utf-8").write("{\n" + ",\n".join(body) + "\n}\n")
    json.load(open(MANIFEST, encoding="utf-8"))


if __name__ == "__main__":
    portraits()
    npcs()
    icons()
    mons()
    maps()
    sk()
    write_manifest()
    print(count)
