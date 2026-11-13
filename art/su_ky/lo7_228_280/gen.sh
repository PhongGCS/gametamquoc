#!/bin/bash
# lô 7 (228–280) quái đợt 4–5. Không chữ, không âm dương, không giáp Nhật.
cd /Users/phongdo/Downloads/pagoda
OUT=server-hero-tam-quoc/art/su_ky/lo7_228_280/raw
NO="no text, no yin-yang symbol, no Japanese samurai armor, Chinese Three Kingdoms era"
gen() {
  P="A 3x2 grid of six equal cells separated by wide magenta gaps, no text, no labels. Top row: the SAME character A shown three times with identical outfit, colors and weapon: (1) facing down toward the viewer, front 3/4 view; (2) side view facing right, walking pose; (3) back view seen from behind, walking away up the screen. Bottom row: the SAME character B shown the same three ways in the same order. Character A: $2. Character B: $3. $NO"
  node tools/gpt-image.mjs "$OUT/$1.png" "$P" --style monster --size 1536x1024 > "$OUT/log_$1.txt" 2>&1
}
gen g1 "Goguryeo foot soldier, fur-lined leather lamellar coat, round iron helmet with neck guard, long spear, fur boots" "Wigung, King of Goguryeo, red robe over gilded lamellar armor, fur mantle, gilt bronze crown with upright plates, long sword (boss)" &
gen g2 "Gongsun Yuan, warlord of Liaodong, dark purple robe over black lamellar armor, fur collar, long sword (boss)" "Bei Yan, Liaodong general, heavy dark-red armor, fur cape, big halberd (boss)" &
gen g3 "Xianbei horse archer riding a shaggy steppe pony, fur hat with ear flaps, leather coat, recurve bow; show horse and rider together in every view" "Han Zong, Wei general, steel-gray armor, dark-blue cape, long saber (boss)" &
gen g4 "Deng Zhong, Wei general, son of Deng Ai, dark armor with bronze trim, red cape, spear (boss)" "Shi Zuan, Wei general, black lamellar armor, short black cape, broad axe (boss)" &
gen g5 "Jin infantry soldier, crimson tunic over black lamellar vest, round helmet, halberd and wooden shield" "Jin cavalryman riding a brown war horse, crimson cape, iron helmet, lance; show horse and rider together in every view" &
gen g6 "Yang Zhao, Jin general, crimson-and-black heavy armor, tall red plume, long spear (boss)" "Underwater iron caltrop spike: big rusty iron spike cone chained to a stone, half covered with river weed (object, no people)" &
gen g7 "Wu river tower warship seen as a small chibi boat-monster: wooden multi-deck tower ship with plain red sails, shields along the rails, oars (object, no people)" "Wu river tower warship, same design, slightly damaged, burning ropes (object, no people)" &
wait
