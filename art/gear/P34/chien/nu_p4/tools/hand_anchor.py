"""
gear/tools/hand_anchor.py — điểm cầm + góc vũ khí từng frame (KE_HOACH_TRANG_BI §2.2) và kiểm chứng.

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/tools/hand_anchor.py [--check]

Đọc rigdata Godot của bản xem trước có vũ khí (gear/godot/rigdata_hero_chien_nu_p3dao_<dir>.json), tính biến đổi
toàn cục của xương `weapon` bằng đúng phép FK của rig/preview_py.py (global = parent · T · R · S, gốc = feet4),
ghi gear/sprites/hand_anchor.json. Toạ độ ô 1x = toạ độ ô 4x / 4 (assemble thu 512 -> 256 -> 128 đều, không dời gốc).
Mọi hero cùng hệ dùng chung rig vũ khí (cùng spec) -> 1 bảng cho hệ chien; nam/nữ sẽ thêm khi có spec nữ dùng lại.

--check: dựng lại mọi frame theo cách game làm (sheet giáp + mũ, vũ khí đứng xoay theo JSON, vẽ sau sheet nếu
front=false, trước nếu true) rồi so với bản chuẩn Godot (gear/work/godot/hero_chien_nu_p3dao).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

A = Path(__file__).resolve().parents[5]   # art/
sys.path.insert(0, str(A / "tools"))
from process_sprite import add_outer_outline, resize_premult  # noqa: E402

KLASS, HERO, TIER, WEAPON = "chien", "chien_nu", "p4", "dao_p4"
DIRS = ("down", "side", "up")
ROWS = ["idle", "walk", "attack", "cast", "hurt", "die", "gather", "ride_idle", "ride_walk"]
SPEC_EXTRA = {"side": {"bake_rot": -40}, "up": {"flip": True}}   # theo art/rig/specs/hero_chien_nu.py (part weapon)
sys.path.insert(0, str(A / "rig"))
from rig_build import HEIGHT4  # noqa: E402
# rig NỮ: đao ngắn hơn (height_frac 0,85 thay 0,95) và cầm ở grip_frac khác theo hướng -> gộp sẵn vào m / (x, y):
# game dùng NGUYÊN ảnh vũ khí chung (cỡ nam, grip 0,74), không cần biết rig nữ.
RIG_H, SPR_H, SPR_G = 0.85, 0.95, 0.74
RIG_G = {"down": 0.68, "up": 0.70, "side": 0.72}
KSC = RIG_H / SPR_H
HIMG = SPR_H * HEIGHT4 / 4                       # chiều cao ảnh vũ khí (nội dung) ở 1x


def mat(pos, rot, scl):
    c, s = math.cos(rot), math.sin(rot)
    return np.array([[c * scl[0], -s * scl[1], pos[0]], [s * scl[0], c * scl[1], pos[1]], [0, 0, 1]])


def frames_of(d):
    rd = json.loads((A / f"gear/P34/chien/nu_p4/godot/rigdata_hero_{HERO}_{TIER}dao_{d}.json").read_text())
    parent = {b: p for b, p, _ in rd["bones"]}
    rest = {b: tuple(pos) for b, _, pos in rd["bones"]}
    path = rd["bone_path"]
    out = {}
    for aname in ROWS:
        a = rd["anims"][aname]
        tr = a["tracks"]
        lst = []
        for f in range(a["frames"]):
            G = {}

            def glob(b):
                if b in G:
                    return G[b]
                p = path[b]
                m = mat(tr.get(f"{p}:position", [rest[b]] * (f + 1))[f], tr.get(f"{p}:rotation", [0] * (f + 1))[f],
                        tr.get(f"{p}:scale", [(1, 1)] * (f + 1))[f])
                base = mat(rd["feet4"], 0, (1, 1)) if parent[b] is None else glob(parent[b])
                G[b] = base @ m
                return G[b]

            g = glob("weapon")
            sw = f"{path['weapon']}/spr_weapon"
            st = f"{path['body']}/spr_torso"
            th = math.atan2(g[1, 0], g[0, 0])
            sx = math.hypot(g[0, 0], g[1, 0])
            sy = (g[0, 0] * g[1, 1] - g[0, 1] * g[1, 0]) / sx
            zw, zt = tr[f"{sw}:z_index"][f], tr[f"{st}:z_index"][f]
            zh = tr[f"{path['head']}/spr_head:z_index"][f]
            over_parts = []
            for sp in rd["sprites"]:
                k = f"{path[sp['bone']]}/spr_{sp['part']}"
                if sp["part"] in ("weapon", "tool") or not tr[f"{k}:visible"][f]:
                    continue
                if tr[f"{k}:z_index"][f] > zw:
                    over_parts.append(sp["part"])
            ex = SPEC_EXTRA.get(d, {})
            br = math.radians(ex.get("bake_rot", 0))
            Rb = np.array([[math.cos(br), -math.sin(br)], [math.sin(br), math.cos(br)]])
            F = np.diag([-1.0, 1.0]) if ex.get("flip") else np.eye(2)
            Lm = KSC * (g[:2, :2] @ F @ Rb)  # ảnh vũ khí đứng (px) -> ô (px), đã thu theo cỡ đao nữ
            off = Lm @ np.array([0.0, (SPR_G - RIG_G[d]) * HIMG])     # điểm grip ảnh (0,74) nằm dưới điểm cầm rig
            lst.append({"x": round(g[0, 2] / 4 + off[0], 2), "y": round(g[1, 2] / 4 + off[1], 2),
                        "m": [round(float(v), 4) for v in (Lm[0, 0], Lm[0, 1], Lm[1, 0], Lm[1, 1])],
                        "rot": round(math.degrees(th) + SPEC_EXTRA.get(d, {}).get("bake_rot", 0), 2),
                        "sx": round(sx * KSC, 4), "sy": round(sy * KSC, 4),
                        "visible": bool(tr[f"{sw}:visible"][f]), "z": int(zw), "front": bool(zw > zt),
                        "over": over_parts, "helm_over_weapon": bool(zh > zw)})
        out[aname] = lst
    return out


def build():
    wj = json.loads((A / f"gear/A/sprites/weapon_{WEAPON}.json").read_text())
    data = {
        "version": 1,
        "note": ("Điểm cầm vũ khí từng frame của sheet hero (ô 1x 128, gốc trên-trái ô). Cách vẽ: lấy ảnh vũ khí ĐỨNG "
                 "(weapon_<loai>_p<n>.png, mũi lên, ô 32×112), đặt điểm grip_px của ảnh trùng (x, y); nếu flip_h thì "
                 "lật ngang ảnh quanh grip; co giãn (sx, sy) rồi xoay rot độ (dương = chiều kim đồng hồ) quanh grip. "
                 "m = [a, b, c, d]: ma trận ĐẦY ĐỦ (đã gồm lật + nghiêng sẵn + co giãn xiên khi thân co giãn không đều, vd. "
                 "hurt): điểm ô = (x, y) + [[a, b], [c, d]] · (điểm ảnh − grip_px); Godot: Transform2D(Vector2(a, c), "
                 "Vector2(b, d), Vector2(x, y)) · dời(−grip_px). Ưu tiên dùng m; rot/sx/sy chỉ là gần đúng (bỏ xiên). "
                 "visible=false: ẩn (gather cầm cuốc). THỨ TỰ VẼ (mọi frame): sheet giáp hero_<hero>_p<n>_<dir> -> "
                 "[mũ/tóc nếu helm_over_weapon=false] -> vũ khí -> lớp fg hero_<hero>_p<n>_fg_<dir> (bộ phận vẽ ĐÈ lên "
                 "vũ khí ở frame đó: tay cầm, vai, thân...) -> [mũ/tóc nếu helm_over_weapon=true]. fg lấy theo vùng che "
                 "của khung chữ nhật trùm vũ khí (ngang 0,35 × dài, grip 74 %) nên dùng chung mọi vũ khí loại dao/thuong. "
                 "z / front / over chỉ để tham khảo. @2x: nhân x, y, grip_px với 2."),
        "cell": 128, "pivot": [64, 119],
        "rows": ROWS,
        "types": {"dao": {"height_frac": wj["height_frac"], "grip_frac": wj["grip_frac"],
                          "image_cell": wj["cell"], "grip_px": wj["grip_px"]}},
        "weapons": {f"weapon_{WEAPON}": {"type": "dao", "grip_px": wj["grip_px"]}},
        "classes": {KLASS: {"source_rig": f"art/rig/specs/hero_{HERO}.py (xương weapon)", "gender": "nu",
                            "rig_weapon": {"height_frac": RIG_H, "grip_frac": RIG_G,
                                           "note": "đã gộp vào m và (x, y): dùng nguyên ảnh vũ khí chung"},
                            "dirs": {}}},
    }
    for d in DIRS:
        data["classes"][KLASS]["dirs"][d] = {"flip_h": bool(SPEC_EXTRA.get(d, {}).get("flip")),
                                             "frames": frames_of(d)}
    p = A / "gear/P34/chien/nu_p4/hand_anchor_chien_nu.json"
    p.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace('},{"x"', '},\n{"x"'))
    return data


def place_weapon(wimg2, grip2, fr, flip):
    """vẽ vũ khí @2x vào ô 256 theo 1 frame JSON (như game), trả mảng RGBA 256×256."""
    if "m" in fr:
        L = np.array(fr["m"], float).reshape(2, 2)
    else:
        th = math.radians(fr["rot"])
        c, s = math.cos(th), math.sin(th)
        L = np.array([[c * fr["sx"], -s * fr["sy"]], [s * fr["sx"], c * fr["sy"]]])
        if flip:
            L = L @ np.diag([-1, 1])
    M = np.eye(3)
    M[:2, :2] = L
    M[:2, 2] = [fr["x"] * 2, fr["y"] * 2]
    M = M @ np.array([[1, 0, -grip2[0]], [0, 1, -grip2[1]], [0, 0, 1]])
    inv = np.linalg.inv(M)
    pm = np.asarray(wimg2).astype(float)
    pm[..., :3] *= pm[..., 3:4] / 255
    ch = [np.asarray(Image.fromarray(pm[..., i].astype(np.float32), "F").transform(
        (256, 256), Image.AFFINE, tuple(inv[:2].flatten()), resample=Image.BILINEAR)) for i in range(4)]
    o = np.dstack(ch)
    a = o[..., 3:4]
    o[..., :3] = np.where(a > 0, o[..., :3] * 255 / np.maximum(a, 1e-6), 0)
    return o.clip(0, 255).astype(np.uint8)


def over(dst, src):
    a = Image.fromarray(dst)
    a.alpha_composite(Image.fromarray(src))
    return np.asarray(a)


def check(data):
    S, Gd = A / "gear/P34/chien/nu_p4/sprites", A / f"gear/P34/chien/nu_p4/work/godot/hero_{HERO}_{TIER}dao"
    w2 = Image.open(A / f"gear/A/sprites/weapon_{WEAPON}@2x.png").convert("RGBA")
    grip2 = [v * 2 for v in data["types"]["dao"]["grip_px"]]
    tiles, stats = [], []
    for d in DIRS:
        dd = data["classes"][KLASS]["dirs"][d]
        sheet = np.asarray(Image.open(S / f"hero_{HERO}_{TIER}_{d}.png").convert("RGBA"))
        helm = np.asarray(Image.open(S / f"helm_{KLASS}_{TIER}_nu_{d}.png").convert("RGBA"))
        fgs = np.asarray(Image.open(S / f"hero_{HERO}_{TIER}_fg_{d}.png").convert("RGBA"))
        ref = np.asarray(Image.open(Gd / f"hero_{HERO}_{TIER}dao_{d}.png").convert("RGBA"))
        base = over(sheet, helm)
        for r, an in enumerate(ROWS):
            for f, fr in enumerate(dd["frames"][an]):
                sl = np.s_[r * 128:(r + 1) * 128, f * 128:(f + 1) * 128]
                b, rf = base[sl], ref[sl]
                if not fr["visible"]:
                    continue
                w1 = resize_premult(place_weapon(w2, grip2, fr, dd["flip_h"]), (128, 128))
                sh, hm, fg = sheet[sl], helm[sl], fgs[sl]
                if fr["helm_over_weapon"]:
                    ours = over(over(over(sh, w1), fg), hm)
                else:
                    ours = over(over(over(sh, hm), w1), fg)
                # vùng vũ khí thấy được = khác với sheet không vũ khí
                m_ref = np.any(np.abs(rf.astype(int) - b.astype(int)) > 24, -1)
                m_our = np.any(np.abs(ours.astype(int) - b.astype(int)) > 24, -1)
                # vùng vũ khí toàn phần (kể cả phần bị che) để đo tâm: alpha của vũ khí đặt riêng
                iou = (m_ref & m_our).sum() / max((m_ref | m_our).sum(), 1)
                cy_r, cx_r = np.argwhere(m_ref).mean(0) if m_ref.any() else (0, 0)
                cy_o, cx_o = np.argwhere(m_our).mean(0) if m_our.any() else (0, 0)
                diff = int(np.any(np.abs(ours.astype(int) - rf.astype(int)) > 40, -1).sum())
                stats.append((d, an, f, iou, math.hypot(cx_r - cx_o, cy_r - cy_o), diff, fr["helm_over_weapon"]))
                if (an, f) in {("idle", 0), ("walk", 2), ("attack", 0), ("attack", 4), ("cast", 3)}:
                    tiles.append((d, an, f, rf, ours))
    # ảnh so sánh: mỗi cặp = chuẩn Godot | dựng theo JSON (nền cỏ, phóng 3x)
    W = Image.new("RGB", (len(tiles) // 3 * 2 * 384 if tiles else 1, 3 * 384 + 0), (40, 40, 40))
    per = len(tiles) // 3
    for i, (d, an, f, rf, ours) in enumerate(tiles):
        row, col = DIRS.index(d), i % per
        for k, im in enumerate((rf, ours)):
            t = Image.new("RGBA", (128, 128), (125, 179, 90, 255))
            t.alpha_composite(Image.fromarray(im))
            W.paste(t.resize((384, 384), Image.NEAREST).convert("RGB"), ((2 * col + k) * 384, row * 384))
    W.save(A / "gear/P34/chien/nu_p4/work/anchor_check.png")
    ious = [s[3] for s in stats]
    print(f"{len(stats)} frame có vũ khí: IoU vùng vũ khí TB {np.mean(ious):.3f}, min {min(ious):.3f}; "
          f"lệch tâm vùng vũ khí TB {np.mean([s[4] for s in stats]):.2f}px, max {max(s[4] for s in stats):.2f}px")
    for d in DIRS:
        ss = [s for s in stats if s[0] == d]
        print(f"  {d}: IoU min {min(s[3] for s in ss):.3f}, TB {np.mean([s[3] for s in ss]):.3f}; "
              f"px lệch TB {np.mean([s[5] for s in ss]):.1f}")
    print("Tệ nhất:")
    for s in sorted(stats, key=lambda t: t[3])[:8]:
        print(f"  {s[0]}/{s[1]}#{s[2]}: IoU {s[3]:.3f}, lệch tâm {s[4]:.2f}px, px khác {s[5]}, helm_over={s[6]}")


def geom_check(data):
    """chỉ hình học: vũ khí đặt riêng (không sheet). Chuẩn = texture weapon của rig đặt bằng FK như preview_py (4x)."""
    w2 = Image.open(A / f"gear/A/sprites/weapon_{WEAPON}@2x.png").convert("RGBA")
    grip2 = [v * 2 for v in data["types"]["dao"]["grip_px"]]
    res = []
    for d in DIRS:
        rd = json.loads((A / f"gear/P34/chien/nu_p4/godot/rigdata_hero_{HERO}_{TIER}dao_{d}.json").read_text())
        parent = {b: p for b, p, _ in rd["bones"]}
        rest = {b: tuple(pos) for b, _, pos in rd["bones"]}
        path = rd["bone_path"]
        spw = next(x for x in rd["sprites"] if x["part"] == "weapon")
        tex = Image.open(A / "gear/P34/chien/nu_p4/godot" / spw["tex"]).convert("RGBA")
        dd = data["classes"][KLASS]["dirs"][d]
        for an in ROWS:
            tr = rd["anims"][an]["tracks"]
            for f, fr in enumerate(dd["frames"][an]):
                if not fr["visible"]:
                    continue
                G = {}

                def glob(b):
                    if b in G:
                        return G[b]
                    p = path[b]
                    m = mat(tr.get(f"{p}:position", [rest[b]] * (f + 1))[f], tr.get(f"{p}:rotation", [0] * (f + 1))[f],
                            tr.get(f"{p}:scale", [(1, 1)] * (f + 1))[f])
                    base = mat(rd["feet4"], 0, (1, 1)) if parent[b] is None else glob(parent[b])
                    G[b] = base @ m
                    return G[b]

                M = glob("weapon") @ mat(spw["pos"], 0, (1, 1))
                ref4 = tex.transform((512, 512), Image.AFFINE, tuple(np.linalg.inv(M)[:2].flatten()),
                                     resample=Image.BILINEAR)
                # chuẩn cũng thêm viền ngoài 2 px @2x như ảnh vũ khí xuất ra (rig chỉ kẻ viền ở bước ghép sheet)
                ref = resize_premult(add_outer_outline(resize_premult(np.asarray(ref4), (256, 256)), 2), (128, 128))
                ours = resize_premult(place_weapon(w2, grip2, fr, dd["flip_h"]), (128, 128))
                mr, mo = ref[..., 3] > 127, ours[..., 3] > 127
                iou = (mr & mo).sum() / max((mr | mo).sum(), 1)
                # điểm cầm chuẩn = gốc xương weapon (FK) so với điểm ghi trong JSON
                g = glob("weapon")
                Lm = np.array(fr["m"]).reshape(2, 2)        # điểm cầm rig = (x, y) − m·(0, (0,74 − g)·H)
                back = np.array([fr["x"], fr["y"]]) - Lm @ np.array([0.0, (SPR_G - RIG_G[d]) * HIMG])
                gerr = math.hypot(g[0, 2] / 4 - back[0], g[1, 2] / 4 - back[1])
                cr, co = np.argwhere(mr).mean(0), np.argwhere(mo).mean(0)
                res.append((d, an, f, iou, gerr, float(np.hypot(*(cr - co)))))
    print(f"Hình học (vũ khí riêng, {len(res)} frame): IoU alpha TB {np.mean([r[3] for r in res]):.3f}, "
          f"min {min(r[3] for r in res):.3f}; lệch grip max {max(r[4] for r in res):.3f}px; "
          f"lệch tâm vũ khí TB {np.mean([r[5] for r in res]):.2f}px, max {max(r[5] for r in res):.2f}px")
    for r in sorted(res, key=lambda t: t[3])[:4]:
        print(f"  tệ nhất {r[0]}/{r[1]}#{r[2]}: IoU {r[3]:.3f}, lệch tâm {r[5]:.2f}px")


if __name__ == "__main__":
    data = build()
    if "--check" in sys.argv:
        geom_check(data)
        check(data)
