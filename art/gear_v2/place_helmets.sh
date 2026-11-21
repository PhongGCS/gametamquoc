#!/bin/bash
# Đặt 18 mũ Muse (raw/muse/helmet_<hệ>_p<n>.png) cho nam + nữ → out/norm/helmet_<hệ>_<g>_p<n>_<dir>.png
# --one-scale: tỉ lệ đo ở hướng trước dùng chung cả 3 hướng (hướng nghiêng đo riêng bị che gáy / lông mũ làm phồng → mũ to).
# Tham số riêng từng mũ: thêm vào hàm args.
cd "$(dirname "$0")"; P=${PY:-python3}
args() { case $1 in
  chien1|cung1) echo "--flip-side";;  # khăn quấn: Muse vẽ nghiêng quay trái (nút / đuôi khăn bên phải) → lật cho nút ra sau gáy
  # vẽ lại 11-21 (muse_helmets_v2.txt; ảnh Muse 498x332 → --despill bỏ viền hồng)
  chien2|chien4|chien5|cung2|cung4) echo "--despill";;
  # Mũ Nho (Mưu) kiểu mũ vải / quan: --cap đo thân mũ dưới mào / hộp mũ / trâm; hướng lưng hạ xuống cho kín gáy
  muu1|muu3|muu4|muu6) echo "--cap --despill";;
  muu2) echo "--cap --despill --top-up 0.04";;
  muu5) echo "--cap --despill --top-up 0.06";;
  *) echo "";;
esac; }
for c in chien cung muu; do for p in 1 2 3 4 5 6; do
  [ -f raw/muse/helmet_${c}_p$p.png ] || { echo "thiếu raw helmet_${c}_p$p"; continue; }
  for g in nam nu; do $P muse_place.py raw/muse/helmet_${c}_p$p.png helmet_${c}_${g}_p$p --one-scale $(args $c$p) | grep -i "cắt" | sed "s/^/$c p$p $g:/"; done
done; done
