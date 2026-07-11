import os
import pandas as pd


def load_csv(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")

    df = pd.read_csv(path)
    print(f"Loaded {path}: {df.shape}")
    return df


def save_csv(df, path):
    folder = os.path.dirname(path)
    os.makedirs(folder, exist_ok=True)

    df.to_csv(path, index=False)
    print(f"Saved: {path}")


def load_matching_data():
    recruitment_df = load_csv("data_cleaned/clean_recruitment_pipeline.csv")
    comparison_df = load_csv("outputs/final_matching_comparison.csv")

    return recruitment_df, comparison_df