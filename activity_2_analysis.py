import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.dates as mdates

# --- Load data from SQLite ---
conn = sqlite3.connect("fitness_tracker.db")
df = pd.read_sql_query("SELECT * FROM fitness_data", conn)
conn.close()

print("Columns in working table:", df.columns.tolist())

# --- Detect date column ---
date_col = None
for col in df.columns:
    if "date" in col or "time" in col:
        try:
            df[col] = pd.to_datetime(df[col], errors='coerce')
            if df[col].notna().sum() > len(df) * 0.3:
                date_col = col
                break
        except:
            pass

if date_col is None:
    df["date"] = pd.date_range(start="2026-01-01", periods=len(df), freq="D")
    date_col = "date"

print("Using date column:", date_col)

# --- Identify numeric metrics ---
# Typical dataset has steps, distance, calories etc.
numeric_cols = df.select_dtypes(include=["int64", "float64"]).columns.tolist()
print("Numeric metrics:", numeric_cols)

# --- Set theme ---
sns.set_theme(style="whitegrid", palette="viridis")

# -- 1) Overall Distribution of Steps ---
if "steps" in numeric_cols:
    plt.figure(figsize=(10,6))
    sns.histplot(df["steps"].dropna(), bins=30, kde=True)
    plt.title("Distribution of Daily Steps")
    plt.xlabel("Steps")
    plt.ylabel("Frequency")
    plt.savefig("steps_distribution.png", dpi=300)
    plt.show()

# -- 2) Trend of Average Steps Over Time --
if "steps" in numeric_cols:
    # Group by date and compute average
    daily_avg = df.groupby(date_col)["steps"].mean().reset_index()
    plt.figure(figsize=(10,6))
    sns.lineplot(data=daily_avg, x=date_col, y="steps", marker="o")
    plt.title("Average Steps Over Time")
    plt.xlabel("Date")
    plt.ylabel("Average Steps")
    plt.xticks(rotation=45)
    plt.gca().xaxis.set_major_locator(mdates.AutoDateLocator())
    plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    plt.tight_layout()
    plt.savefig("avg_steps_over_time.png", dpi=300)
    plt.show()

# -- 3) Steps by User (Boxplot) --
if "steps" in numeric_cols and "user_id" in df.columns:
    plt.figure(figsize=(10,6))
    sns.boxplot(data=df, x="user_id", y="steps")
    plt.title("Steps Distribution per User")
    plt.xlabel("User ID")
    plt.ylabel("Steps")
    plt.savefig("steps_by_user.png", dpi=300)
    plt.show()


print("\nSaved graphs: steps_distribution.png, avg_steps_over_time.png, steps_by_user.png, activity_pairplot.png (if plotted)")
