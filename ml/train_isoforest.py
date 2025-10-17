import json, os, gzip, joblib
import pandas as pd
from sklearn.ensemble import IsolationForest
from utils.feature_extract import extract_features

DATA = os.getenv("DATA_FILE","../data/cloudtrail_samples.jsonl.gz")
OUT = os.getenv("OUT_FILE","./artifacts/isoforest.joblib")

def load_events(path):
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line: continue
            try:
                yield json.loads(line)
            except Exception:
                continue

def df_from_events(events):
    rows = [extract_features(e) for e in events]
    return pd.DataFrame(rows)

def encode_df(df):
    cat_cols = ["eventName","eventSource","awsRegion","userIdentity_type"]
    bool_cols = ["isError","isConsoleLogin"]
    df = pd.get_dummies(df, columns=cat_cols, dummy_na=True)
    for c in bool_cols:
        df[c] = df[c].astype(int)
    return df.fillna(0)

if __name__ == "__main__":
    events = list(load_events(DATA))
    if not events:
        raise SystemExit("No events found in data file.")
    df = df_from_events(events)
    X = encode_df(df)
    model = IsolationForest(n_estimators=200, contamination=0.02, random_state=42)
    model.fit(X)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    joblib.dump({"model": model, "columns": list(X.columns)}, OUT)
    print(f"Saved model to {OUT} with {X.shape[1]} features.")
