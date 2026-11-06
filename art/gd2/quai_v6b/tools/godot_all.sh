#!/bin/sh
# Godot đối chiếu (nền): 2 tinh anh + người cưỡi + ngựa; xong ghi work/godot_all.done
cd /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art
rm -f /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v6b/work/godot_all.done
for c in mon_ha_hau_don mon_hua_chu hr_hb_nguoi; do RIG_GODOT=/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v6b/godot sh gd2/tools/render_locked.sh $c > /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v6b/work/godot_$c.log 2>&1; echo "$c exit $?" >> /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v6b/work/godot_all.done; done
RIG_GODOT=/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v6b/godot_ngua sh gd2/tools/render_locked.sh hr_hb_ngua > /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v6b/work/godot_hr_hb_ngua.log 2>&1; echo "hr_hb_ngua exit $?" >> /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v6b/work/godot_all.done
echo END >> /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v6b/work/godot_all.done
