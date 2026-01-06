import pandas as pd
import sqlite3

def ingest_and_store(csv_path="C:/Users/admin/Desktop/archive/Fitness Tracker Data Analysis.csv"):
    # --- Load CSV ---
    df = pd.read_csv(csv_path)

    # --- Quick overview of data ---
    print("Sample Data:")
    print(df.head())

    print("\nDataset Shape:")
    print(df.shape)

    print("\nDataset Info:")
    print(df.info())

    print("\nMissing Values per Column:")
    print(df.isnull().sum())

    # --- Remove missing values ---
    df = df.dropna()

    # --- Select relevant columns ---
    selected_columns = ['timestamp', 'steps', 'heart_rate', 'sleep_time', 'exercise_time']
    df_selected = df[selected_columns].dropna()

    print("\nSelected Columns Dataset:")
    print(df_selected.head())

    print("\nDataset Info After Selection:")
    print(df_selected.info())

    # --- Clean column names ---
    df_selected.columns = df_selected.columns.str.strip().str.lower().str.replace(" ", "_")

    # --- Extract exercise minutes from text ---
    def extract_minutes(value):
        if pd.isna(value):
            return None
        text = str(value).lower().strip().replace("minutes", "").replace("", "-")
        if "-" in text:
            parts = text.split("-")
            try:
                return (int(parts[0].strip()) + int(parts[1].strip())) / 2
            except:
                return None
        try:
            return int(text)
        except:
            return None

    df_selected["exercise_minutes"] = df_selected["exercise_time"].apply(extract_minutes)
    df_selected["sleep_hours"] = df_selected["sleep_time"].apply(lambda x: extract_minutes(x)/60 if extract_minutes(x) else None)

    # --- Remove invalid rows ---
    df_selected = df_selected[df_selected["exercise_minutes"].notna()]
    df_selected = df_selected[df_selected["sleep_hours"].between(0, 24)]

    print("\nCleaned Data:")
    print(df_selected.head())

    # --- Store in SQLite database ---
    conn = sqlite3.connect('fitness_tracker.db')
    df_selected.to_sql("fitness_data", conn, if_exists='replace', index=False)

    print("\nData successfully inserted into the database.")

    # --- Verify insertion ---
    query_result = pd.read_sql_query("SELECT * FROM fitness_data LIMIT 5;", conn)
    print("\nQueried Data from Database:")
    print(query_result)

    conn.close()

    return df_selected

if __name__ == "__main__":
    ingest_and_store()
