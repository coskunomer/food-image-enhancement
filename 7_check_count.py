import os
from collections import Counter

base_dir = "/Users/coskunomer/cmpe537_project/clean_data"
folders = ["testA", "testB", "trainA", "trainB"]
types = ["baklava", "chicken_quesadilla", "french_fries", "hamburger", "pizza"]

for folder_name in folders:
    folder_path = os.path.join(base_dir, folder_name)

    counts = Counter()
    total_jpg = 0

    for fname in os.listdir(folder_path):
        if not fname.lower().endswith(".jpg"):
            continue

        total_jpg += 1
        fname_lower = fname.lower()

        matched = False
        for t in types:
            if t in fname_lower:
                counts[t] += 1
                matched = True
                break

        if not matched:
            counts["unknown"] += 1

    print(f"\n📁 Folder: {folder_name}")
    print(f"Total JPG files: {total_jpg}")
    print("Type distribution:")
    for t in types:
        print(f"  {t}: {counts[t]}")
    if counts["unknown"] > 0:
        print(f"  unknown: {counts['unknown']}")
