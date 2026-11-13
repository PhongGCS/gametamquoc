"""ghép 6 ảnh bald src (nam/nữ × down/side/up) của 1 hệ × phẩm thành lưới 3×2 (ô 341×512, nền magenta) để GPT edit."""
import sys
from PIL import Image
cls, tier = sys.argv[1:3]
W, H = 341, 512
g = Image.new("RGB", (W * 3, H * 2), (255, 0, 255))
for r, sex in enumerate(["nam", "nu"]):
    for c, d in enumerate(["down", "side", "up"]):
        im = Image.open(f"src/{cls}_{sex}_{tier}_{d}_bald.png").convert("RGBA")  # 896×1200
        bg = Image.new("RGBA", (896, 1344), (255, 0, 255, 255)); bg.alpha_composite(im, (0, 72))
        g.paste(bg.convert("RGB").resize((W, H), Image.LANCZOS), (c * W, r * H))
g.save(f"redesign/ref/{cls}_{tier}.png")
