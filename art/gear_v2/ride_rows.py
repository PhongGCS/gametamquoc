"""ride_rows.py — bake lại lớp trang bị v2 qua pipeline thường (như bake_one.sh: to_rig → make_spec → rig_build →
art/rig/render.sh → assemble) rồi CHỈ ghép hàng cưỡi ngựa (ride_idle / ride_walk = hàng 7–8, y 896..1152 ở ô 1x) vào
sheet đã cài; các hàng khác của sheet giữ nguyên.

  uv run -q --python 3.12 --with pillow --with numpy --with scipy python art/gear_v2/ride_rows.py [-j 5] [--full]
      [--install] NAME...          NAME = tên lớp không hướng (pants_chien_nam_p4, body_nu, hair2_nam_full_bui_lech…)

  mặc định     chỉ render 2 hàng cưỡi (render.gd theo manifest đã lọc, assemble.py --rows)
  --full       render đủ 9 hàng và so 7 hàng không phải cưỡi với sheet đã cài (phải trùng từng điểm ảnh: bằng chứng
               bake cùng nguồn, cùng pipeline). Có --install thì sheet nào lệch KHÔNG được ghép, chỉ báo.
  --install    ghép hàng 7–8 vào client/assets/sprites/hero_g2_<NAME>_<dir>.png và out/sheets/g2_<NAME>_<dir>[@2x].png
               (nếu có). KHÔNG chép cả sheet (install_sheets.py chép mọi sheet, đè việc người khác).
  --replace    (kèm --full --install) sửa pipeline đổi cả các hàng khác (vd make_spec.HEAD_FIX): cài NGUYÊN sheet mới
               của đúng lớp này (client + out/sheets 1x / @2x), không chặn khi hàng 0–6 lệch; báo số điểm đổi từng hàng.

Mỗi tiến trình song song dùng 1 project Godot riêng (out/ride/w<k>, chép project.godot + render.gd của art/rig/godot):
import / render không giẫm lên nhau hay lên art/rig/godot của bake_one.sh. Kết quả: out/ride/sheets/, báo cáo từng lớp.
"""
import argparse
import json
import os
import queue
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

GV2 = Path(__file__).resolve().parent
ART = GV2.parent
ROOT = ART.parent
RIDE = ("ride_idle", "ride_walk")
ROW0, ROW1 = 7, 9          # hàng ride_idle, ride_walk (client/scripts/sprite_sheet.gd HERO_ROWS)
DIRS = ("down", "side", "up")


def run(cmd, cwd, env=None):
    r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{' '.join(map(str, cmd))}\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    return r.stdout


def bake(n, w, a):
    c = f"g2_{n}"
    py = sys.executable
    env = dict(os.environ, RIG_GODOT=str(w))
    out = Path(a.work) / "sheets"
    run([py, "to_rig.py", f"{n}_down", f"{n}_side", f"{n}_up"], GV2)
    ms = "make_spec_cape.py" if n.startswith("cape_") else "make_spec.py"   # = bake_cape.sh / bake_one.sh
    run([py, ms, c, f"{n}_down", f"{n}_side", f"{n}_up"], GV2)
    spec = f"art/rig/specs/g2/{c}.py"
    try:
        run([py, "art/rig/rig_build.py", spec], ROOT, env)
        if not a.full:   # render.gd chỉ render các animation có trong manifest
            mf = w / f"manifest_{c}.json"
            m = json.loads(mf.read_text())
            for e in m:
                e["anims"] = [x for x in e["anims"] if x["name"] in RIDE]
            mf.write_text(json.dumps(m))
        log = run(["sh", "art/rig/render.sh", c], ROOT, env)
        if "ERROR" in log:
            raise RuntimeError(f"render {c}: {log}")
        noout = ["--no-outline"] if n.startswith(("hair2_", "helmet_")) else []
        rows = [] if a.full else ["--rows", ",".join(RIDE)]
        run([py, "art/rig/assemble.py", c, str(w / "frames"), str(out), "--no-palette", *noout, "--spec", spec, *rows],
            ROOT)
    finally:
        for g in (f"frames/{c}_*", f"parts/{c}_*", f"{c}_*.tscn", f"manifest_{c}.json", f"render_log_{c}.txt",
                  f"rigdata_{c}_*.json", f"rest_{c}_*.png"):
            for p in w.glob(g):
                shutil.rmtree(p) if p.is_dir() else p.unlink()
    rep = []
    for d in DIRS:
        new = out / f"{c}_{d}.png"
        inst = Path(a.client) / f"hero_{c}_{d}.png"
        if not inst.exists():
            rep.append(f"{d}: chưa có sheet cài")
            continue
        A = np.asarray(Image.open(new).convert("RGBA"))
        B = np.asarray(Image.open(inst).convert("RGBA"))
        if A.shape != B.shape:
            rep.append(f"{d}: khác cỡ {A.shape} / {B.shape}")
            continue
        C = A.shape[0] // 9
        top = int((A[ROW0 * C:ROW1 * C].reshape(ROW1 - ROW0, C, -1, 4)[:, 0, :, 3] > 0).sum())   # dòng trên cùng ô cưỡi
        if a.replace:
            diff = [int((A[r * C:(r + 1) * C] != B[r * C:(r + 1) * C]).any(-1).sum()) for r in range(9)]
            msg = f"{d}: ok, đổi {diff}" + (f", {top} điểm chạm mép trên ô cưỡi" if top else "")
            if a.install:
                Image.fromarray(A, "RGBA").save(inst)
                for sfx in ("", "@2x"):
                    o = GV2 / "out/sheets" / f"{c}_{d}{sfx}.png"
                    if o.exists():
                        shutil.copy(out / f"{c}_{d}{sfx}.png", o)
                msg += ", đã cài cả sheet"
            rep.append(msg)
            continue
        if a.full:
            diff = [int((A[r * C:(r + 1) * C] != B[r * C:(r + 1) * C]).any(-1).sum()) for r in range(ROW0)]
            if any(diff):
                rep.append(f"{d}: LỆCH hàng 0–6 {diff} → không ghép")
                continue
        msg = f"{d}: ok" + (" (hàng 0–6 trùng)" if a.full else "") + (f", {top} điểm chạm mép trên ô cưỡi" if top else "")
        if a.install:
            B = B.copy()
            B[ROW0 * C:ROW1 * C] = A[ROW0 * C:ROW1 * C]
            Image.fromarray(B, "RGBA").save(inst)
            for sfx, k in (("", 1), ("@2x", 2)):
                o = GV2 / "out/sheets" / f"{c}_{d}{sfx}.png"
                nw = out / f"{c}_{d}{sfx}.png"
                if o.exists() and nw.exists():
                    O = np.asarray(Image.open(o).convert("RGBA")).copy()
                    N = np.asarray(Image.open(nw).convert("RGBA"))
                    if O.shape == N.shape:
                        O[ROW0 * C * k:ROW1 * C * k] = N[ROW0 * C * k:ROW1 * C * k]
                        Image.fromarray(O, "RGBA").save(o)
            msg += ", đã ghép"
        rep.append(msg)
    return rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="+")
    ap.add_argument("-j", "--jobs", type=int, default=4)
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--install", action="store_true")
    ap.add_argument("--replace", action="store_true")
    ap.add_argument("--work", default=str(GV2 / "out/ride"))
    ap.add_argument("--client", default=str(ROOT / "client/assets/sprites"))
    a = ap.parse_args()
    if a.replace and not a.full:
        ap.error("--replace cần --full (render đủ 9 hàng)")
    work = Path(a.work)
    (work / "sheets").mkdir(parents=True, exist_ok=True)
    free = queue.Queue()
    for k in range(a.jobs):
        w = work / f"w{k}"
        w.mkdir(exist_ok=True)
        for f in ("project.godot", "render.gd"):
            shutil.copy(ART / "rig/godot" / f, w / f)
        free.put(w.resolve())

    def one(n):
        w = free.get()
        try:
            return n, bake(n, w, a)
        except Exception as e:   # noqa: BLE001 — báo lỗi từng lớp, chạy tiếp lớp khác
            return n, [f"LỖI {e}"]
        finally:
            free.put(w)

    bad = 0
    with ThreadPoolExecutor(a.jobs) as ex:
        for n, rep in ex.map(one, a.names):
            ok = all(r.split(":")[1].strip().startswith("ok") for r in rep if ":" in r) and not rep[0].startswith("LỖI")
            bad += not ok
            print(("OK  " if ok else "!!  ") + n + " | " + " | ".join(rep), flush=True)
    print(f"xong {len(a.names)} lớp, {bad} lớp có vấn đề")


if __name__ == "__main__":
    main()
