"""
gear/tools/gen.py — gọi Meshy QUA SỔ CREDIT CHUNG (art/gear/credit_ledger.md). Bắt buộc dùng cho mọi ảnh mới.

  uv run --python 3.12 python gear/tools/gen.py <agent> <out.png> --prompt-file p.txt --model nano-banana|nano-banana-pro \
      [--aspect 3:4] [--ref a.png ...]

- Giá CỐ ĐỊNH: nano-banana 3, nano-banana-pro 9 (không lấy số dư trước/sau).
- Khoá file: đọc sổ -> nếu tổng đã tiêu + giá > TRẦN (225) hoặc tổng của agent + giá > ngân sách agent -> DỪNG (exit 3).
- Ghi dòng "đặt chỗ" trước khi gọi API; gọi xong ghi kết quả (ok / lỗi).
- 429 NoMorePendingTasks (hàng chờ đầy): task không được tạo -> ghi 0 credit, exit 5 (chờ rồi gọi lại).
- API báo hết credit (402 / "insufficient") -> ghi cờ STOP vào sổ, mọi lần gọi sau đều dừng (exit 4). Không thử lại.
"""
import fcntl
import re
import subprocess
import sys
import time
from pathlib import Path

GEAR = Path(__file__).resolve().parents[1]
ROOT = GEAR.parents[2]                      # pagoda/
LEDGER = GEAR / "credit_ledger.md"
LOCK = GEAR / ".credit_ledger.lock"
CAP = 219          # 225 - 6 credit do việc khác (ảnh lá bồ đề) dùng chung tài khoản lúc 23:14
PRICE = {"nano-banana": 3, "nano-banana-pro": 9}
BUDGET = {"A": 75, "B-chien": 30, "B-muu": 30, "B-cung": 30, "C": 25, "D": 35, "D-chien_nu": 27, "D-muu_nu": 27, "D-cung_nu": 27}
HEADER = ("# Sổ credit Meshy — trang bị đợt 1\n\nTrần chung 225 (AD cho dùng hết số dư). Giá cố định: nano-banana 3, "
          "pro 9. Ngân sách: A 75 · B-chien/B-muu/B-cung 30 mỗi nhánh · C 25 · D (dự phòng chung, luồng chính) 35.\n"
          "Ghi bởi `gear/tools/gen.py` (khoá file). Dòng `lỗi` vẫn tính credit (an toàn).\n\n"
          "| thời gian | agent | file | model | credit | trạng thái |\n|---|---|---|---|---|---|\n")


def rows(text):
    out = []
    for line in text.splitlines():
        m = re.match(r"\| (\S+ \S+) \| (\S+) \| (.+?) \| (\S+) \| (\d+) \| (.+?) \|$", line)
        if m:
            out.append(m.groups())
    return out


def locked(fn):
    LOCK.touch()
    with open(LOCK) as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        if not LEDGER.exists():
            LEDGER.write_text(HEADER, encoding="utf-8")
        return fn()


CAP2 = 3088          # key 2: 12 (thương) + ngân sách đợt hoàn thiện 1.100 (AD 2026-11-06; số dư luôn ≥ 300)          # MESHY_API_KEY2 (tài khoản thứ 2, AD cho dùng từ 2026-11-05); agent ghi dạng "K2:<agent>"
BUDGET2 = {"K2:thuong": 21,
           "K2:P2-chien": 79, "K2:P2-muu": 70, "K2:P2-cung": 70,
           "K2:P34-chien": 100, "K2:P34-muu": 135, "K2:P34-cung": 135,
           "K2:cape": 150, "K2:icon": 20,
           # đợt 2 P5/P6 (AD 2026-11-06): ngân sách 800, nhánh 440, dự phòng 360 (luồng chính cấp khi làm lại)
           "K2:P56-chien": 169, "K2:P56-muu": 115, "K2:P56-cung": 115,
           "K2:P56-weapon": 40, "K2:P56-cape": 25, "K2:P56-icon": 30,
           # sửa sau đợt 2 (AD 2026-11-06): ngân sách cứng 50 (trần K2 = 996 đã tiêu + 50)
           "K2:FIX-chien": 32, "K2:FIX-icon": 18,
           # GĐ2 hình ảnh đợt A (AD 2026-11-06): 1.200 (v1+v2 700, v3 500); trần = 1.032 đã tiêu + 1.200; số dư luôn ≥ 300
           "K2:gd2-quai_v1v2": 330, "K2:gd2-quai_v3": 265, "K2:gd2-quai_v1b": 45, "K2:gd2-quai_v3b": 30, "K2:gd2-ran_S": 45, "K2:gd2-boss": 90,
           "K2:gd2-npc": 85, "K2:gd2-map_v2": 130, "K2:gd2-map_v3": 110, "K2:gd2-icon_vfx": 25,
           # GĐ2 đợt B (vùng 4+5, AD 1.050) + sửa Lữ Bố 24; trần 2718 → số dư K2 ≥ 370
           "K2:gd2-lubo_fix": 24, "K2:gd2-quai_v4": 200, "K2:gd2-quai_v4b": 70, "K2:gd2-quai_v5": 200, "K2:gd2-quai_v5b": 70,
           "K2:gd2-boss_b": 90, "K2:gd2-npc_b": 70, "K2:gd2-map_v4": 65, "K2:gd2-map_v4b": 65, "K2:gd2-map_v5": 65, "K2:gd2-map_v5b": 65, "K2:gd2-icon_vfx_b": 25,
           # GĐ2 đợt C (vùng 6+7, AD 700); trần 2776 → số dư K2 ≥ 312
           "K2:gd2-quai_v6": 150, "K2:gd2-quai_v6b": 77, "K2:gd2-quai_v7": 150, "K2:gd2-quai_v7b": 40, "K2:gd2-boss_c": 50,
           "K2:gd2-npc_c": 50, "K2:gd2-map_v6": 40, "K2:gd2-map_v6b": 40, "K2:gd2-map_v7": 40, "K2:gd2-map_v7b": 40, "K2:gd2-icon_vfx_c": 20, "K2:skill_v2-chien": 50, "K2:skill_v2-muu": 50, "K2:skill_v2-cung": 50, "K2:skill_v2-icon": 40, "K2:skill_v3-chien": 40, "K2:skill_v3-cung": 30, "K2:skill_v4-chien": 25}


def key_from_env(name):
    for line in (ROOT / ".env").read_text().splitlines():
        if line.startswith(name + "="):
            return line.split("=", 1)[1].strip()
    raise SystemExit(f"thiếu {name} trong .env")


def main():
    agent, out = sys.argv[1], sys.argv[2]
    args = sys.argv[3:]
    key2 = "--key" in args and args[args.index("--key") + 1] == "2"
    if "--key" in args:
        i = args.index("--key")
        args = args[:i] + args[i + 2:]
    if key2 and not agent.startswith("K2:"):
        agent = "K2:" + agent
    model = args[args.index("--model") + 1] if "--model" in args else "nano-banana"
    price = PRICE[model]
    rel = str(Path(out).resolve().relative_to(GEAR.parents[0])) if Path(out).resolve().is_relative_to(GEAR.parents[0]) else out

    def reserve():
        t = LEDGER.read_text(encoding="utf-8")
        if ("STOP: hết credit" in t) and not key2 and "STOP" in t.split("MESHY_API_KEY2")[0]:
            return 4, "sổ đã có cờ STOP (API hết credit)"
        r = rows(t)
        same = [x for x in r if x[1].startswith("K2:") == key2]
        total = sum(int(x[4]) for x in same)
        mine = sum(int(x[4]) for x in r if x[1] == agent)
        cap, budget = (CAP2, BUDGET2) if key2 else (CAP, BUDGET)
        if total + price > cap:
            return 3, f"vượt trần {'key2' if key2 else 'key1'}: đã tiêu {total} + {price} > {cap}"
        if agent not in budget or mine + price > budget[agent]:
            return 3, f"vượt ngân sách {agent}: đã tiêu {mine} + {price} > {budget.get(agent)}"
        with open(LEDGER, "a", encoding="utf-8") as f:
            f.write(f"| {time.strftime('%Y-%m-%d %H:%M:%S')} | {agent} | {rel} | {model} | {price} | đặt chỗ |\n")
        return 0, f"đặt chỗ {price} (agent {mine + price}/{budget[agent]}, chung {total + price}/{cap})"

    code, msg = locked(reserve)
    print(msg)
    if code:
        sys.exit(code)
    # đường dẫn --prompt-file / --ref tương đối theo thư mục hiện tại -> đổi sang tuyệt đối (node chạy ở pagoda/)
    fixed = []
    for i, x in enumerate(args):
        prev = args[i - 1] if i else ""
        fixed.append(str(Path(x).resolve()) if prev in ("--prompt-file", "--ref") and not x.startswith("http") else x)
    args = fixed
    import os
    env = dict(os.environ)
    if key2:
        env["MESHY_API_KEY"] = key_from_env("MESHY_API_KEY2")
    p = subprocess.run(["node", str(ROOT / "tools/meshy-image.mjs"), str(Path(out).resolve()), *args],
                       cwd=ROOT, capture_output=True, text=True, env=env)
    print(p.stdout[-1500:], p.stderr[-1500:])
    ok = p.returncode == 0
    broke = (not ok) and re.search(r"402|insufficient|not enough credit", p.stdout + p.stderr, re.I)

    # 429 NoMorePendingTasks = hàng chờ Meshy đầy, task KHÔNG được tạo -> 0 credit (thử lại sau)
    queue_full = (not ok) and "NoMorePendingTasks" in (p.stdout + p.stderr)

    def finish():
        t = LEDGER.read_text(encoding="utf-8")
        tail = f"| {agent} | {rel} | {model} | {price} | đặt chỗ |"
        if queue_full:
            t = t.replace(tail, f"| {agent} | {rel} | {model} | 0 | 429 hàng chờ đầy, không tạo task |", 1)
        else:
            t = t.replace(tail, f"| {agent} | {rel} | {model} | {price} | {'ok' if ok else 'lỗi'} |", 1)
        if broke:
            t += "\n**STOP: hết credit** (API báo hết) — mọi agent dừng gọi Meshy.\n"
        LEDGER.write_text(t, encoding="utf-8")

    locked(finish)
    sys.exit(0 if ok else (4 if broke and not queue_full else (5 if queue_full else 1)))


if __name__ == "__main__":
    main()
