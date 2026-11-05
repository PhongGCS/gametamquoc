"""
gear/A/tools/hand_anchor_a.py — hand_anchor cho hệ muu / cung (cùng cấu trúc gear/sprites/hand_anchor.json của chien).

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/A/tools/hand_anchor_a.py muu|cung [--check]

Nguồn: rigdata Godot của rig GỐC hero_<hệ>_nam (gear/A/godot, dựng bằng RIG_SPECS=gear/A/specs), FK như rig/preview_py.py.
`flip` / `bake_rot` của vũ khí đọc thẳng từ part `weapon` trong art/rig/specs/hero_<hệ>_nam.py.
Ra gear/A/hand_anchor_<hệ>.json (luồng chính gộp vào client/assets/sprites/hand_anchor.json, khoá classes.<hệ>).

--check:
  1. hình học: vũ khí GỐC của rig (feather_fan_v1 / bow_v1) xuất thành ảnh đứng (cách xuất như weapon_a.py, cùng
     height_frac / grip_frac của spec), đặt theo JSON, so với texture vũ khí của rig đặt bằng FK -> IoU, lệch điểm cầm.
  2. ghép cả frame: sheet KHÔNG vũ khí (hero_<hệ>_nam_nowpn, render Python) + vũ khí gốc theo JSON
     (sau sheet nếu front=false, trước nếu true) so với sheet có vũ khí (render Python cùng rig).
Hệ muu / cung chưa có lớp fg (chưa có giáp phẩm) -> thứ tự vẽ tạm: front=false: vũ khí -> sheet; front=true: sheet -> vũ khí.
"""
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

A = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(A / "tools"))
sys.path.insert(0, str(A / "gear/A/tools"))
sys.path.insert(0, str(A / "rig"))
from process_sprite import add_outer_outline, resize_premult  # noqa: E402
from weapon_a import TYPES  # noqa: E402

G = A / "gear/A/godot"
DIRS = ("down", "side", "up")
ROWS = ["idle", "walk", "attack", "cast", "hurt", "die", "gather", "ride_idle", "ride_walk"]
ORIG_W = {"muu": ("feather_fan_v1.png", "quat"), "cung": ("bow_v1.png", "cung")}
CLASS_TYPES = {"chien": ("dao", "thuong"), "muu": ("quat", "truong"), "cung": ("cung", "no")}


def mat(pos, rot, scl):
    c, s = math.cos(rot), math.sin(rot)
    return np.array([[c * scl[0], -s * scl[1], pos[0]], [s * scl[0], c * scl[1], pos[1]], [0, 0, 1]])


def spec_of(k):
    s = importlib.util.spec_from_file_location("s", A / f"rig/specs/hero_{k}_nam.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def wpart(spec, d):
    return next(p for p in spec.DIRS[d]["parts"] if p["name"] == "weapon")


def fk(rd, tr, f):
    parent = {b: p for b, p, _ in rd["bones"]}
    rest = {b: tuple(pos) for b, _, pos in rd["bones"]}
    path = rd["bone_path"]
    Gc = {}

    def glob(b):
        if b in Gc:
            return Gc[b]
        p = path[b]
        m = mat(tr.get(f"{p}:position", [rest[b]] * (f + 1))[f], tr.get(f"{p}:rotation", [0] * (f + 1))[f],
                tr.get(f"{p}:scale", [(1, 1)] * (f + 1))[f])
        base = mat(rd["feet4"], 0, (1, 1)) if parent[b] is None else glob(parent[b])
        Gc[b] = base @ m
        return Gc[b]
    return glob


def frames_of(k, d, spec):
    rd = json.loads((G / f"rigdata_hero_{k}_nam_{d}.json").read_text())
    path = rd["bone_path"]
    wp = wpart(spec, d)
    br = math.radians(wp.get("bake_rot", 0))
    Rb = np.array([[math.cos(br), -math.sin(br)], [math.sin(br), math.cos(br)]])
    F = np.diag([-1.0, 1.0]) if wp.get("flip") else np.eye(2)
    out = {}
    for an in ROWS:
        tr = rd["anims"][an]["tracks"]
        lst = []
        for f in range(rd["anims"][an]["frames"]):
            g = fk(rd, tr, f)("weapon")
            sw = f"{path['weapon']}/spr_weapon"
            zw = tr[f"{sw}:z_index"][f]
            zt = tr[f"{path['body']}/spr_torso:z_index"][f]
            zh = tr[f"{path['head']}/spr_head:z_index"][f]
            over_parts = [sp["part"] for sp in rd["sprites"]
                          if sp["part"] not in ("weapon", "tool")
                          and tr[f"{path[sp['bone']]}/spr_{sp['part']}:visible"][f]
                          and tr[f"{path[sp['bone']]}/spr_{sp['part']}:z_index"][f] > zw]
            th = math.atan2(g[1, 0], g[0, 0])
            sx = math.hypot(g[0, 0], g[1, 0])
            sy = (g[0, 0] * g[1, 1] - g[0, 1] * g[1, 0]) / sx
            Lm = g[:2, :2] @ F @ Rb
            lst.append({"x": round(g[0, 2] / 4, 2), "y": round(g[1, 2] / 4, 2),
                        "m": [round(float(v), 4) for v in (Lm[0, 0], Lm[0, 1], Lm[1, 0], Lm[1, 1])],
                        "rot": round(math.degrees(th) + wp.get("bake_rot", 0), 2),
                        "sx": round(sx, 4), "sy": round(sy, 4),
                        "visible": bool(tr[f"{sw}:visible"][f]), "z": int(zw), "front": bool(zw > zt),
                        "over": over_parts, "helm_over_weapon": bool(zh > zw)})
        out[an] = lst
    return out


def build(k):
    spec = spec_of(k)
    types = {}
    for t, v in TYPES.items():
        types[t] = {"height_frac": v["height_frac"], "grip_frac": v["grip_frac"], "image_cell": [32, 112]}
        if "dir_rot" in v:   # xoay THÊM ảnh vũ khí quanh grip trước khi áp m (độ, dương = chiều kim đồng hồ)
            types[t]["dir_rot"] = v["dir_rot"]
    data = {
        "version": 1,
        "note": ("Cùng cấu trúc và cách dùng như classes.chien (xem note của hand_anchor.json). Hệ này chưa có lớp fg "
                 "(chưa có giáp phẩm): tạm vẽ vũ khí SAU sheet khi front=false, TRƯỚC sheet khi front=true. "
                 "Khi có giáp phẩm sẽ thêm lớp fg như chien. grip_px của từng ảnh: weapon_<loai>_p<n>.json. "
                 "types.<loai>.dir_rot (nếu có): xoay thêm ảnh vũ khí quanh grip theo hướng TRƯỚC khi áp m, tức "
                 "m' = m · R(dir_rot) (vd. nỏ hướng side 90°: cánh nỏ chĩa ra trước)."),
        "cell": 128, "pivot": [64, 119], "rows": ROWS, "types": types,
        "classes": {k: {"source_rig": f"art/rig/specs/hero_{k}_nam.py (xương weapon)",
                        "weapon_types": list(CLASS_TYPES[k]), "dirs": {}}},
    }
    for d in DIRS:
        data["classes"][k]["dirs"][d] = {"flip_h": bool(wpart(spec, d).get("flip")),
                                         "bake_rot": wpart(spec, d).get("bake_rot", 0), "frames": frames_of(k, d, spec)}
    p = A / f"gear/A/hand_anchor_{k}.json"
    p.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace('},{"x"', '},\n{"x"'))
    return data, spec


def place(wimg2, grip2, fr, size=256, extra_rot=0):
    L = np.array(fr["m"], float).reshape(2, 2)
    if extra_rot:
        r = math.radians(extra_rot)
        L = L @ np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]])
    M = np.eye(3)
    M[:2, :2] = L
    M[:2, 2] = [fr["x"] * 2, fr["y"] * 2]
    M = M @ np.array([[1, 0, -grip2[0]], [0, 1, -grip2[1]], [0, 0, 1]])
    inv = np.linalg.inv(M)
    pm = np.asarray(wimg2).astype(float)
    pm[..., :3] *= pm[..., 3:4] / 255
    ch = [np.asarray(Image.fromarray(pm[..., i].astype(np.float32), "F").transform(
        (size, size), Image.AFFINE, tuple(inv[:2].flatten()), resample=Image.BILINEAR)) for i in range(4)]
    o = np.dstack(ch)
    a = o[..., 3:4]
    o[..., :3] = np.where(a > 0, o[..., :3] * 255 / np.maximum(a, 1e-6), 0)
    return o.clip(0, 255).astype(np.uint8)


def standing(img_path, loai, frac_h, frac_g):
    """xuất vũ khí gốc thành ảnh đứng @2x (như weapon_a.export, không ép màu) với tỉ lệ của spec."""
    from rig_build import HEIGHT4
    piece = np.asarray(Image.open(img_path).convert("RGBA"))
    ys = np.nonzero(piece[..., 3].any(1))[0]
    xs = np.nonzero(piece[..., 3].any(0))[0]
    piece = piece[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h2 = frac_h * HEIGHT4 / 2
    s = h2 / piece.shape[0]
    small = resize_premult(piece, (max(1, round(piece.shape[1] * s)), round(h2)))
    iy = np.nonzero(piece[..., 3] > 127)[0]
    gy = iy.min() + frac_g * (iy.max() - iy.min() + 1)
    row = np.nonzero(piece[int(gy), :, 3] > 127)[0]
    gx = row.mean()
    W2, H2 = 64, 224
    cell = np.zeros((H2, W2, 4), np.uint8)
    ox, oy = round(W2 / 2 - gx * s), (H2 - small.shape[0]) // 2
    x0, x1 = max(0, ox), min(W2, ox + small.shape[1])
    cell[oy:oy + small.shape[0], x0:x1] = small[:, x0 - ox:x1 - ox]
    cell = add_outer_outline(cell, 2)
    return Image.fromarray(cell), [ox + gx * s, oy + gy * s]


def check(k, data, spec):
    fname, loai = ORIG_W[k]
    res, comp, tiles = [], [], []
    for d in DIRS:
        wp = wpart(spec, d)
        w2, grip2 = standing(A / f"buoc2/work/rgba/{fname}", loai, wp["height_frac"], wp["grip_frac"])
        rd = json.loads((G / f"rigdata_hero_{k}_nam_{d}.json").read_text())
        spw = next(x for x in rd["sprites"] if x["part"] == "weapon")
        tex = Image.open(G / spw["tex"]).convert("RGBA")
        dd = data["classes"][k]["dirs"][d]
        with_w = np.asarray(Image.open(A / f"gear/A/work/py/hero_{k}_nam/hero_{k}_nam_{d}.png").convert("RGBA"))
        no_w = np.asarray(Image.open(A / f"gear/A/work/py/hero_{k}_nam_nowpn/hero_{k}_nam_nowpn_{d}.png").convert("RGBA"))
        for r, an in enumerate(ROWS):
            tr = rd["anims"][an]["tracks"]
            for f, fr in enumerate(dd["frames"][an]):
                if not fr["visible"]:
                    continue
                g = fk(rd, tr, f)("weapon")
                M = g @ mat(spw["pos"], 0, (1, 1))
                ref4 = tex.transform((512, 512), Image.AFFINE, tuple(np.linalg.inv(M)[:2].flatten()),
                                     resample=Image.BILINEAR)
                ref = resize_premult(add_outer_outline(resize_premult(np.asarray(ref4), (256, 256)), 2), (128, 128))
                w1 = resize_premult(place(w2, grip2, fr), (128, 128))
                mr, mo = ref[..., 3] > 127, w1[..., 3] > 127
                iou = (mr & mo).sum() / max((mr | mo).sum(), 1)
                gerr = math.hypot(g[0, 2] / 4 - fr["x"], g[1, 2] / 4 - fr["y"])
                cr, co = np.argwhere(mr).mean(0), np.argwhere(mo).mean(0)
                res.append((d, an, f, iou, gerr, float(np.hypot(*(cr - co)))))
                sl = np.s_[r * 128:(r + 1) * 128, f * 128:(f + 1) * 128]
                base, truth = Image.fromarray(no_w[sl]), with_w[sl]
                if fr["front"]:
                    base.alpha_composite(Image.fromarray(w1))
                    ours = np.asarray(base)
                else:
                    b2 = Image.fromarray(w1)
                    b2.alpha_composite(base)
                    ours = np.asarray(b2)
                m_t = np.any(np.abs(truth.astype(int) - no_w[sl].astype(int)) > 24, -1)
                m_o = np.any(np.abs(ours.astype(int) - no_w[sl].astype(int)) > 24, -1)
                ciou = (m_t & m_o).sum() / max((m_t | m_o).sum(), 1)
                comp.append((d, an, f, ciou, int(np.any(np.abs(ours.astype(int) - truth.astype(int)) > 40, -1).sum())))
                if (an, f) in {("idle", 0), ("attack", 4), ("cast", 3)}:
                    tiles.append((truth, ours))
    print(f"[{k}] hình học {len(res)} frame: IoU TB {np.mean([r[3] for r in res]):.3f}, min {min(r[3] for r in res):.3f}; "
          f"lệch grip max {max(r[4] for r in res):.3f}px; lệch tâm TB {np.mean([r[5] for r in res]):.2f}, "
          f"max {max(r[5] for r in res):.2f}px")
    print(f"[{k}] ghép cả frame: IoU vùng vũ khí TB {np.mean([c[3] for c in comp]):.3f}, min {min(c[3] for c in comp):.3f}; "
          f"px lệch TB {np.mean([c[4] for c in comp]):.1f}")
    for c in sorted(comp, key=lambda t: t[3])[:3]:
        print(f"   tệ nhất {c[0]}/{c[1]}#{c[2]}: IoU {c[3]:.3f}, px lệch {c[4]}")
    W = Image.new("RGB", (len(tiles) * 2 * 256, 256), (40, 40, 40))
    for i, (t, o) in enumerate(tiles):
        for j, im in enumerate((t, o)):
            c = Image.new("RGBA", (128, 128), (125, 179, 90, 255))
            c.alpha_composite(Image.fromarray(im))
            W.paste(c.resize((256, 256), Image.NEAREST).convert("RGB"), ((2 * i + j) * 256, 0))
    W.save(A / f"gear/A/work/anchor_check_{k}.png")


if __name__ == "__main__":
    k = sys.argv[1]
    data, spec = build(k)
    if "--check" in sys.argv:
        check(k, data, spec)
