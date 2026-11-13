#!/bin/bash
# lô 5 (209–222) quái: lưới 3×2 = 2 quái × 3 hướng (xuống / ngang phải / lưng)
cd /Users/phongdo/Downloads/pagoda
OUT=server-hero-tam-quoc/art/su_ky/lo5_209_222/raw
gen() {
  P="A 3x2 grid of six equal cells separated by wide magenta gaps, no text, no labels. Top row: the SAME character A shown three times with identical outfit, colors and weapon: (1) facing down toward the viewer, front 3/4 view; (2) side view facing right, walking pose; (3) back view seen from behind, walking away up the screen. Bottom row: the SAME character B shown the same three ways in the same order. Character A: $2. Character B: $3"
  node tools/gpt-image.mjs "$OUT/$1.png" "$P" --style monster --size 1536x1024 > "$OUT/log_$1.txt" 2>&1
}
gen n1 "Niu Jin, Cao Cao general, heavy black lamellar armor, black-red helmet plume, big spear, square jaw (elite)" "Chen Ying, Guiyang local general, green-brown armor, red headscarf, iron trident fork (elite)" &
gen n2 "Jin Xuan, Wuling governor-general, dark teal robe armor, plumed helmet, long sword and round shield (elite)" "Xing Daorong, Lingling strongman, bare-shouldered, bronze armor skirt, giant battle axe (elite)" &
gen n3 "Eastern Wu spearman, red lamellar armor, red helmet tassel, long spear with red tassel" "Xiliang heavy iron cavalry, dark iron scale armor on rider and horse, horned helmet, long lance; show horse and rider together in every view" &
gen n4 "Cao Hong, Wei general, black armor with gold trim, black cape, heavy sabre (elite)" "Cheng Yi, Xiliang warlord under Ma Chao, fur-lined brown armor, Qiang style fur hat, crescent halberd (elite)" &
gen n5 "Steppe eagle, large brown golden eagle with spread wings, sharp talons (bird, flying)" "Zhou Shan, Wu officer, light blue armor, blue headband, twin short swords (elite)" &
gen n6 "Yang Huai, Liu Zhang's Shu general at Fu pass, green armor, bamboo-leaf cape, long spear (elite)" "Zhu Guang, Wei commander of Wan city, black lamellar armor, black shield and sabre (elite)" &
gen n7 "Wei Jiefan elite infantry, black heavy armor, square tall shield and spear, black helmet" "Wei heavy cavalry, black armor rider on dark armored horse, long lance; show horse and rider together in every view" &
gen n8 "Zhang He (Truong Cap), Wei general, dark purple armor, purple cape, long spear (elite)" "Shu sabre infantryman, green lamellar armor, green headband, broad dao sabre and wooden shield" &
gen n9 "Shu repeating crossbowman, green leather armor, green headwrap, holding a box-shaped repeating crossbow" "Eastern Wu archer, red leather armor, red headband, longbow and quiver" &
gen n10 "Li Yi, Shu general, green and gold armor, green plumed helmet, long spear, stern (boss)" "Wuxi barbarian warrior allied with Shu, tribal tattoos, feather headdress, leopard skin, spear (bai nhi binh)" &
gen n11 "Feng Xi, Shu commander, green armor with gold dragon trim, green cape, long sword (boss)" "Chang Diao, Wei general of Ruxu, black armor, black plume, two-handed great sword (boss)" &
wait
