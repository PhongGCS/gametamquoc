#!/bin/sh
cd /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art
for c in "$@"; do
  RIG_GODOT=$PWD/gd2/quai_v1b/godot sh gd2/tools/render_locked.sh $c > gd2/quai_v1b/work/godot_$c.log 2>&1
  echo "exit $?" >> gd2/quai_v1b/work/godot_$c.log
done
echo done > gd2/quai_v1b/work/godot_batch.done
