"""
gear/D/anchors/tools/hand_anchor_nu.py — hand_anchor cho 3 hero NỮ (chien_nu, muu_nu, cung_nu).

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/D/anchors/tools/hand_anchor_nu.py [--check]

Cùng cấu trúc frame như classes.chien trong client/assets/sprites/hand_anchor.json
(x, y, m, rot, sx, sy, visible, z, front, over, helm_over_weapon; flip_h theo hướng).
Nguồn: rigdata của rig GỐC hero_<hệ>_nu (dựng trong gear/D/anchors/godot bằng RIG_SPECS=gear/D/anchors/specs),
FK như rig/preview_py.py.

Khác bản nam: rig nữ cầm vũ khí NHỎ hơn (vd. đao height_frac 0.85 so với type dao 0.95) -> mỗi hướng có
`weapon_scale` = height_frac rig nữ / height_frac type A của hệ, ĐÃ NHÂN SẴN vào m, sx, sy -> client không cần làm gì
thêm: vẫn đặt grip_px của ảnh weapon_<loai>_p<n>.png vào (x, y) rồi áp m. Hệ số áp cho mọi loại vũ khí của hệ đó.
Điểm cầm: vẫn dùng grip_frac của TYPE (ảnh vũ khí); rig nữ cầm đao gốc ở 0.68–0.72 nên đao nữ "trượt" vài px dọc cán
so với rig gốc (con số in ra ở --check, cột "lệch type").
Ra: gear/D/anchors/hand_anchor_nu.json  {"classes": {"chien_nu": {...}, "muu_nu": {...}, "cung_nu": {...}}}
"""
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

A = Path(__file__).resolve().parents[4]
H = A / "gear/D/anchors"
sys.path.insert(0, str(A / "gear/A/tools"))
import hand_anchor_a as ha  # noqa: E402   (mat, fk, place, standing)
from weapon_a import TYPES  # noqa: E402

G = H / "godot"
DIRS, ROWS = ha.DIRS, ha.ROWS
CLASS_TYPES = ha.CLASS_TYPES
ORIG_W = {"chien": ("guandao_v1.png", "dao"), "muu": ("feather_fan_v1.png", "quat"), "cung": ("bow_v1.png", "cung")}


def spec_of(k):
    s = importlib.util.spec_from_file_location("s", A / f"rig/specs/hero_{k}_nu.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def frames_of(k, d, spec, scale):
    rd = json.loads((G / f"rigdata_hero_{k}_nu_{d}.json").read_text())
    path = rd["bone_path"]
    wp = ha.wpart(spec, d)
    br = math.radians(wp.get("bake_rot", 0))
    Rb = np.array([[math.cos(br), -math.sin(br)], [math.sin(br), math.cos(br)]])
    F = np.diag([-1.0, 1.0]) if wp.get("flip") else np.eye(2)
    out = {}
    for an in ROWS:
        tr = rd["anims"][an]["tracks"]
        lst = []
        for f in range(rd["anims"][an]["frames"]):
            g = ha.fk(rd, tr, f)("weapon")
            sw = f"{path['weapon']}/spr_weapon"
            zw = tr[f"{sw}:z_index"][f]
            zt = tr[f"{path['body']}/spr_torso:z_index"][f]
            zh = tr[f"{path['head']}/spr_head:z_index"][f]
            over = [sp["part"] for sp in rd["sprites"]
                    if sp["part"] not in ("weapon", "tool")
                    and tr[f"{path[sp['bone']]}/spr_{sp['part']}:visible"][f]
                    and tr[f"{path[sp['bone']]}/spr_{sp['part']}:z_index"][f] > zw]
            th = math.atan2(g[1, 0], g[0, 0])
            sx = math.hypot(g[0, 0], g[1, 0])
            sy = (g[0, 0] * g[1, 1] - g[0, 1] * g[1, 0]) / sx
            Lm = g[:2, :2] @ F @ Rb * scale
            lst.append({"x": round(g[0, 2] / 4, 2), "y": round(g[1, 2] / 4, 2),
                        "m": [round(float(v), 4) for v in (Lm[0, 0], Lm[0, 1], Lm[1, 0], Lm[1, 1])],
                        "rot": round(math.degrees(th) + wp.get("bake_rot", 0), 2),
                        "sx": round(sx * scale, 4), "sy": round(sy * scale, 4),
                        "visible": bool(tr[f"{sw}:visible"][f]), "z": int(zw), "front": bool(zw > zt),
                        "over": over, "helm_over_weapon": bool(zh > zw)})
        out[an] = lst
    return out


def build():
    data = {
        "version": 1,
        "note": ("Hand anchor cho hero NỮ. Client: ưu tiên classes['<hệ>_<giới>'] (vd. chien_nu) nếu có, không thì "
                 "classes['<hệ>']. Cấu trúc frame và cách dùng y hệt classes.chien (xem note hand_anchor.json). "
                 "Rig nữ cầm vũ khí nhỏ hơn: weapon_scale (từng hướng) = height_frac rig nữ / height_frac type A của hệ, "
                 "ĐÃ NHÂN SẴN vào m, sx, sy (áp cho mọi loại vũ khí của hệ). grip_px vẫn lấy từ weapon_<loai>_p<n>.json "
                 "(grip_frac của TYPE). Thứ tự vẽ như chien: sheet -> mũ/tóc (helm_over_weapon=false) -> vũ khí -> fg -> "
                 "mũ/tóc (helm_over_weapon=true); hệ chưa có lớp fg thì: front=false vẽ vũ khí trước sheet."),
        "cell": 128, "pivot": [64, 119], "rows": ROWS, "classes": {},
    }
    specs = {}
    for k in ("chien", "muu", "cung"):
        spec = spec_of(k)
        specs[k] = spec
        t = CLASS_TYPES[k][0]
        cls = {"source_rig": f"art/rig/specs/hero_{k}_nu.py (xương weapon)", "weapon_types": list(CLASS_TYPES[k]),
               "dirs": {}}
        for d in DIRS:
            wp = ha.wpart(spec, d)
            scale = wp["height_frac"] / TYPES[t]["height_frac"]
            cls["dirs"][d] = {"flip_h": bool(wp.get("flip")), "bake_rot": wp.get("bake_rot", 0),
                              "weapon_scale": round(scale, 4),
                              "rig_grip_frac": wp["grip_frac"], "frames": frames_of(k, d, spec, scale)}
        data["classes"][f"{k}_nu"] = cls
    p = H / "hand_anchor_nu.json"
    p.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace('},{"x"', '},\n{"x"'))
    return data, specs


def unscale(fr, s):
    fr = dict(fr)
    fr["m"] = [v / s for v in fr["m"]]
    return fr


def check(data, specs):
    from process_sprite import add_outer_outline, resize_premult
    tiles = []
    for k in ("chien", "muu", "cung"):
        fname, loai = ORIG_W[k]
        spec = specs[k]
        cls = data["classes"][f"{k}_nu"]
        res, comp, shift = [], [], []
        for d in DIRS:
            wp = ha.wpart(spec, d)
            dd = cls["dirs"][d]
            sc = dd["weapon_scale"]
            w2, grip2 = ha.standing(A / f"buoc2/work/rgba/{fname}", loai, wp["height_frac"], wp["grip_frac"])
            # ảnh theo TYPE (như client dùng): height/grip của type -> đặt bằng m đã nhân scale
            wt, gt = ha.standing(A / f"buoc2/work/rgba/{fname}", loai, TYPES[loai]["height_frac"],
                                 TYPES[loai]["grip_frac"])
            rd = json.loads((G / f"rigdata_hero_{k}_nu_{d}.json").read_text())
            spw = next(x for x in rd["sprites"] if x["part"] == "weapon")
            tex = Image.open(G / spw["tex"]).convert("RGBA")
            with_w = np.asarray(Image.open(H / f"work/py/hero_{k}_nu/hero_{k}_nu_{d}.png").convert("RGBA"))
            no_w = np.asarray(Image.open(H / f"work/py/hero_{k}_nu_nowpn/hero_{k}_nu_nowpn_{d}.png").convert("RGBA"))
            for r, an in enumerate(ROWS):
                tr = rd["anims"][an]["tracks"]
                for f, fr in enumerate(dd["frames"][an]):
                    if not fr["visible"]:
                        continue
                    g = ha.fk(rd, tr, f)("weapon")
                    M = g @ ha.mat(spw["pos"], 0, (1, 1))
                    ref4 = tex.transform((512, 512), Image.AFFINE, tuple(np.linalg.inv(M)[:2].flatten()),
                                         resample=Image.BILINEAR)
                    ref = resize_premult(add_outer_outline(resize_premult(np.asarray(ref4), (256, 256)), 2), (128, 128))
                    w1 = resize_premult(ha.place(w2, grip2, unscale(fr, sc)), (128, 128))
                    mr, mo = ref[..., 3] > 127, w1[..., 3] > 127
                    iou = (mr & mo).sum() / max((mr | mo).sum(), 1)
                    gerr = math.hypot(g[0, 2] / 4 - fr["x"], g[1, 2] / 4 - fr["y"])
                    cr, co = np.argwhere(mr).mean(0), np.argwhere(mo).mean(0)
                    res.append((d, an, f, iou, gerr, float(np.hypot(*(cr - co)))))
                    wty = resize_premult(ha.place(wt, gt, fr), (128, 128))
                    ct = np.argwhere(wty[..., 3] > 127).mean(0)
                    shift.append(float(np.hypot(*(cr - ct))))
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
                    comp.append((m_t & m_o).sum() / max((m_t | m_o).sum(), 1))
                    if (an, f) in {("idle", 0), ("attack", 4)} and d in ("down", "side"):
                        tiles.append((f"{k}_nu {d} {an}#{f}", truth, ours))
        print(f"[{k}_nu] hình học {len(res)} frame: IoU TB {np.mean([r[3] for r in res]):.3f}, "
              f"min {min(r[3] for r in res):.3f}; lệch grip max {max(r[4] for r in res):.3f}px; "
              f"lệch tâm TB {np.mean([r[5] for r in res]):.2f} max {max(r[5] for r in res):.2f}px | "
              f"ghép cả frame IoU vùng vũ khí TB {np.mean(comp):.3f} | "
              f"lệch type (ảnh theo grip_frac type) tâm TB {np.mean(shift):.2f} max {max(shift):.2f}px | "
              f"weapon_scale {[cls['dirs'][d]['weapon_scale'] for d in DIRS]}")
    return tiles


def p1_compose():
    """ghép vũ khí P1 lên sheet P1 nữ đã có trong client (sheet -> mũ/tóc -> vũ khí -> fg -> mũ/tóc)."""
    data = json.loads((H / "hand_anchor_nu.json").read_text())
    C = A.parent / "client/assets/sprites"
    tiles = []
    for k, loai in (("chien", "dao"), ("muu", "quat"), ("cung", "cung")):
        for d in DIRS:
            sheet = C / f"hero_{k}_nu_p1_{d}.png"
            if not sheet.exists():
                continue
            helm = C / f"helm_{k}_p1_nu_{d}.png"
            fg = C / f"hero_{k}_nu_p1_fg_{d}.png"
            wj = json.loads((A / f"gear/A/sprites/weapon_{loai}_p1.json").read_text()) if \
                (A / f"gear/A/sprites/weapon_{loai}_p1.json").exists() else \
                json.loads((A / f"gear/sprites/weapon_{loai}_p1.json").read_text())
            wimg = Image.open(C / f"weapon_{loai}_p1.png").convert("RGBA")
            w2 = wimg.resize((wimg.width * 2, wimg.height * 2), Image.NEAREST)
            g2 = [wj["grip_px"][0] * 2, wj["grip_px"][1] * 2]
            S, Hm, Fg = [Image.open(p).convert("RGBA") if p.exists() else None for p in (sheet, helm, fg)]
            dd = data["classes"][f"{k}_nu"]["dirs"][d]
            for an, f in (("idle", 0), ("walk", 2), ("attack", 4), ("cast", 3)):
                r = ROWS.index(an)
                fr = dd["frames"][an][f]
                fr = dict(fr)
                tr = TYPES[loai].get("dir_rot", {}).get(d, 0)
                box = (f * 128, r * 128, f * 128 + 128, r * 128 + 128)
                c = Image.new("RGBA", (128, 128), (125, 179, 90, 255))
                wl = Image.fromarray(ha.place(w2, g2, fr, extra_rot=tr)).resize((128, 128), Image.LANCZOS)
                if not fr["front"] and Fg is None:
                    c.alpha_composite(wl)
                c.alpha_composite(S.crop(box))
                if Hm and not fr["helm_over_weapon"]:
                    c.alpha_composite(Hm.crop(box))
                if fr["visible"] and (fr["front"] or Fg is not None):
                    c.alpha_composite(wl)
                if Fg is not None:
                    c.alpha_composite(Fg.crop(box))
                if Hm and fr["helm_over_weapon"]:
                    c.alpha_composite(Hm.crop(box))
                tiles.append((f"{k}_nu P1 {d} {an}#{f}", c))
    return tiles


if __name__ == "__main__":
    sys.path.insert(0, str(A / "tools"))
    data, specs = build()
    print("ghi", H / "hand_anchor_nu.json")
    if "--check" in sys.argv:
        t1 = check(data, specs)
        t2 = p1_compose()
        print("ghép P1 nữ:", len(t2), "ô", sorted({t[0].split(' P1')[0] for t in t2}))
        n = len(t1) * 2 + len(t2)
        cols = 8
        rows = (len(t1) * 2 + cols - 1) // cols + (len(t2) + cols - 1) // cols
        W = Image.new("RGB", (cols * 256, max(1, rows) * 256), (40, 40, 40))
        i = 0
        for lab, t, o in t1:
            for im in (t, o):
                c = Image.new("RGBA", (128, 128), (125, 179, 90, 255))
                c.alpha_composite(Image.fromarray(im))
                W.paste(c.resize((256, 256), Image.NEAREST).convert("RGB"), ((i % cols) * 256, (i // cols) * 256))
                i += 1
        i = ((i + cols - 1) // cols) * cols
        for lab, c in t2:
            W.paste(c.resize((256, 256), Image.NEAREST).convert("RGB"), ((i % cols) * 256, (i // cols) * 256))
            i += 1
        W.save(H / "anchor_check_nu.png")
        print("ảnh", H / "anchor_check_nu.png")
