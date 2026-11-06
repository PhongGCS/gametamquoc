#!/bin/sh
# FIX56 muu: render tuần tự nam p5 -> nu p5 (chạy từ art/)
for g in nam nu; do
  echo "$(date +%H:%M) bắt đầu $g p5" >> gear/FIX56/muu/queue.log
  sh gear/P56/muu/build.sh $g p5 > gear/FIX56/muu/build_${g}_p5.log 2>&1
  echo "$(date +%H:%M) xong $g p5 rc=$?" >> gear/FIX56/muu/queue.log
done
