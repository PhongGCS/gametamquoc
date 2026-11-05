"""
art/mount/tools/preview_py.py (bản sao art/rig, ô 640×512 = 4x của 160×128) — render xem trước rig bằng Python (cùng dữ liệu với .tscn), để chỉnh animation
nhanh khi chưa chạy Godot, và để đối chiếu với frame Godot render.

  python art/rig/preview_py.py <scene> [out_dir]
Ghi <out_dir>/<scene>/<anim>_<f>.png (ô 512, giống render.gd).
Biến đổi giống Node2D: global = parent_global · T(position) · R(rotation) · S(scale).
"""

import json
import os
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

GODOT = (Path(os.environ["RIG_GODOT"]).resolve() if os.environ.get("RIG_GODOT")
         else Path(__file__).resolve().parents[1] / "godot")   # art/mount/godot


def mat(pos, rot, scl):
    c, s = math.cos(rot), math.sin(rot)
    return np.array([[c * scl[0], -s * scl[1], pos[0]], [s * scl[0], c * scl[1], pos[1]], [0, 0, 1]])


def render(scene, out_dir):
    d = json.loads((GODOT / f"rigdata_{scene}.json").read_text())
    parent = {b: p for b, p, _ in d["bones"]}
    rest = {b: tuple(pos) for b, _, pos in d["bones"]}
    tex = {s["part"]: Image.open(GODOT / s["tex"]).convert("RGBA") for s in d["sprites"]}
    out = Path(out_dir) / scene
    out.mkdir(parents=True, exist_ok=True)
    path_of = d["bone_path"]
    for aname, a in d["anims"].items():
        tr = a["tracks"]
        for f in range(a["frames"]):
            G = {}

            def glob(b):
                if b in G:
                    return G[b]
                p = path_of[b]
                pos = tr.get(f"{p}:position", [rest[b]] * (f + 1))[f]
                rot = tr.get(f"{p}:rotation", [0] * (f + 1))[f]
                scl = tr.get(f"{p}:scale", [(1, 1)] * (f + 1))[f]
                m = mat(pos, rot, scl)
                base = mat(d["feet4"], 0, (1, 1)) if parent[b] is None else glob(parent[b])
                G[b] = base @ m
                return G[b]

            items = []
            for i, s in enumerate(d["sprites"]):
                sp = f"{path_of[s['bone']]}/spr_{s['part']}"
                if not tr[f"{sp}:visible"][f]:
                    continue
                items.append((tr[f"{sp}:z_index"][f], i, s))
            canvas = Image.new("RGBA", (640, 512), (0, 0, 0, 0))
            for z, i, s in sorted(items, key=lambda t: (t[0], t[1])):
                M = glob(s["bone"]) @ mat(s["pos"], 0, (1, 1))
                inv = np.linalg.inv(M)
                layer = tex[s["part"]].transform((640, 512), Image.AFFINE,
                                                 tuple(inv[:2].flatten()), resample=Image.BILINEAR)
                canvas.alpha_composite(layer)
            canvas.save(out / f"{aname}_{f}.png")


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else str(GODOT / "frames_py"))
