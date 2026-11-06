"""P56/chien/tools/mkprompts.py — prompt phác + pro 3 hướng cho chien nam/nu P5 Long Văn, P6 Thiên Tướng."""
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "source/prompts"
HEAD = ("Chibi game character concept, Three Kingdoms ancient China Han dynasty 184 AD, 2.5 heads tall, big head, big simple eyes, "
        "cel shaded 2-tone, thick dark brown outline (#2A1A12, never pure black), warm saturated colors, light from top-left, full body, "
        "no text, on a solid flat pure magenta #FF00FF background, no shadow, no gradient, no floor.")
OUTFIT = {
 "p5": ('tier-5 "Dragon Pattern Armor" (Long Van), clearly far richer than polished steel armor: lacquered dark armor whose plates are '
        'mid DARK STEEL-BLUE (#4A5A78 lit faces, this blue-slate is the main visible plate color, NOT flat black), true black (#2B2A30) only in the gaps '
        'and shadows between plates; a big raised GOLD (#D4A537, highlights #E8C547) coiling Chinese dragon relief across the chest plate, '
        'gold dragon-head shoulder guards with layered dark steel-blue plates, every plate row edged in bright GOLD; round JADE green (#2E8B57) clasps '
        'and jade disc buckles on chest straps and belt; RED cloth (#B8322A, darker #8E3B32) under-robe at collar and sleeve cuffs, a red cloth skirt edge '
        'under the tassets, red cord lacing and small red tassels hanging from the belt; dark steel-blue tassets edged in gold; '
        'dark steel-blue bracers with gold bands; red trousers; dark boots with gold toe caps. On the head a dark steel-blue Han-dynasty general\'s helmet '
        'with a gold rim band, a gold brow plate with a jade gem, two SHORT curved gold dragon horns on the top and a small RED horsehair tassel at the crown; '
        'helmet stays compact (horns short, not taller than half the head), the face stays fully visible, no headband.'),
 "p6": ('tier-6 legendary "Heavenly General Armor" (Thien Tuong), the most splendid divine general armor: IVORY WHITE (#EFE8D8) polished plates with '
        'rich GOLD (#D4A537, highlights #E8C547) ornate trim and gold engraved cloud patterns; BIG gold-and-ivory LION-HEAD shoulder guards (lion faces '
        'on both shoulders); a gold lion-face boss on the ivory chest plate; VERMILION RED (#B8322A, darker #8E3B32) cloth edges at collar, sleeve cuffs '
        'and a red skirt edge under ivory tassets edged in gold, red cord lacing and red tassels; gold belt with a big lion buckle; ivory bracers with '
        'gold bands; red trousers; ivory-and-gold boots. On the head a divine general\'s ivory-and-gold helmet with a gold rim, a gold flame-shaped crest '
        'and a pair of WHITE-and-gold FEATHER WINGS rising on the sides of the helmet (wings moderate size, swept back, not wider than the shoulders), '
        'a red tassel at the crown; the face stays fully visible, no headband. NO cape, NO cloak, NO halo, NO glow, NO aura.'),
}
DIRS = {"down": "character faces the viewer, facing down.",
        "side": "character in side view facing right, mid-stride like the reference.",
        "up": "character seen from the back, facing away from the viewer (up). Show the back of the helmet{h}."}
UPH = {"p5": " with its neck flap, the dragon horns and the red tassel", "p6": " with its neck flap, the feather wings and the red tassel"}
POSE = ("Rig pose for 2D cutout animation: empty hands (no weapon), arms hanging down slightly away from the body with a clear magenta gap "
        "between arms and torso{x}, legs apart with a gap between them, whole body visible.")
ART = " Han dynasty Chinese armor, NOT Japanese samurai armor."
for t in ("p5", "p6"):
    o = OUTFIT[t]
    sk = (f"{HEAD}\nThe reference image is the approved rig drawing of this character. Redraw the SAME character in EXACTLY the same pose, framing and "
          f"canvas position: same size, same head size and position, same face, same arm and leg placement, same feet position, same outline thickness "
          f"and proportions.\nChange ONLY the outfit to {o}{ART}\n3/4 top-down view (camera above, looking down about 35 degrees), {DIRS['down']}\n"
          + POSE.format(x=""))
    (OUT / f"chien_nam_{t}_sketch.txt").write_text(sk)
    for d in DIRS:
        dl = DIRS[d].format(h=UPH[t])
        nam = (f"{HEAD}\nThe FIRST reference image is the approved rig drawing of this character. Redraw the SAME character in EXACTLY the same pose, "
               f"framing and canvas position: same size, same head size and position, same face, same arm and leg placement, same feet position, same "
               f"outline thickness and proportions.\nThe SECOND reference image shows the new armor design (front view): copy its armor and helmet design "
               f"exactly, but keep pose, framing and size from the FIRST reference. Change ONLY the outfit to {o}{ART}\n"
               f"3/4 top-down view (camera above, looking down about 35 degrees), {dl}\n" + POSE.format(x=" exactly like the first reference"))
        (OUT / f"chien_nam_{t}_{d}.txt").write_text(nam)
        o2 = o.replace("the face stays fully visible", "her high black ponytail comes out through an opening at the back-top of the helmet; the face stays fully visible")
        dl2 = dl.replace("the red tassel.", "the red tassel and her ponytail.")
        nu = (f"{HEAD}\nThe FIRST reference image is the approved rig drawing of this FEMALE character (young woman warrior, slim build, high black ponytail). "
              f"Redraw the SAME woman in EXACTLY the same pose, framing and canvas position: same size, same head size and position, same female face, same "
              f"ponytail position, same arm and leg placement, same feet position, same outline thickness and proportions.\nThe SECOND reference image is a MALE "
              f"character wearing the same armor design in the same view direction: use it ONLY for the armor and helmet design and tailor it to her female "
              f"figure; do NOT copy his face, body or hair, keep pose, framing and size from the FIRST reference. Change ONLY the outfit to {o2} "
              f"Tailored to her slimmer female figure.{ART}\n3/4 top-down view (camera above, looking down about 35 degrees), {dl2}\n"
              + POSE.format(x=" exactly like the first reference"))
        (OUT / f"chien_nu_{t}_{d}.txt").write_text(nu)
print(sorted(p.name for p in OUT.glob("*.txt")))
