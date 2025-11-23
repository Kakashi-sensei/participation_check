# calculate pay
import pandas as pd
from pathlib import Path

folder = Path(r"C:\Users\drtia\OneDrive\Documents\temp\participation_check")
input_file = folder / "merged_coworker_by_email.csv"
output_file = folder / "merged_coworker_by_email_with_pay_components_v2.csv"

df = pd.read_csv(input_file)

# --- 1. Identify all Progress columns (each is a "process") ---
progress_cols = [c for c in df.columns if c.endswith("_Progress")]

# Sanity check
print(f"Found {len(progress_cols)} Progress columns.")

# --- 2. Count completed processes (>= 80) for each row ---
def count_completed_processes(row):
    vals = pd.to_numeric(row[progress_cols], errors="coerce")
    return (vals >= 80).sum()

df["completed_processes"] = df.apply(count_completed_processes, axis=1)

# --- 3. Count completed days (for bonus) as before ---
time_points = ["Midday", "Afternoon", "Evening"]

def count_completed_days_for_bonus(row):
    completed_days = 0
    for day in range(1, 11):  # Day_1 to Day_10
        cols = [f"Day_{day}_{tp}_Progress" for tp in time_points]

        # Only consider if all 3 columns exist
        if not all(col in df.columns for col in cols):
            continue

        vals = pd.to_numeric(row[cols], errors="coerce")
        if (vals >= 80).all():
            completed_days += 1

    return completed_days

df["completed_days"] = df.apply(count_completed_days_for_bonus, axis=1)

# --- 4. Bonus based on completed_days (same rule as before) ---
def compute_bonus(n_days):
    if n_days >= 10:
        return 32
    elif n_days >= 7:
        return 20
    elif n_days >= 4:
        return 10
    else:
        return 0

df["bonus"] = df["completed_days"].apply(compute_bonus)

# --- 5. Payment components ---
df["base_pay"] = 3
df["each_process"] = 1.5 * df["completed_processes"]  # replaces daily_component

df["pay"] = df["base_pay"] + df["each_process"] + df["bonus"]

# Quick peek
print(df[["RecipientEmail",
          "completed_processes",
          "completed_days",
          "each_process",
          "bonus",
          "base_pay",
          "pay"]].head())

# --- 6. Save result ---
df.to_csv(output_file, index=False)
print(f"\nSaved updated pay calculation to: {output_file}")
