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
CAP = 225
PRICE = {"nano-banana": 3, "nano-banana-pro": 9}
BUDGET = {"A": 75, "B-chien": 30, "B-muu": 30, "B-cung": 30, "C": 25, "D": 35}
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


def main():
    agent, out = sys.argv[1], sys.argv[2]
    args = sys.argv[3:]
    model = args[args.index("--model") + 1] if "--model" in args else "nano-banana"
    price = PRICE[model]
    rel = str(Path(out).resolve().relative_to(GEAR.parents[0])) if Path(out).resolve().is_relative_to(GEAR.parents[0]) else out

    def reserve():
        t = LEDGER.read_text(encoding="utf-8")
        if "STOP: hết credit" in t:
            return 4, "sổ đã có cờ STOP (API hết credit)"
        r = rows(t)
        total = sum(int(x[4]) for x in r)
        mine = sum(int(x[4]) for x in r if x[1] == agent)
        if total + price > CAP:
            return 3, f"vượt trần chung: đã tiêu {total} + {price} > {CAP}"
        if agent not in BUDGET or mine + price > BUDGET[agent]:
            return 3, f"vượt ngân sách {agent}: đã tiêu {mine} + {price} > {BUDGET.get(agent)}"
        with open(LEDGER, "a", encoding="utf-8") as f:
            f.write(f"| {time.strftime('%Y-%m-%d %H:%M:%S')} | {agent} | {rel} | {model} | {price} | đặt chỗ |\n")
        return 0, f"đặt chỗ {price} (agent {mine + price}/{BUDGET[agent]}, chung {total + price}/{CAP})"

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
    p = subprocess.run(["node", str(ROOT / "tools/meshy-image.mjs"), str(Path(out).resolve()), *args],
                       cwd=ROOT, capture_output=True, text=True)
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
