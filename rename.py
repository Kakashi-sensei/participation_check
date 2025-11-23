# rename all files
import re
from pathlib import Path

# Folder containing the extracted CSV files
folder = Path(r"C:\Users\drtia\OneDrive\Documents\temp\participation_check")

# Pattern for files already in the desired format, so we don't rename twice
already_ok_pattern = re.compile(r"Day_\d+_Coworker_(Midday|Afternoon|Evening)$")

for file in folder.glob("*.csv"):
    old_name = file.stem  # filename without .csv

    # Skip if it's already in the desired format
    if already_ok_pattern.fullmatch(old_name):
        print(f"Skipping (already renamed): {file.name}")
        continue

    # --- 1. Extract day number ---
    # Handles: "DAY+1", "DAY 1", "Day 1", "DAY_1", etc.
    day_match = re.search(r"[Dd][Aa][Yy][\s+_]*([0-9]{1,2})", old_name)
    if not day_match:
        print(f"❌ Could not find day number in: {file.name}")
        continue
    day_num = day_match.group(1)  # e.g., "1", "10"

    # --- 2. Extract time of day (Midday / Afternoon / Evening) ---
    tod_match = re.search(r"(Midday|Afternoon|Evening)", old_name, re.IGNORECASE)
    if not tod_match:
        print(f"❌ Could not find time of day in: {file.name}")
        continue
    time_of_day = tod_match.group(1).capitalize()  # normalize to capitalized

    # --- 3. Build new filename ---
    new_stem = f"Day_{day_num}_Coworker_{time_of_day}"
    new_path = file.with_name(new_stem + file.suffix)

    # Safety: don't overwrite if something with that name already exists
    if new_path.exists():
        print(f"⚠️ Target already exists, skipping: {new_path.name}")
        continue

    # Rename
    print(f"Renaming: {file.name}  -->  {new_path.name}")
    file.rename(new_path)

print("Done renaming.")
