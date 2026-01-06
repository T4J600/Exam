# activity_3_concurrency_performance_fixed.py
import pandas as pd
import sqlite3
import time
from threading import Thread, Lock

# --- Read from database ---
conn = sqlite3.connect("fitness_tracker.db")
df = pd.read_sql_query("SELECT * FROM fitness_data", conn)
conn.close()

# Ensure timestamp is datetime
df['timestamp'] = pd.to_datetime(df['timestamp'])

# --- Processing function ---
def process_user_data(user_df, user_id):
    avg_steps = user_df["steps"].mean()
    sleep_score = max(0, 100 - abs(user_df["sleep_hours"].mean() - 7.5)*20 - user_df["sleep_hours"].std()*5)
    hr_stats = user_df["heart_rate"].agg(["min","max","mean"])
    time.sleep(0.1)  # simulate heavy processing
    return {
        "user_id": user_id,
        "avg_steps": avg_steps,
        "sleep_score": sleep_score,
        "hr_min": hr_stats["min"],
        "hr_max": hr_stats["max"],
        "hr_avg": hr_stats["mean"]
    }

# --- Sequential processing ---
start_seq = time.time()
results_seq = []
for user_id, user_df in df.groupby("user_id"):
    results_seq.append(process_user_data(user_df, user_id))
end_seq = time.time()
seq_time = end_seq - start_seq
print(f"\nSequential processing time: {seq_time:.3f} seconds")

# --- Concurrent processing ---
results_thread = []
lock = Lock()

def thread_func(user_df, user_id):
    result = process_user_data(user_df, user_id)
    with lock:  # thread-safe append
        results_thread.append(result)

start_thread = time.time()
threads = []
for user_id, user_df in df.groupby("user_id"):
    t = Thread(target=thread_func, args=(user_df, user_id))
    t.start()
    threads.append(t)

for t in threads:
    t.join()
end_thread = time.time()
thread_time = end_thread - start_thread
print(f"Concurrent processing time: {thread_time:.3f} seconds")

# --- Compare results ---
df_seq = pd.DataFrame(results_seq).sort_values("user_id").reset_index(drop=True)
df_thread = pd.DataFrame(results_thread).sort_values("user_id").reset_index(drop=True)

print("\nSequential results:\n", df_seq)
print("\nConcurrent results:\n", df_thread)
print(f"\nPerformance improvement: {seq_time/thread_time:.2f}x faster")
