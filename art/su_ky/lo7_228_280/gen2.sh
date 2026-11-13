#!/bin/bash
# lô 7 bổ sung (255–280): 5 quái trước là quái tạm. Không chữ, không âm dương, không giáp Nhật.
cd /Users/phongdo/Downloads/pagoda
OUT=server-hero-tam-quoc/art/su_ky/lo7_228_280/raw
NO="no text, no yin-yang symbol, no Japanese samurai armor, Chinese Three Kingdoms era"
gen() {
  P="A 3x2 grid of six equal cells separated by wide magenta gaps, no text, no labels. Top row: the SAME character A shown three times with identical outfit, colors and weapon: (1) facing down toward the viewer, front 3/4 view; (2) side view facing right, walking pose; (3) back view seen from behind, walking away up the screen. Bottom row: the SAME character B shown the same three ways in the same order. Character A: $2. Character B: $3. $NO"
  node tools/gpt-image.mjs "$OUT/$1.png" "$P" --style monster --size 1536x1024 > "$OUT/log_$1.txt" 2>&1
}
gen g8 "Wang Jing, Wei court minister turned commander, dark-blue official robe over light lamellar vest, black official cap, straight sword" "Yue Lin, Wei general of Shouchun, bronze-brown lamellar armor, brown cape, long spear (boss)" &
gen g9 "Sima Zhou, Jin prince and general, black lamellar armor with gold trim, crimson cape, straight sword" "Tufa Shujineng, Xianbei rebel chieftain, thick fur coat over leather armor, braided hair, fur hat, curved saber and bow on back (boss)" &
gen g10 "Sun Xin, Wu general, red lamellar armor, red cape, iron helmet, broad saber (boss)" "Sun Xin, Wu general, same as character A exactly" &
wait
