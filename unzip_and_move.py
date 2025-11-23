# unzip and move all data files

import zipfile
from pathlib import Path
import shutil

# Folders
zip_folder = Path(r"C:\Users\drtia\OneDrive\Documents\temp\ziped")
output_folder = Path(r"C:\Users\drtia\OneDrive\Documents\temp\participation_check")

# Make sure the output folder exists
output_folder.mkdir(parents=True, exist_ok=True)

for zip_path in zip_folder.glob("*.zip"):
    print(f"Processing: {zip_path.name}")
    with zipfile.ZipFile(zip_path, 'r') as zf:
        for member in zf.infolist():
            # Skip directories
            if member.is_dir():
                continue

            # Only keep CSV files
            if not member.filename.lower().endswith(".csv"):
                continue

            # Get just the file name (strip any folder inside the zip)
            original_name = Path(member.filename).name

            # New name to avoid collisions
            # e.g., data.csv inside Day1.zip -> Day1_data.csv
            new_name = f"{zip_path.stem}_{original_name}"
            out_path = output_folder / new_name

            # Extract and save
            with zf.open(member) as src, open(out_path, "wb") as dst:
                shutil.copyfileobj(src, dst)

            print(f"  Saved: {out_path.name}")

print("Done!")
