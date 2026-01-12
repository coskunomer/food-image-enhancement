import os
import glob
import random
from PIL import Image
from backgroundremover.bg import remove

# ----------------------------
# CONFIG
# ----------------------------
SRC_AMATEUR_PIZZA = "raw_data/amateur"
SRC_PRO_PIZZA = "raw_data/professional"

SRC_AMATEUR_CHICKEN_QUESADILLA = "raw_data/chicken_quesadilla_amateur"
SRC_PRO_CHICKEN_QUESADILLA = "raw_data/chicken_quesadilla_professional"

SRC_AMATEUR_FRENCH_FRIES = "raw_data/french_fries_amateur"
SRC_PRO_FRENCH_FRIES = "raw_data/french_fries_professional"

SRC_AMATEUR_BAKLAVA = "raw_data/baklava_amateur"
SRC_PRO_BAKLAVA = "raw_data/baklava_professional"

SRC_AMATEUR_HAMBURGER = "raw_data/hamburger_amateur"
SRC_PRO_HAMBURGER = "raw_data/hamburger_professional"

OUT = "clean_data"
IMG_SIZE = (512, 512)
TEST_RATIO = 0.1

for split in ["trainA", "trainB", "testA", "testB"]:
    os.makedirs(os.path.join(OUT, split), exist_ok=True)

# ----------------------------
# HELPERS
# ----------------------------
def load_all_images(path, extensions=("jpg", "jpeg", "png", "webp")):
    files = []
    for ext in extensions:
        files.extend(glob.glob(os.path.join(path, f"**/*.{ext}"), recursive=True))
    return files


def remove_bg_white(input_path, output_path):
    """
    Remove background and replace with white.
    """
    with open(input_path, "rb") as f:
        data = f.read()

    img_data = remove(
        data,
        model_name="u2net",
        background_color=(255, 255, 255)
    )

    with open(output_path, "wb") as f:
        f.write(img_data)


def save_resized(input_path, output_path):
    """
    Remove bg + resize and save as JPEG.
    """
    remove_bg_white(input_path, output_path)

    img = Image.open(output_path).convert("RGB")
    img = img.resize(IMG_SIZE, Image.LANCZOS)
    img.save(output_path, "JPEG", quality=95)

# ----------------------------
# PROCESSING
# ----------------------------
def process_domain(src_folder, out_train, out_test, prefix):
    files = load_all_images(src_folder)
    random.shuffle(files)
    split_idx = int(len(files) * (1 - TEST_RATIO))

    train_files = files[:split_idx]
    test_files  = files[split_idx:]

    for i, f in enumerate(train_files):
        save_resized(f, os.path.join(out_train, f"{prefix}_{i}.jpg"))

    for i, f in enumerate(test_files):
        save_resized(f, os.path.join(out_test, f"{prefix}_{i}.jpg"))

    print(f"Processed {len(train_files)} train and {len(test_files)} test images from {src_folder}")


# ----------------------------
# RUN
# ----------------------------
# print("Processing amateur pizza (Domain A)...")
process_domain(SRC_AMATEUR_PIZZA, os.path.join(OUT, "trainA"), os.path.join(OUT, "testA"), "A_pizza")

# print("Processing professional pizza (Domain B)...")
process_domain(SRC_PRO_PIZZA, os.path.join(OUT, "trainB"), os.path.join(OUT, "testB"), "B_pizza")


# NEW HAMBURGER DOMAINS
print("Processing amateur hamburger (Domain A)...")
process_domain(SRC_AMATEUR_HAMBURGER, os.path.join(OUT, "trainA"), os.path.join(OUT, "testA"), "A_burger")

print("Processing professional hamburgers (Domain B)...")
process_domain(SRC_PRO_HAMBURGER, os.path.join(OUT, "trainB"), os.path.join(OUT, "testB"), "B_burger")


print("\n✔ Dataset ready! Pizza + Hamburger images merged. Backgrounds removed → white.")
