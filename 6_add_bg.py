import os
import io
import numpy as np
from PIL import Image
from backgroundremover.bg import remove

PRODUCT_DIR = "/Users/coskunomer/Downloads/results/pizza_enhancer_512/test_latest/images"
BACKGROUND_DIRS = ["backgrounds/marble", "backgrounds/wooden"]
OUTPUT_DIR = "output"

os.makedirs(OUTPUT_DIR, exist_ok=True)

TARGET_FILES = [
    "A_baklava_30_fake_B.png",
    "A_pizza_7_fake_B.png",
    "A_hamburger_6_fake_B.png",
    "A_french_fries_24_fake_B.png",
    "A_french_fries_43_fake_B.png",
    "A_chicken_quesadilla_47_fake_B.png",
    "A_chicken_quesadilla_64_fake_B.png",
    "A_pizza_5_fake_B.png",
    "A_hamburger_14_fake_B.png"
]

# -----------------------------
# LOAD BACKGROUNDS
# -----------------------------
backgrounds = []
for folder in BACKGROUND_DIRS:
    for f in os.listdir(folder):
        if f.lower().endswith((".png", ".jpg", ".jpeg")):
            backgrounds.append({
                "path": os.path.join(folder, f),
                "name": os.path.splitext(f)[0],
                "folder": os.path.basename(folder)
            })

# -----------------------------
# PROCESS
# -----------------------------
for file in TARGET_FILES:
    product_path = os.path.join(PRODUCT_DIR, file)
    if not os.path.exists(product_path):
        continue

    out_dir = os.path.join(OUTPUT_DIR, os.path.splitext(file)[0])
    os.makedirs(out_dir, exist_ok=True)

    # BACKGROUND REMOVAL
    with open(product_path, "rb") as f:
        product = Image.open(io.BytesIO(remove(f.read()))).convert("RGBA")

    alpha = product.split()[-1]

    # CROP TO FOREGROUND
    a = np.array(alpha)
    ys, xs = np.where(a > 10)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()

    product = product.crop((x0, y0, x1, y1))
    alpha = alpha.crop((x0, y0, x1, y1))

    for bg in backgrounds:
        bg_img = Image.open(bg["path"]).convert("RGB")

        bw, bh = bg_img.size
        fw, fh = product.size
        x = (bw - fw) // 2
        y = (bh - fh) // 2

        canvas = bg_img.copy()

        # JUST PASTE — NO SHADOW
        canvas.paste(product, (x, y), alpha)

        out = f"{bg['folder']}_{bg['name']}.png"
        canvas.save(os.path.join(out_dir, out))
