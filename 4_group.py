import os
import shutil

PATH = "/Users/coskunomer/Downloads/pizza_enhancer/test_15/images"
OUT = "/Users/coskunomer/Downloads/pizza_enhancer/grouped"

os.makedirs(OUT, exist_ok=True)

images = os.listdir(PATH)

# Valid combinations
valid = {
    ("real", "A"),
    ("fake", "B"),
    ("rec", "A")
}

for filename in images:
    if not filename.startswith("A_"):
        continue

    # Example: A_pizza_0_real_B.png
    parts = filename.split("_")  # ['A', 'pizza', '0', 'real', 'B.png']

    _, category, number, img_type, side_ext = parts
    side = side_ext.split(".")[0]  # B from "B.png"

    # Check if valid
    if (img_type, side) not in valid:
        continue

    # Destination folder:
    out_dir = f"{OUT}/{category}/{number}"
    os.makedirs(out_dir, exist_ok=True)

    # Final filename: real_A.png, fake_B.png, rec_A.png
    new_name = f"{img_type}_{side}.png"

    shutil.copy(
        os.path.join(PATH, filename),
        os.path.join(out_dir, new_name)
    )

print("Done!")
