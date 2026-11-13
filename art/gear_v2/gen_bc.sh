#!/bin/bash
# Nhóm B (tóc) + C (Mãnh Tướng đủ bộ). Chạy từ art/gear_v2.
T="node ../../../tools/gpt-image.mjs"
COMMON="Keep the exact same bald chibi heads, same faces, same size and same position in every cell; 3 columns = front view, side view (facing right), back view; each ROW is one hairstyle shown from those 3 angles. Draw the hair in NEUTRAL MID-GREY (#8A8A8A with darker grey #555 shading) so it can be recolored later. Thick dark brown outline, 2-tone cel shading, light from top-left. Flat magenta #FF00FF background, no text, no hat."
NAPE="IMPORTANT: draw ONLY the hair that would still show below the rim of a helmet: the top and crown of the head stay completely BALD skin; only the nape hair at the back of the neck, the hair behind the ears, and any tail, braid or loose hair hanging down below ear level."
hair() { # g ver idx "styles"
  local extra=""; [ "$2" = nape ] && extra="$NAPE"
  $T raw/hair2_$1_$2_$3.png "Edit this image. $COMMON $extra Rows top to bottom: $4" --style none --size 1024x1536 --quality medium --image raw/ref_head_$1.png > raw/hair2_$1_$2_$3.log 2>&1
}
M1="1) Han dynasty man's simple topknot bun on top; 2) high topknot wrapped with a cloth headband tied at back; 3) loose shoulder-length hair parted in middle; 4) topknot bun plus a full thick beard and sideburns."
M2="1) long ponytail tied high at the back; 2) topknot bun placed off-center to one side; 3) short messy spiky wild hair; 4) topknot bun with long front bangs falling over the forehead."
F1="1) elegant high bun with a hairpin ornament; 2) double buns on both sides of the head; 3) very long straight loose hair flowing down to the waist; 4) long high ponytail."
F2="1) low bun at the nape of the neck; 2) two long braids hanging in front of the shoulders; 3) bun with straight blunt bangs; 4) half-up hair: top tied in a small bun, the rest long and loose."
gear() { # g tier "desc"
  $T raw/full_chien_$1_t$2.png "Edit this image. Keep the exact same three chibi characters: same pose, same bald head, same face, same proportions, same size and position in each cell (front, side facing right, back). Dress them as a Three Kingdoms Han dynasty warrior (class: heavy warrior). Wearing: $3 Every piece must be clearly separate and readable: helmet/headwear, upper armor, trousers/leg armor, boots, gloves/bracers, belt, cape behind the back, necklace, jade pendant at the hip. No weapon. Thick dark brown outline, 2-tone cel shading, light from top-left. Flat magenta #FF00FF background, no shadow, no text." --style none --size 1536x1024 --quality medium --image raw/body2_$1.png > raw/full_chien_$1_t$2.log 2>&1
}
T00="a dark red cloth head wrap; padded thick reddish-brown cloth tunic with cross collar; plain brown cloth trousers; straw sandals with leg wraps; simple cloth wrist bands; a plain cloth sash belt; a short rough beige cloth cape; a simple cord necklace with a wooden bead; a small plain green jade disc hanging at the hip."
T05="an iron helmet with a short red plume; iron scale lamellar armor with dark red (#B8322A) trim and shoulder guards; leather trousers with iron knee plates; brown leather boots; iron bracers; a bronze-buckled leather belt; a dark red cape to the knees; a bronze chain necklace with a small medallion; a green jade pendant with red tassel at the hip."
T10="a polished steel helmet with bronze (#C9873A) trim and a long red tassel plume; bright polished steel plate lamellar armor with bronze edges and a tiger face on the chest; steel thigh guards over red trousers; steel-plated boots; ornate steel gauntlets; a wide belt with a bronze beast-head buckle; a long flowing vermilion red cape; a gold chain necklace with a jade medallion; a white jade pendant with a gold tassel at the hip."
hair nam full 1 "$M1" & hair nam full 2 "$M2" & hair nu full 1 "$F1" & hair nu full 2 "$F2" & wait
hair nam nape 1 "$M1" & hair nam nape 2 "$M2" & hair nu nape 1 "$F1" & hair nu nape 2 "$F2" & wait
gear nam 00 "$T00" & gear nam 05 "$T05" & gear nam 10 "$T10" & wait
gear nu 00 "$T00" & gear nu 05 "$T05" & gear nu 10 "$T10" & wait
echo DONE
