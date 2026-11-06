#!/bin/sh
# hàng render tuần tự (chạy từ art/): chờ build nam p5 lần 2 xong rồi nu p5 (mặt side lấy từ rig), nam p6, nu p6
while pgrep -f "build.sh nam p5" >/dev/null; do sleep 5; done
for job in "nu p5" "nam p6" "nu p6"; do
  set -- $job
  echo "$(date +%H:%M) bắt đầu $1 $2" >> gear/P56/muu/queue.log
  sh gear/P56/muu/build.sh $1 $2 > gear/P56/muu/build_$1_$2.log 2>&1
  echo "$(date +%H:%M) xong $1 $2" >> gear/P56/muu/queue.log
done
