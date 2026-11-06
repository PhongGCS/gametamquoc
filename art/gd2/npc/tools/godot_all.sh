#!/bin/sh
# chạy từ art/: render Godot lần lượt + ghi STATUS
i=0
for n in tao_thao lu_thuc dong_trac vien_thieu cong_ton_toan ton_kien quan_y tram_dich; do
  i=$((i+1))
  sh gd2/npc/tools/run.sh npc_$n godot > gd2/npc/work/godot_$n.log 2>&1; rc=$?
  echo "$(date +%H:%M) | npc | render Godot $i/8 npc_$n | exit $rc, $(tail -1 gd2/npc/work/godot_$n.log) | tiếp: món kế" >> gd2/npc/STATUS.md
done
echo DONE > gd2/npc/work/godot_done.txt
