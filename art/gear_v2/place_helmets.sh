#!/bin/bash
# Đặt 18 mũ Muse (raw/muse/helmet_<hệ>_p<n>.png) cho nam + nữ → out/norm/helmet_<hệ>_<g>_p<n>_<dir>.png
# --one-scale: tỉ lệ đo ở hướng trước dùng chung cả 3 hướng (hướng nghiêng đo riêng bị che gáy / lông mũ làm phồng → mũ to).
# Tham số riêng từng mũ: thêm vào hàm args.
cd "$(dirname "$0")"; P=${PY:-python3}
args() { case $1 in
  chien1) echo "--flip-side";;  # khăn quấn: Muse vẽ nghiêng quay trái (nút / đuôi khăn bên phải) → lật cho nút ra sau gáy
  # khăn xanh: hướng nghiêng vẽ to và cúi về trước, che tới mắt → thu nhỏ, xoay ngửa 8°, nâng lên cho lộ mắt + má
  cung1) echo "--flip-side --rot-side 8 --wk-side 1.0 --top-side 0.20";;
  # vẽ lại 11-21 (muse_helmets_v2.txt; ảnh Muse 498x332 → --despill bỏ viền hồng)
  chien2|chien4|chien5|cung2|cung4) echo "--despill";;
  # Xạ P3: miếng che má loe ra không ôm cằm / vành sau không ôm gáy → khe nền 1–12 px nhìn xuyên ở má (trước), góc vành
  # (lưng), sau miếng che (nghiêng) → --seal tô khe kín giữa mũ và thân bằng màu nét viền tối của mũ (mặt trong miếng che)
  cung3) echo "--seal";;
  # Mũ Nho (Mưu, vẽ theo bóng dáng make_cap_ref.py: lộ trán / má / tai, kín gáy): --cap đo thân mũ dưới búi / mào / vương miện;
  # hướng nghiêng Muse vẽ cúi về trước → xoay ngửa (--rot-side) + nâng (--top-side) cho lộ mắt; hướng lưng hạ (--top-up âm) cho kín gáy.
  # P3 / P5: Muse vẽ nghiêng quay trái (dải / tua ở bên phải) → --flip-side. Tham số chọn bằng đo % da đầu lộ sau tai / % mũ đè mặt.
  muu1) echo "--cap --despill --top-side 0.22 --rot-side 14 --top-up 0.04";;
  muu2) echo "--cap --despill --top-side 0.18 --rot-side 14 --top-up -0.04";;
  # P3 / P5 vẽ lại 11-22 (raw/muse/old_1122/): trang trí trên đỉnh giống nhau cả 3 hướng (P3 phiến mão viền bạc, P5 vương miện
  # nhỏ + chóp đứng) → hướng nghiêng xoay ít (chóp / phiến gần thẳng đứng như hướng trước); tham số dò lại: che mắt, da đầu,
  # phủ kín giao các mũ (make_nape.py) — nữ ở đây, nam ở side_g. Hướng lưng --wk-up 1.26 (sọ hướng lưng rộng hơn hướng trước
  # ~13%; 1.18 chung thì lộ da sọ dưới vành sau gáy 494 / 727 px nam) — vẫn phủ kín giao các mũ.
  # P3 nghiêng: dải sau gáy (raw đã xoay / dời sát gáy) vẫn để khe nền giữa dải và gáy → --seal (chỉ tô ở hướng nghiêng: trước / lưng 0 px)
  muu3) echo "--cap --despill --flip-side --top-side 0.10 --rot-side 8 --dx -0.04 --wk-up 1.26 --top-up -0.08 --seal";;
  muu4) echo "--cap --despill --top-side 0.22 --rot-side 8 --top-up -0.04";;
  muu5) echo "--cap --despill --flip-side --top-side 0.10 --rot-side 8 --wk-up 1.26 --top-up -0.10";;
  muu6) echo "--cap --despill --top-side 0.14 --rot-side 14 --top-up -0.04";;
  *) echo "";;
esac; }
# Hướng nghiêng theo GIỚI (11-21): mắt thân trọc nam nằm cao hơn nữ → vành trán mũ (đặt chung tham số) che 60–100% mắt nam
# ở hướng nghiêng (Chiến P5 / P6 mặt trơn). Đo % mắt bị che trên out/norm (tròng tối + tròng trắng của body_<g>_side)
# rồi dò --rot-side (ngửa mũ, nâng vành trán) / --top-side (nâng cả mũ) / --dx (lùi mũ ra sau): chọn thay đổi nhỏ nhất để
# mắt bị che ≤ 30% (tròng tối ≤ 25%) mà vùng tóc mọc (trán → trên tai → gáy) không lộ da đầu (≤ 0,6%). Ghi đè tham số chung.
side_g() { case $1 in
  chien1nam) echo "--rot-side 3 --top-side 0.13 --dx -0.04";;
  chien2nam) echo "--rot-side 9 --top-side 0.13 --dx -0.08";;
  chien3nam) echo "--rot-side 0 --top-side 0.19 --dx -0.04";;
  chien5nam) echo "--rot-side 6 --top-side 0.19";;
  chien6nam) echo "--rot-side 9 --top-side 0.13 --dx -0.04";;
  chien1nu) echo "--rot-side 3 --top-side 0.1 --dx -0.04";;
  chien2nu) echo "--rot-side 3 --top-side 0.1 --dx -0.08";;
  chien3nu) echo "--rot-side 0 --top-side 0.13 --dx -0.04";;
  chien5nu) echo "--rot-side 0 --top-side 0.13 --dx -0.04";;
  chien6nu) echo "--rot-side 6 --top-side 0.1 --dx -0.08";;
  cung1nam) echo "--rot-side 6 --top-side 0.13 --dx -0.04";;
  cung2nam) echo "--rot-side 0 --top-side 0.16 --dx -0.08";;
  cung3nam) echo "--rot-side 6 --top-side 0.36 --dx -0.12";;
  cung4nam) echo "--rot-side 3 --top-side 0.1 --dx -0.08";;
  cung5nam) echo "--rot-side 0 --top-side 0.19";;
  cung1nu) echo "--rot-side 3 --top-side 0.13 --dx -0.04";;
  cung2nu) echo "--rot-side 0 --top-side 0.13 --dx -0.08";;
  cung3nu) echo "--rot-side 6 --top-side 0.32 --dx -0.12";;
  cung4nu) echo "--rot-side 0 --top-side 0.1 --dx -0.08";;
  cung6nu) echo "--rot-side 0 --top-side 0.1 --dx -0.08";;
  muu3nam) echo "--rot-side 0 --top-side 0.13 --dx -0.04";;
  muu5nam) echo "--rot-side 0 --top-side 0.13 --dx -0.04";;
  *) echo "";;
esac; }
# Hướng TRƯỚC theo giới (11-22): mũ có khe mắt / lỗ mặt (Xạ P6 khe chữ T, Chiến P3 / P6) đặt chung --top thì khe mắt nằm
# ngang lông mày, mép trên miếng che má đè nửa dưới mắt (Xạ P6: chỉ còn mí dưới — mặt "nhắm mắt"). Đo % mắt bị che (tròng
# tối + tròng trắng của body_<g>_down, out/norm) rồi dò --top-down (chỉ hướng trước; tỉ lệ --one-scale không đổi nên hướng
# nghiêng / sau giữ nguyên từng điểm ảnh): thay đổi nhỏ nhất để mắt bị che ≤ 15% (âm / nhỏ hơn 0,10 = hạ mũ xuống cho khe
# mắt về đúng tầm mắt). Mũ còn lại: mắt bị che ≤ 10% sẵn.
down_g() { case $1 in
  cung6nam) echo "--top-down 0.0";;
  cung6nu) echo "--top-down 0.04";;
  chien3nam) echo "--top-down 0.02";;
  chien3nu) echo "--top-down 0.07";;
  chien6nam) echo "--top-down 0.07";;
  *) echo "";;
esac; }
for c in chien cung muu; do for p in 1 2 3 4 5 6; do
  [ -f raw/muse/helmet_${c}_p$p.png ] || { echo "thiếu raw helmet_${c}_p$p"; continue; }
  for g in nam nu; do $P muse_place.py raw/muse/helmet_${c}_p$p.png helmet_${c}_${g}_p$p --one-scale $(args $c$p) $(side_g $c$p$g) $(down_g $c$p$g) | grep -i "cắt" | sed "s/^/$c p$p $g:/"; done
done; done
