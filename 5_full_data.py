import os
import glob
import random
from PIL import Image
from backgroundremover.bg import remove
import warnings
warnings.filterwarnings('ignore')

# ============================
# CONFIG
# ============================
DATASETS = {
    "pizza": {
        "amateur": "raw_data/pizza_amateur",
        "professional": "raw_data/pizza_professional",
        "remove_bg_professional": True
    },
    "hamburger": {
        "amateur": "raw_data/hamburger_amateur",
        "professional": "raw_data/hamburger_professional",
        "remove_bg_professional": False
    },
    "baklava": {
        "amateur": "raw_data/baklava_amateur",
        "professional": "raw_data/baklava_professional",
        "remove_bg_professional": False
    },
    "french_fries": {
        "amateur": "raw_data/french_fries_amateur",
        "professional": "raw_data/french_fries_professional",
        "remove_bg_professional": False
    },
    "chicken_quesadilla": {
        "amateur": "raw_data/chicken_quesadilla_amateur",
        "professional": "raw_data/chicken_quesadilla_professional",
        "remove_bg_professional": False
    }
}

OUT_DIR = "clean_data"
IMG_SIZE = (512, 512)
TEST_RATIO = 0.1
EXTENSIONS = ("jpg", "jpeg", "png", "webp")

# ============================
# SETUP OUTPUT STRUCTURE
# ============================
for split in ["trainA", "trainB", "testA", "testB"]:
    os.makedirs(os.path.join(OUT_DIR, split), exist_ok=True)

# ============================
# HELPERS
# ============================
def load_images(path):
    files = []
    for ext in EXTENSIONS:
        files.extend(glob.glob(os.path.join(path, f"**/*.{ext}"), recursive=True))
    return files


def remove_bg_to_white(input_path, output_path):
    with open(input_path, "rb") as f:
        data = f.read()

    result = remove(
        data,
        model_name="u2net",
        background_color=(255, 255, 255)
    )

    with open(output_path, "wb") as f:
        f.write(result)


def resize_only(input_path, output_path):
    img = Image.open(input_path).convert("RGB")
    img = img.resize(IMG_SIZE, Image.LANCZOS)
    img.save(output_path, "JPEG", quality=95)


def process_image(input_path, output_path, remove_bg):
    if remove_bg:
        remove_bg_to_white(input_path, output_path)
        img = Image.open(output_path).convert("RGB")
    else:
        img = Image.open(input_path).convert("RGB")

    img = img.resize(IMG_SIZE, Image.LANCZOS)
    img.save(output_path, "JPEG", quality=95)


def get_next_index(folder, prefix):
    max_idx = -1
    for f in os.listdir(folder):
        if f.startswith(prefix + "_") and f.endswith(".jpg"):
            try:
                idx = int(f.split("_")[-1].replace(".jpg", ""))
                max_idx = max(max_idx, idx)
            except:
                pass
    return max_idx + 1

def process_domain(src, out_train, out_test, prefix, remove_bg):
    files = load_images(src)
    random.shuffle(files)

    split = int(len(files) * (1 - TEST_RATIO))
    train_files = files[:split]
    test_files = files[split:]

    train_idx = get_next_index(out_train, prefix)
    test_idx = get_next_index(out_test, prefix)

    for i, f in enumerate(train_files):
        out = os.path.join(out_train, f"{prefix}_{train_idx + i}.jpg")
        process_image(f, out, remove_bg)

    for i, f in enumerate(test_files):
        out = os.path.join(out_test, f"{prefix}_{test_idx + i}.jpg")
        process_image(f, out, remove_bg)

    print(f"{prefix}: {len(train_files)} train | {len(test_files)} test")


for category, cfg in DATASETS.items():
    print(f"\nProcessing {category.upper()}")

    # Amateur → Domain A (always remove BG)
    process_domain(
        cfg["amateur"],
        os.path.join(OUT_DIR, "trainA"),
        os.path.join(OUT_DIR, "testA"),
        f"A_{category}",
        remove_bg=True
    )

    # Professional → Domain B (conditional BG removal)
    process_domain(
        cfg["professional"],
        os.path.join(OUT_DIR, "trainB"),
        os.path.join(OUT_DIR, "testB"),
        f"B_{category}",
        remove_bg=cfg["remove_bg_professional"]
    )

print("\n✔ Dataset prepared correctly. Rules enforced.")
