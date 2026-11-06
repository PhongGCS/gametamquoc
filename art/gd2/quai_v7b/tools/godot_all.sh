#!/bin/sh
# Godot đối chiếu (nền): 2 tinh anh + người cưỡi + ngựa; xong ghi work/godot_all.done
cd /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art
rm -f /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v7b/work/godot_all.done
for c in mon_truong_nhiem hr_hhu_nguoi; do RIG_GODOT=/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v7b/godot sh gd2/tools/render_locked.sh $c > /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v7b/work/godot_$c.log 2>&1; echo "$c exit $?" >> /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v7b/work/godot_all.done; done
RIG_GODOT=/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v7b/godot_ngua sh gd2/tools/render_locked.sh hr_hhu_ngua > /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v7b/work/godot_hr_hhu_ngua.log 2>&1; echo "hr_hhu_ngua exit $?" >> /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v7b/work/godot_all.done
echo END >> /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v7b/work/godot_all.done
