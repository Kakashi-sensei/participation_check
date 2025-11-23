# ready to test merge
import pandas as pd
from pathlib import Path
import re

# Folder containing your cleaned/renamed CSVs
folder = Path(r"C:\Users\drtia\OneDrive\Documents\temp\participation_check")

# Output file
output_file = folder / "merged_coworker_by_day_long.csv"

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

# Collect dataframes per day and timepoint
# structure: day_dfs[day][timepoint] = dataframe
day_dfs = {}

# Only pick the coworker files, not merged outputs
for csv_path in sorted(folder.glob("Day_*_Coworker_*.csv")):
    print(f"Processing: {csv_path.name}")

    # --- parse day and timepoint from filename ---
    # e.g., "Day_1_Coworker_Midday.csv" → day=1, tp="Midday"
    m = re.match(r"Day_(\d+)_Coworker_([A-Za-z]+)", csv_path.stem)
    if not m:
        print(f"❌ Could not parse day/timepoint from: {csv_path.name}, skipping.")
        continue
    day_num = int(m.group(1))
    timepoint = m.group(2)  # e.g., "Midday", "Afternoon", "Evening"

    # --- read csv ---
    df = pd.read_csv(csv_path)

    # --- Safety check: enough rows & columns for F-column check ---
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

    # --- Rename all non-RecipientEmail columns with timepoint prefix ---
    # e.g., Negative_Disclose_1 → Midday_Negative_Disclose_1
    rename_dict = {
        col: f"{timepoint}_{col}"
        for col in df.columns
        if col != "RecipientEmail"
    }
    df = df.rename(columns=rename_dict)

    # Keep RecipientEmail first
    cols = ["RecipientEmail"] + [c for c in df.columns if c != "RecipientEmail"]
    df = df[cols]

    # --- store in day_dfs ---
    if day_num not in day_dfs:
        day_dfs[day_num] = {}
    day_dfs[day_num][timepoint] = df

# --- Now wide-merge within each day, then stack days with test_days ---

all_days_long = []

for day_num in sorted(day_dfs.keys()):
    tps = day_dfs[day_num]
    print(f"Merging timepoints for Day {day_num}: {list(tps.keys())}")

    # Start with one timepoint, then outer-join the rest
    day_df_list = list(tps.values())
    merged_day = day_df_list[0]
    for df_other in day_df_list[1:]:
        merged_day = pd.merge(
            merged_day,
            df_other,
            on="RecipientEmail",
            how="outer"
        )

    # Add test_days column (numeric day index)
    merged_day["test_days"] = day_num

    all_days_long.append(merged_day)

# Stack all days (long format)
if all_days_long:
    result = pd.concat(all_days_long, ignore_index=True)
    result.to_csv(output_file, index=False)
    print(f"\nMerged long-by-day file saved to: {output_file}")
else:
    print("No day-level data found to merge.")
