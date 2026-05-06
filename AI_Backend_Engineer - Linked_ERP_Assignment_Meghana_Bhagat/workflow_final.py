import pandas as pd
import numpy as np
import sqlite3
import random
import time
# -------------------------------# DB Setup# -------------------------------
conn = sqlite3.connect("workflow.db")
cursor = conn.cursor()
cursor.execute("""CREATE TABLE IF NOT EXISTS workflows (workflow_id TEXT PRIMARY KEY,state TEXT,file_path TEXT)""")
cursor.execute("PRAGMA table_info(workflows)")
print(cursor.fetchall())
conn.commit()

# -------------------------------# DB Helpers# -------------------------------
def save_state(workflow_id, state, file_path):
    cursor.execute("""INSERT OR REPLACE INTO workflows (workflow_id, state, file_path) VALUES (?, ?, ?) """, (workflow_id, state, file_path))
    conn.commit()
def load_state(workflow_id):
    cursor.execute(""" SELECT state, file_path FROM workflows WHERE workflow_id = ? """, (workflow_id,))
    row = cursor.fetchone()
    if row:
        return row[0], row[1]
    return None, None
# -------------------------------# Failure Simulation# -------------------------------
def maybe_fail():
    if random.random() < 0.3:
        raise Exception("Random failure occurred")
# -------------------------------# Step 1: Ingestion# -------------------------------
def ingestion(file_path):
    print(" Ingestion started")
    df = pd.read_csv(file_path)
    print(" Ingestion completed | Rows:", len(df))
    return df
# -------------------------------# Step 2: Matching# -------------------------------
def matching(df):
    print(" Matching started")
    expected = ((df["Invoice Total"] - df["Invoice applied amount"]) * df["Invoice exchange rate"]- (df["Payment Total"] - df["Payment applied amount"]) * df["Payment exchange rate"] - (df["Credit Total"] - df["Credit applied amount"]) * df["Credit exchange rate"] + (df["Adjustment Total"] - df["Adjustment applied amount"]) * df["Adjustment exchange rate"] )
    df["Expected Balance"] = np.round(expected, 2)
    print(" Matching completed")
    return df
# -------------------------------# Step 3: Validation# -------------------------------
def validation(df):
    print(" Validation started")
    df["Delta"] = np.round(df["Customer Balance"] - df["Expected Balance"], 2) 
    df["Abs Delta"] = df["Delta"].abs()
    TOL = 0.05
    df["mismatch"] = df["Abs Delta"] > TOL
    def likely_cause(row):
        inv = (row["Invoice Total"] - row["Invoice applied amount"]) * row["Invoice exchange rate"]
        pay = (row["Payment Total"] - row["Payment applied amount"]) * row["Payment exchange rate"]
        cred = (row["Credit Total"] - row["Credit applied amount"]) * row["Credit exchange rate"]
        adj = (row["Adjustment Total"] - row["Adjustment applied amount"]) * row["Adjustment exchange rate"]
        comps = { "Invoice": inv, "Payments": -pay,"Credits": -cred,"Adjustments": adj}
        driver = max(comps.items(), key=lambda kv: abs(kv[1]))[0]
        return f"Check {driver}/exchange rate/rounding"
    bad = df[df["mismatch"]].copy()
    bad["Likely Cause"] = bad.apply(likely_cause, axis=1)
    print(f" Mismatches found: {len(bad)}")
    return df, bad
# -------------------------------# Step 4: Decision# ------------------------------
def decision(bad_df):
    print(" Decision stage")
    bad_df.to_csv("./output/mismatches.csv", index=False)
    print(" mismatches.csv saved")
# -------------------------------# Workflow Runner# -------------------------------
def run_workflow(file_path, workflow_id):
    state, saved_file = load_state(workflow_id)
    # Idempotency check    
    if state == "COMPLETED":
        print(" Already processed")
        return
    try:
        # Step 1        
        if state is None:
            df = ingestion(file_path)
            save_state(workflow_id, "INGESTION_DONE", file_path)
            maybe_fail()
            # Step 2        
        elif state == "INGESTION_DONE":
            df = ingestion(saved_file)
            df = matching(df)
            save_state(workflow_id, "MATCHING_DONE", saved_file)
            maybe_fail()
            # Step 3        
        elif state == "MATCHING_DONE":
            df = ingestion(saved_file)
            df = matching(df)
            df, bad = validation(df)
            save_state(workflow_id, "VALIDATION_DONE", saved_file)
            maybe_fail()
            # Step 4        
        elif state == "VALIDATION_DONE":
            df = ingestion(saved_file)
            df = matching(df)
            df, bad = validation(df)
            decision(bad)
            save_state(workflow_id, "COMPLETED", saved_file)
            print(" Workflow completed!")
    except Exception as e:
        print(" Failed at:", state, "| Error:", e)
# -------------------------------# Main# -------------------------------
