#!/bin/bash
# lô 6 (222–235) quái + làm lại bach_nhi_binh. Nam Man: KHÔNG mũ lông vũ kiểu thổ dân châu Mỹ — dùng hình xăm, vòng xương, lông thú, khăn vải, mũ mây đan.
cd /Users/phongdo/Downloads/pagoda
OUT=server-hero-tam-quoc/art/su_ky/lo6_222_235/raw
NOF="no feather headdress, no war bonnet, no Native American style"
gen() {
  P="A 3x2 grid of six equal cells separated by wide magenta gaps, no text, no labels. Top row: the SAME character A shown three times with identical outfit, colors and weapon: (1) facing down toward the viewer, front 3/4 view; (2) side view facing right, walking pose; (3) back view seen from behind, walking away up the screen. Bottom row: the SAME character B shown the same three ways in the same order. Character A: $2. Character B: $3"
  node tools/gpt-image.mjs "$OUT/$1.png" "$P" --style monster --size 1536x1024 > "$OUT/log_$1.txt" 2>&1
}
gen r1 "Southern Nanman warrior, dark tan skin with blue tribal tattoos, woven rattan helmet, bone necklace, leopard-skin loincloth, bamboo spear, $NOF" "Nanman poison archer, woven rattan conical hat, cloth headscarf, face stripes, short bow with green-tipped arrows, bone bracelets, $NOF" &
gen r2 "Meng Huo, Nanman king, huge muscular man, tiger-pelt cape, bronze armlets, crown of woven rattan with boar tusks, giant spiked club (boss), $NOF" "Wuxi tribal soldier serving Shu, tattooed arms, fur vest, red cloth headband, bone necklace, spear and small hide shield, $NOF" &
gen r3 "Rattan-armor soldier of Wuge, full body armor of woven brown oiled rattan, round rattan shield, curved sabre, rattan helmet" "Wutugu, giant king of Wuge, enormous, armor of thick woven rattan, scaly greenish skin, bare feet, huge iron mace (boss), $NOF" &
gen r4 "King Mulu riding a white war elephant, beast-tamer king with fur cape and bone ornaments, holding a bell staff (boss), $NOF; show elephant and rider together in every view" "Barbarian king's war tiger, big striped tiger with bronze collar and red cloth (four-legged animal)" &
gen r5 "Zhang Yi, Shu general, green lamellar armor, green plumed helmet, long spear (boss)" "Meng Da, turncoat general of Shangyong, dark brown armor, black cape, broad sword (boss)" &
gen r6 "Clouded leopard of the southern jungle, spotted, snarling (four-legged animal)" "Venomous green jungle snake, coiled and rearing, purple stripes (animal)" &
gen r7 "Lu river crocodile, big olive-green crocodile with open jaws (animal)" "Fake city wall of woven reed mats on wooden frame with painted battlements (object, no people)" &
gen r8 "Han De, Wei old general from Xiliang, white beard, silver armor, big axe (boss)" "Cao Xiu, Wei grand general, dark blue armor, black cape, long saber (boss)" &
gen r9 "Wang Shuang, Wei strongman general, heavy black armor, meteor hammer on a chain (boss)" "Fei Yao, Wei general, purple-black armor, plumed helmet, spear (boss)" &
gen r10 "Wudang Flying Army, elite Shu troops of southern origin, tattooed arms, green lamellar vest, red cloth headscarf, short spear and round rattan shield, $NOF" "Mountain ape, big gray long-armed ape, aggressive (animal)" &
gen r11 "Xu Zhi, Wei vanguard general, black-red armor, tall red plume, crescent halberd (elite)" "Zhuge Xu, Wei general, dark armor with silver trim, long sword (elite)" &
wait
