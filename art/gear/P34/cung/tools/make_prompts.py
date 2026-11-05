"""P34/cung/tools/make_prompts.py — sinh prompt Meshy cho giáp P3 / P4 của cung_nam, cung_nu (3 hướng + bản phác down nam)."""
from pathlib import Path

P = Path(__file__).resolve().parents[1] / "source/prompts"
STYLE = (Path(__file__).resolve().parents[3] / "D/cung_nu/source/prompts/_style.txt").read_text().strip()

OUTFIT = {
    "p3": (
        'Change ONLY the outfit to tier-3 "Iron Scale Armor" for a light, agile ARCHER: a short sleeveless vest of small '
        "overlapping IRON scale plates covering chest, back and shoulders, steel grey (#9AA3AD lit, #5E6670 shaded, tiny "
        "#DCE3EA highlights), laced with GREEN cord; small rounded iron shoulder guards; under it a fitted GREEN cloth tunic "
        "(#3E8E4E, darker #2E8B57) showing at collar, short sleeves and hem edge; snug sleeves (not wide), dark brown leather "
        "bracers with iron studs on the forearms; dark brown leather belt with a bronze buckle; brown trousers tucked into "
        "dark brown boots. Keep the same leather quiver with arrows strapped diagonally on the back exactly like the "
        "reference. On the head a LIGHT iron Han-dynasty archer helmet: small rounded cap of steel-grey iron plates with a "
        "thin bronze rim band and a small top knob with a short GREEN tassel, short iron cheek/neck flaps that stay close to "
        "the head (the helmet is only slightly bigger than the head); the face stays fully visible. Han dynasty Chinese "
        "armor, NOT Japanese samurai armor. Flat large shapes."),
    "p4": (
        'Change ONLY the outfit to tier-4 "Refined Steel" for an elite, agile ARCHER: a fitted cuirass of small POLISHED '
        "STEEL lamellar plates (bright steel #BDC3CA / #DCE3EA with crisp white shine, shade #9AA3AD) covering chest, back "
        "and shoulders, every plate row edged with BRONZE trim (#C9873A); rounded polished steel shoulder guards with bronze "
        "rims; under it a fitted GREEN cloth tunic (#3E8E4E, darker #2E8B57) showing at collar, sleeve cuffs and the short "
        "skirt hem; snug sleeves, polished steel bracers with bronze edges on the forearms; dark brown leather belt with a "
        "large bronze buckle; brown trousers, dark brown boots with small steel shin plates. Keep the same leather quiver "
        "with arrows strapped diagonally on the back exactly like the reference (add a bronze rim to the quiver mouth). On "
        "the head a LIGHT polished steel Han-dynasty archer helmet with a bronze rim band and bronze ridge, a short GREEN "
        "plume on top, short close-fitting steel cheek/neck flaps (only slightly bigger than the head); the face stays fully "
        "visible. Han dynasty Chinese armor, NOT Japanese samurai armor. Flat large shapes, bright and clean."),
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

for t, outfit in OUTFIT.items():
    (P / f"cung_nam_{t}_down_sketch.txt").write_text("\n".join([STYLE, SAME, outfit, VIEW["down"], POSE]))
    for d, view in VIEW.items():
        (P / f"cung_nam_{t}_{d}.txt").write_text("\n".join([STYLE, SAME, SECOND_NAM, outfit, view, POSE]))
        (P / f"cung_nu_{t}_{d}.txt").write_text("\n".join([STYLE, FIRST_NU, SECOND_NU, outfit, view, POSE]))
print(sorted(p.name for p in P.glob("*.txt")))
