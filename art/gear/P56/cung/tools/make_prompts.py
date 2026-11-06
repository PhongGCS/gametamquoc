"""P56/cung/tools/make_prompts.py — sinh prompt Meshy cho giáp P5 / P6 của cung_nam, cung_nu (3 hướng + bản phác down nam)."""
from pathlib import Path

P = Path(__file__).resolve().parents[1] / "source/prompts"
STYLE = (Path(__file__).resolve().parents[3] / "D/cung_nu/source/prompts/_style.txt").read_text().strip()

OUTFIT = {
    "p5": (
        'Change ONLY the outfit to tier-5 "Dragon Pattern" (Long Van) for a light, agile elite ARCHER: a fitted cuirass of '
        "small LACQUERED dark armor plates whose lit faces are a clear slate BLUE-STEEL (#4A5A78, the main visible tone, "
        "NOT a black blob), pure black (#2B2A30) only in the narrow gaps and shadows; a raised GOLD dragon emblem coiling "
        "across the chest and small gold dragon heads embossed on the rounded shoulder guards (gold #D4A537 / #E8C547), "
        "every plate edge and the shoulder rims trimmed in bright GOLD; round JADE clasps (#2E8B57 / #1F4E5F) at the collar, "
        "on the shoulder straps and on the belt; under it a fitted GREEN cloth tunic (#3E8E4E, darker #2E8B57) showing at "
        "collar, sleeve cuffs and the short skirt hem, laced with GREEN cords; snug sleeves, blue-steel bracers with gold "
        "edges on the forearms; dark brown leather belt with a gold dragon buckle set with a jade stone; brown trousers, "
        "dark brown boots with small blue-steel shin plates edged in gold. Keep the same quiver with arrows strapped "
        "diagonally on the back exactly like the reference, now dark lacquered with a gold rim and a small jade bead. On "
        "the head a LIGHT close-fitting Han-dynasty archer helmet of the same blue-steel lacquer with a GOLD rim band and "
        "gold ridge, two SHORT curved golden horns (or a small coiled golden dragon) on the crown and a short GREEN tassel; "
        "short close-fitting cheek/neck flaps (only slightly bigger than the head); the face stays fully visible. Clearly "
        "richer and more luxurious than polished steel armor. No cape, no glow, no aura. Han dynasty Chinese armor, NOT "
        "Japanese samurai armor. Flat large shapes, readable at small size."),
    "p6": (
        'Change ONLY the outfit to tier-6 "Celestial General" (Thien Tuong), legendary divine armor for an agile elite '
        "ARCHER: a fitted cuirass of IVORY-WHITE plates (#EFE8D8, shade #C6BDAB) with bold GOLD trim and gold sun-disc "
        "mirror on the chest (gold #D4A537 / #E8C547), accents of CINNABAR RED (#B8322A) as a short sash knot at the belt "
        "and small red tassels; each shoulder guard is a GOLDEN LION HEAD (snarling lion face, mane in gold, clearly "
        "readable); under the armor a fitted GREEN cloth tunic (#3E8E4E, darker #2E8B57) showing at collar, sleeve cuffs "
        "and the short skirt hem with GREEN cord edging (archer class color); snug sleeves, ivory bracers with gold edges; "
        "gold-and-ivory belt with a lion-face buckle; brown trousers tucked into ivory-and-gold greaves over dark brown "
        "boots. Keep the same quiver with arrows strapped diagonally on the back exactly like the reference, now ivory "
        "with gold rims. On the head a divine general's helmet in ivory and gold, close-fitting around the head, with a "
        "gold rim band, a small red-gemmed crest and a PAIR of white-and-gold FEATHER WINGS sweeping up and back from the "
        "sides (compact, about half a head tall, not wider than the shoulders); short cheek/neck flaps; the face stays "
        "fully visible. NO cape, NO cloak, NO halo, NO glow, NO aura. Han dynasty Chinese heavenly general armor, NOT "
        "Japanese samurai armor, NOT European. Flat large shapes, bright and clean, readable at small size."),
}
VIEW = {
    "down": "3/4 top-down view (camera above, looking down about 35 degrees), character faces the viewer, facing down.",
    "side": "3/4 top-down view (camera above, looking down about 35 degrees), character in side view facing right, "
            "mid-stride like the reference.",
    "up": "3/4 top-down view (camera above, looking down about 35 degrees), character seen from the back, facing away from "
          "the viewer (up), the quiver on the back like the reference. Show the back of the helmet with its short neck "
          "flap; NO black hair mass visible on the back of the head (hair fully under the helmet).",
}
POSE = ("Rig pose for 2D cutout animation: empty hands (no weapon, no bow), arms hanging down slightly away from the body "
        "with a clear magenta gap between arms and torso exactly like the first reference, legs apart with a gap between "
        "them, whole body visible.")
SAME = ("The reference image is the approved rig drawing of this character. Redraw the SAME character in EXACTLY the "
        "same pose, framing and canvas position: same size, same head size and position, same face, same arm and leg "
        "placement, same feet position, same outline thickness and proportions.")
SECOND_NAM = ("The SECOND reference image shows the new outfit design (front view): copy its armor and helmet design "
              "exactly, but keep pose, framing and size from the FIRST reference.")
FIRST_NU = ("The FIRST reference image is the approved rig drawing of this FEMALE character. Redraw the SAME character in "
            "EXACTLY the same pose, framing and canvas position: same size, same head size and position, same face, same "
            "long black braid, same arm and leg placement, same feet position, same outline thickness and proportions.")
SECOND_NU = ("The SECOND reference image shows the new outfit design on the MALE counterpart (front view): copy its armor "
             "and helmet design and colors exactly, tailored to HER slimmer female figure, but keep pose, framing, size, "
             "face and hair from the FIRST reference. Her long black braid comes out from under the helmet at the nape "
             "and hangs exactly where it is in the first reference. Modest, fully covered, not sexualized.")

STRICT_NU = ("STRICT SIDE PROFILE: the head is in pure side profile looking to the RIGHT exactly like the FIRST reference "
             "(only one eye visible, nose and chin in profile), NOT a 3/4 front view. Legs, feet and stride exactly like "
             "the first reference. The THIRD reference shows the correct pose and profile in another armor: match its head "
             "angle, body, legs and braid position exactly, only the armor must be the new tier armor.")

for t, outfit in OUTFIT.items():
    (P / f"cung_nam_{t}_down_sketch.txt").write_text("\n".join([STYLE, SAME, outfit, VIEW["down"], POSE]))
    for d, view in VIEW.items():
        (P / f"cung_nam_{t}_{d}.txt").write_text("\n".join([STYLE, SAME, SECOND_NAM, outfit, view, POSE]))
        extra = [STRICT_NU] if d == "side" else []
        (P / f"cung_nu_{t}_{d}.txt").write_text("\n".join([STYLE, FIRST_NU, SECOND_NU, outfit, view, POSE] + extra))
print(sorted(p.name for p in P.glob("*.txt")))
