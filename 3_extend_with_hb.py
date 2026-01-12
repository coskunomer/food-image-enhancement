import os
import glob
import random
from PIL import Image
from backgroundremover.bg import remove

# ----------------------------
# CONFIG
# ----------------------------
SRC_PIZZA_AMATEUR = "data/amateur"
SRC_PIZZA_PRO     = "data/professional"

SRC_BURGER_AMATEUR = "./hamburger"
SRC_BURGER_PRO     = "./Hamburgers"

OUT = "clean_data/pizza"
IMG_SIZE = (256, 256)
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
    remove_bg_white(input_path, output_path)
    img = Image.open(output_path).convert("RGB")
    img = img.resize(IMG_SIZE, Image.LANCZOS)
    img.save(output_path, "JPEG", quality=95)


# ----------------------------
# SAFE UNIQUE INDEX FINDER
# ----------------------------
def get_next_index(folder, prefix):
    """
    Scans folder for existing files matching prefix_xxx.jpg
    and returns next unused index.
    """
    max_index = -1
    for filename in os.listdir(folder):
        if filename.startswith(prefix + "_") and filename.endswith(".jpg"):
            try:
                idx = int(filename.replace(prefix + "_", "").replace(".jpg", ""))
                if idx > max_index:
                    max_index = idx
            except:
                pass

    return max_index + 1   # next safe index


# ----------------------------
# PROCESSING
# ----------------------------
def process_domain(src_folder, out_train, out_test, prefix):
    files = load_all_images(src_folder)
    random.shuffle(files)
    split_idx = int(len(files) * (1 - TEST_RATIO))

    train_files = files[:split_idx]
    test_files  = files[split_idx:]

    # train folder indexing
    train_start = get_next_index(out_train, prefix)
    for i, f in enumerate(train_files):
        out_path = os.path.join(out_train, f"{prefix}_{train_start + i}.jpg")
        save_resized(f, out_path)

    # test folder indexing
    test_start = get_next_index(out_test, prefix)
    for i, f in enumerate(test_files):
        out_path = os.path.join(out_test, f"{prefix}_{test_start + i}.jpg")
        save_resized(f, out_path)

    print(f"Processed {len(train_files)} train and {len(test_files)} test images from {src_folder}")


# ----------------------------
# RUN
# ----------------------------
print("\nProcessing PIZZA (A/B)...")
process_domain(SRC_PIZZA_AMATEUR, os.path.join(OUT, "trainA"), os.path.join(OUT, "testA"), "A")
process_domain(SRC_PIZZA_PRO,     os.path.join(OUT, "trainB"), os.path.join(OUT, "testB"), "B")

print("\nProcessing HAMBURGER (A/B)...")
process_domain(SRC_BURGER_AMATEUR, os.path.join(OUT, "trainA"), os.path.join(OUT, "testA"), "A")
process_domain(SRC_BURGER_PRO,     os.path.join(OUT, "trainB"), os.path.join(OUT, "testB"), "B")

print("\n✔ Dataset updated safely! No overwrites will ever occur.")
