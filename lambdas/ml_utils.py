import pandas as pd
from ml.utils.feature_extract import extract_features as _extract

def extract_features(raw): 
    return _extract(raw)

def encode_df(df, columns):
    cat_cols = ["eventName","eventSource","awsRegion","userIdentity_type"]
    bool_cols = ["isError","isConsoleLogin"]
    df = pd.get_dummies(df, columns=cat_cols, dummy_na=True)
    for c in bool_cols:
        df[c] = df[c].astype(int)
    for c in columns:
        if c not in df.columns:
            df[c] = 0
    return df[columns].fillna(0)
