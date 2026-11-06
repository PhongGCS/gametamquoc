#!/bin/sh
# Render Godot có KHOÁ TOÀN CỤC: không 2 nhánh render cùng lúc.
# Dùng: RIG_GODOT=... sh art/gd2/tools/render_locked.sh <code>   (giống rig/render.sh)
# Chờ khoá tối đa 15 phút; khoá mồ côi (pid chết) tự gỡ. In "LOCK chờ ..." mỗi 60 s.
L="$(cd "$(dirname "$0")" && pwd)/.godot_lock"
waited=0
while ! mkdir "$L" 2>/dev/null; do
  owner=$(cat "$L/pid" 2>/dev/null)
  if [ -n "$owner" ] && ! kill -0 "$owner" 2>/dev/null; then rm -rf "$L"; continue; fi
  [ $((waited % 60)) -eq 0 ] && echo "LOCK chờ ($(cat "$L/who" 2>/dev/null)) ${waited}s" >&2
  sleep 5; waited=$((waited+5))
  [ $waited -ge 900 ] && { echo "LOCK quá 15 phút — dùng render Python" >&2; exit 9; }
done
echo $$ > "$L/pid"; echo "${RIG_GODOT:-rig} $1" > "$L/who"
trap 'rm -rf "$L"' EXIT INT TERM
sh "$(dirname "$0")/../../rig/render.sh" "$@"
