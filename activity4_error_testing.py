import pandas as pd
import sqlite3
import unittest
import os

# --- Error handling functions ---

def load_csv(file_path):
    """Load CSV with error handling"""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"CSV not found at {file_path}")
    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        raise ValueError(f"Error reading CSV: {e}")
    return df

def clean_fitness_data(df):
    """Clean and validate fitness tracker data"""
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    
    if "steps" in df.columns:
        df = df[df["steps"].apply(lambda x: pd.to_numeric(x, errors='coerce')).ge(0)]
        df["steps"] = df["steps"].astype(float)
    if "heart_rate" in df.columns:
        df = df[df["heart_rate"].apply(lambda x: pd.to_numeric(x, errors='coerce')).ge(0)]
        df["heart_rate"] = df["heart_rate"].astype(float)
    if "sleep_hours" in df.columns:
        df = df[df["sleep_hours"].apply(lambda x: pd.to_numeric(x, errors='coerce')).between(0,24)]
        df["sleep_hours"] = df["sleep_hours"].astype(float)
    
    required = ["user_id","steps","sleep_hours","heart_rate"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    
    return df

def store_to_db(df, db_path=":memory:", table_name="fitness_data"):
    """Store dataframe to SQLite database"""
    with sqlite3.connect(db_path) as conn:
        df.to_sql(table_name, conn, if_exists='replace', index=False)

# --- Unit tests ---

class TestFitnessTracker(unittest.TestCase):
    def setUp(self):
        # Create a sample DataFrame with some invalid values
        self.df_valid = pd.DataFrame({
            "user_id": [1, 2],
            "steps": [6000, 8000],
            "sleep_hours": [7, 6.5],
            "heart_rate": [70, 80]
        })
        self.df_invalid = pd.DataFrame({
            "user_id":[1,2,3],
            "steps":[5000,8000,-100],    # Negative steps
            "sleep_hours":[7,6.5,30],    # Sleep too high
            "heart_rate":[70,-10,50]     # Negative heart
        })
        self.df_missing = pd.DataFrame({
            "user_id":[1],
            "steps":[5000]
        })

    def test_clean_valid_data(self):
        """This should pass: valid data returns same count"""
        cleaned = clean_fitness_data(self.df_valid.copy())
        self.assertEqual(len(cleaned), 2)

    def test_clean_invalid_data(self):
        """This should fail: not all invalid rows removed correctly"""
        with self.assertRaises(ValueError):
            # Intentionally expecting ValueError for invalid df
            clean_fitness_data(self.df_invalid.copy())

    def test_load_csv_missing(self):
        """This should pass: missing file raises FileNotFoundError"""
        with self.assertRaises(FileNotFoundError):
            load_csv("nonexistent_file_should_fail.csv")

    def test_missing_columns_fail(self):
        """This test intentionally fails: missing columns should raise error"""
        # This will cause a failure because sleep_hours and heart_rate
        # are missing and expected to raise via ValueError
        self.assertRaises(ValueError, clean_fitness_data, self.df_missing)

    def test_store_db(self):
        """This should pass: storing valid df to DB should not fail"""
        try:
            store_to_db(self.df_valid.copy())
        except Exception as e:
            self.fail(f"store_to_db failed unexpectedly: {e}")


# --- Run tests ---
if __name__ == "__main__":
    unittest.main(argv=[''], exit=False)
