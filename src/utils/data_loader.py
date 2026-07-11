import pandas as pd


def load_csv(path):
    df = pd.read_csv(path)
    print(f"Loaded: {path} | Shape: {df.shape}")
    return df


def save_csv(df, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    print(f"Saved: {path}")