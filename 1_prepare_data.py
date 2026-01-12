import os
import glob
from PIL import Image
import random

# ----------------------------
# CONFIG
# ----------------------------
SRC_AMATEUR = "data/amateur"
SRC_PRO = "data/professional"

OUT = "data/pizza"
IMG_SIZE = (256, 256)
TEST_RATIO = 0.1

# Make output directories
for split in ["trainA", "trainB", "testA", "testB"]:
    os.makedirs(os.path.join(OUT, split), exist_ok=True)

def load_all_images(path, extensions=("jpg", "jpeg", "png", "webp")):
    files = []
    for ext in extensions:
        files.extend(glob.glob(os.path.join(path, f"**/*.{ext}"), recursive=True))
    return files

def save_resized(img_path, out_path):
    img = Image.open(img_path).convert("RGB")
    img = img.resize(IMG_SIZE, Image.LANCZOS)
    img.save(out_path, "JPEG", quality=95)

# -------------------------------------------------------
# PROCESS AMATEUR
# -------------------------------------------------------
print("Processing amateur (Domain A)...")
amateur_files = load_all_images(SRC_AMATEUR, extensions=("jpg", "jpeg", "png"))

random.shuffle(amateur_files)
split_idx = int(len(amateur_files) * (1 - TEST_RATIO))
train_files = amateur_files[:split_idx]
test_files  = amateur_files[split_idx:]

for i, f in enumerate(train_files):
    save_resized(f, os.path.join(OUT, "trainA", f"A_{i}.jpg"))

for i, f in enumerate(test_files):
    save_resized(f, os.path.join(OUT, "testA", f"A_{i}.jpg"))

print(f"Saved {len(train_files)} trainA and {len(test_files)} testA images.")


# -------------------------------------------------------
# PROCESS PROFESSIONAL
# -------------------------------------------------------
print("Processing professional (Domain B)...")
pro_files = load_all_images(SRC_PRO, extensions=("jpg","jpeg","png","webp"))

random.shuffle(pro_files)
split_idx = int(len(pro_files) * (1 - TEST_RATIO))
train_files = pro_files[:split_idx]
test_files  = pro_files[split_idx:]

for i, f in enumerate(train_files):
    save_resized(f, os.path.join(OUT, "trainB", f"B_{i}.jpg"))

for i, f in enumerate(test_files):
    save_resized(f, os.path.join(OUT, "testB", f"B_{i}.jpg"))

print(f"Saved {len(train_files)} trainB and {len(test_files)} testB images.")

print("\n✔ Dataset is ready!")
print("CycleGAN folder structure created at:", OUT)
