#!/bin/bash
# Đặt 18 mũ Muse (raw/muse/helmet_<hệ>_p<n>.png) cho nam + nữ → out/norm/helmet_<hệ>_<g>_p<n>_<dir>.png
# --one-scale: tỉ lệ đo ở hướng trước dùng chung cả 3 hướng (hướng nghiêng đo riêng bị che gáy / lông mũ làm phồng → mũ to).
# Tham số riêng từng mũ: thêm vào hàm args.
cd "$(dirname "$0")"; P=${PY:-python3}
args() { case $1 in
  muu2|muu3) echo "--flip-side";;  # Muse vẽ hướng nghiêng quay trái (lỗ mặt / huy hiệu bên trái)
  chien1|cung1) echo "--flip-side";;  # khăn quấn: Muse vẽ nghiêng quay trái (nút / đuôi khăn bên phải) → lật cho nút ra sau gáy
  *) echo "";;
esac; }
for c in chien cung muu; do for p in 1 2 3 4 5 6; do
  [ -f raw/muse/helmet_${c}_p$p.png ] || { echo "thiếu raw helmet_${c}_p$p"; continue; }
  for g in nam nu; do $P muse_place.py raw/muse/helmet_${c}_p$p.png helmet_${c}_${g}_p$p --one-scale $(args $c$p) | grep -i "cắt" | sed "s/^/$c p$p $g:/"; done
done; done
