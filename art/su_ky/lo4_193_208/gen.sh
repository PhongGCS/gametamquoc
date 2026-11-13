#!/bin/bash
# lô 4 (193–208) quái: lưới 3×2 = 2 quái × 3 hướng (xuống / ngang phải / lưng)
cd /Users/phongdo/Downloads/pagoda
OUT=server-hero-tam-quoc/art/su_ky/lo4_193_208/raw
gen() { # tên, mô tả A, mô tả B
  P="A 3x2 grid of six equal cells separated by wide magenta gaps, no text, no labels. Top row: the SAME character A shown three times with identical outfit, colors and weapon: (1) facing down toward the viewer, front 3/4 view; (2) side view facing right, walking pose; (3) back view seen from behind, walking away up the screen. Bottom row: the SAME character B shown the same three ways in the same order. Character A: $2. Character B: $3"
  node tools/gpt-image.mjs "$OUT/$1.png" "$P" --style monster --size 1536x1024 > "$OUT/log_$1.txt" 2>&1
}
gen m1 "Yellow Turban rebel chieftain Quan Hai, big burly man, yellow headband, yellow-brown robe over lamellar vest, huge broad sabre, fierce beard (boss)" "Eastern Wu marine, light blue-gray cloth armor, red headband, round wooden shield and short spear, barefoot sailor look" &
gen m2 "Eastern Wu sabre infantryman, red tunic with dark blue lamellar armor, red helmet tassel, broad dao sabre" "Shanyue mountain tribesman of southern hills, tattooed arms, straw cape, bone necklace, wooden club and small shield, wild hair" &
gen m3 "Bandit lord Yan Baihu, white tiger pelt cloak over armor, white headband, twin sabres, scarred proud face (elite)" "Hu Che'er, huge strong Xiongnu-blooded guard of Zhang Xiu, bare muscular shoulders, fur vest, carrying a heavy iron halberd (elite)" &
gen m4 "Cao Cao's Wei spearman, black lamellar armor, black cloth cap with black tassel, long spear" "Cao Cao's Wei crossbowman, black leather armor, black headwrap, holding a big crossbow" &
gen m5 "Chunyu Qiong, drunken Yuan general, red face, gold armor with brown cloak, holding a wine gourd and long sword (elite)" "White snow wolf of the northern steppe, thick white fur, icy blue eyes, snarling (four-legged animal)" &
gen m6 "Jinfan river pirate, bare chest with red sash, colorful bandana with small bells, curved sabre and rope" "Cao army wooden catapult siege engine on wheels with a stone loaded, pushed by nothing (a machine, no people)" &
gen m7 "Yuan Tan, Yuan Shao's eldest son, gold-trimmed brown armor, red cape, long sword (elite)" "Gao Gan, Yuan general of Bing province, dark iron armor, fur-trimmed helmet, heavy spear (elite)" &
gen m8 "Sea pirate of Guan Cheng, blue-gray rags, headscarf, hooked boat pole weapon, eyepatch" "Wuhuan heavy iron cavalryman on a dark horse, iron scale armor, fur helmet, long lance; show horse and rider together in every view" &
gen m9 "Chen Jiu, Huang Zu's admiral of Jiangxia, teal armor with fish-scale pattern, red cloak, long trident halberd (elite)" "Wuhuan light horse archer on a brown horse, fur hat, leather coat, short bow; show horse and rider together in every view" &
wait
