# merge files -- outer join (wide join)
import pandas as pd
from pathlib import Path

# Folder containing your renamed CSVs
folder = Path(r"C:\Users\drtia\OneDrive\Documents\temp\participation_check")

# Output file (new style merge)
output_file = folder / "merged_coworker_by_email.csv"

def is_number(x):
    """Return True if x looks like a number, False otherwise."""
    if pd.isna(x):
        return False
    s = str(x).strip()
    if s == "":
        return False
    s = s.replace(",", "")  # handle "1,234"
    try:
        float(s)
        return True
    except ValueError:
        return False

merged_df = None

# Only use the coworker files
file_pattern = "Day_*_Coworker_*.csv"

for csv_path in sorted(folder.glob(file_pattern)):
    print(f"Processing: {csv_path.name}")

    df = pd.read_csv(csv_path)

    # --- Safety check: enough rows & columns ---
    if df.shape[0] < 2 or df.shape[1] < 6:
        print(f"❌ ERROR in {csv_path.name}: not enough rows or columns to perform the F-column check.")
        raise SystemExit(1)

    # --- Check 2nd and 3rd lines (index 0 and 1), column F (index 5) is NOT numeric ---
    for idx in [0, 1]:
        value = df.iloc[idx, 5]  # 6th column (F)
        if is_number(value):
            print(
                f"❌ ERROR in {csv_path.name}: "
                f"line {idx+2} (data row {idx+1}), column 6 (F) is numeric: {repr(value)}. "
                "Aborting merge."
            )
            raise SystemExit(1)

    # --- Drop the 2nd and 3rd lines of the file (first two data rows) ---
    df = df.iloc[2:, :].copy()

    # --- Check that RecipientEmail exists ---
    if "RecipientEmail" not in df.columns:
        print(f"❌ ERROR in {csv_path.name}: 'RecipientEmail' column not found. Aborting merge.")
        raise SystemExit(1)

    # --- Build prefix from filename ---
    # e.g., "Day_1_Coworker_Midday" -> "Day_1_Midday"
    stem = csv_path.stem
    prefix = stem.replace("_Coworker", "")

    # --- Rename all non-RecipientEmail columns with file-based prefix ---
    rename_dict = {
        col: f"{prefix}_{col}"
        for col in df.columns
        if col != "RecipientEmail"
    }
    df = df.rename(columns=rename_dict)

    # Keep RecipientEmail first, then all the prefixed columns
    cols = ["RecipientEmail"] + [c for c in df.columns if c != "RecipientEmail"]
    df = df[cols]

    # --- Merge with master dataframe by RecipientEmail (wide format) ---
    if merged_df is None:
        merged_df = df
    else:
        merged_df = pd.merge(
            merged_df,
            df,
            on="RecipientEmail",
            how="outer",  # keep all emails
        )

# --- Save result ---
if merged_df is not None:
    merged_df.to_csv(output_file, index=False)
    print(f"\nWide merged file saved to: {output_file}")
else:
    print("No CSV files found to merge.")
