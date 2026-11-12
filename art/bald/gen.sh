#!/bin/zsh
# art/bald/gen.sh — đầu trọc cho 6 nhân vật × 3 hướng bằng GPT Image edit (ảnh gốc rig buoc2 → đệm 2:3 → /image/edits)
cd /Users/phongdo/Downloads/pagoda
B=server-hero-tam-quoc/art/bald
R=server-hero-tam-quoc/art/buoc2/work/rgba
P="Edit this exact image. Keep EVERYTHING identical: same chibi character, same pose, same framing, same position and size on the canvas, same face, eyes, ears, clothes, weapon, colors, thick dark brown outline and cel shading. ONLY change: remove ALL of the hair (no hair, no headband, no hair ribbon, no bun, no braid, no ponytail, no bangs, no sideburns) so the character is completely bald with a smooth clean skin-colored scalp; the round skull shape is fully visible with the same outline style. Keep the solid flat magenta #FF00FF background."
for hero in ${=1}; do
  for d in down side up; do
    src=$(ls $R/${hero}_${d}_rig_v*.png | sort | tail -1)
    out=$B/raw/${hero}_${d}_v1.png
    [ -f $out ] && continue
    uv run --with pillow python -c "
from PIL import Image
im=Image.open('$src').convert('RGBA'); w,h=im.size; H=w*3//2
bg=Image.new('RGBA',(w,max(H,h)),(255,0,255,255)); bg.alpha_composite(im,(0,(max(H,h)-h)//2)); bg.convert('RGB').save('$B/ref/${hero}_${d}.png')"
    node tools/gpt-image.mjs $out "$P" --image $B/ref/${hero}_${d}.png --style none --size 1024x1536 2>&1 | tail -1
  done
done
