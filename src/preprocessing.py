import os
import re
import pandas as pd


DATASETS_PATH = "datasets"
CLEANED_PATH = "data_cleaned"

os.makedirs(CLEANED_PATH, exist_ok=True)


def clean_column_names(df):
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
        .str.replace("/", "_", regex=False)
    )
    return df


def clean_text(text):
    if pd.isna(text):
        return ""

    text = str(text).lower()
    text = re.sub(r"http\S+|www\S+", "", text)
    text = re.sub(r"<.*?>", "", text)
    text = re.sub(r"[^a-zA-Z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text


def handle_missing_values(df):
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].fillna(df[col].median())
        else:
            df[col] = df[col].fillna("")
            df[col] = df[col].astype(str).str.strip()

    return df


def clean_general_dataset(df):
    df = clean_column_names(df)
    df = df.drop_duplicates()
    df = handle_missing_values(df)
    return df


def clean_recruitment_pipeline(df):
    df = clean_general_dataset(df)

    text_columns = [
        "name",
        "role",
        "transcript",
        "resume",
        "reason_for_decision",
        "job_description"
    ]

    for col in text_columns:
        if col in df.columns:
            df[col + "_cleaned"] = df[col].apply(clean_text)

    if "decision" in df.columns:
        df["decision"] = (
            df["decision"]
            .astype(str)
            .str.strip()
            .str.lower()
        )

        print("\nUnique Decision Values:")
        print(df["decision"].value_counts())

        decision_mapping = {
            "select": 1,
            "selected": 1,
            "accept": 1,
            "accepted": 1,
            "hire": 1,
            "hired": 1,
            "yes": 1,
            "reject": 0,
            "rejected": 0,
            "not selected": 0,
            "no": 0
        }

        df["decision_encoded"] = df["decision"].map(decision_mapping)

        unmapped = df[df["decision_encoded"].isna()]["decision"].unique()

        if len(unmapped) > 0:
            print("\nWARNING: Unmapped decision labels found:")
            print(unmapped)

    if "resume_cleaned" in df.columns:
        df["resume_length"] = df["resume_cleaned"].apply(lambda x: len(x.split()))

    if "job_description_cleaned" in df.columns:
        df["job_description_length"] = df["job_description_cleaned"].apply(lambda x: len(x.split()))

    if "transcript_cleaned" in df.columns:
        df["transcript_length"] = df["transcript_cleaned"].apply(lambda x: len(x.split()))

    if "resume_cleaned" in df.columns and "job_description_cleaned" in df.columns:
        df["combined_text"] = (
            df["resume_cleaned"] + " " +
            df["job_description_cleaned"]
        )

    if (
        "resume_cleaned" in df.columns
        and "transcript_cleaned" in df.columns
        and "job_description_cleaned" in df.columns
    ):
        df["combined_full_text"] = (
            df["resume_cleaned"] + " " +
            df["transcript_cleaned"] + " " +
            df["job_description_cleaned"]
        )

    return df


def find_csv_file(folder_path):
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if file.lower().endswith(".csv"):
                return os.path.join(root, file)
    return None


def clean_all_datasets():
    dataset_folders = sorted(os.listdir(DATASETS_PATH))
    dataset_number = 1

    for folder in dataset_folders:
        folder_path = os.path.join(DATASETS_PATH, folder)

        if not os.path.isdir(folder_path):
            continue

        csv_file = find_csv_file(folder_path)

        if csv_file is None:
            print(f"\nNo CSV found in: {folder}")
            continue

        print(f"\nReading Dataset {dataset_number}: {folder}")
        print(f"File: {csv_file}")

        df = pd.read_csv(csv_file)
        print(f"Original shape: {df.shape}")

        if "06_ai_recruitment_pipeline" in folder.lower():
            cleaned_df = clean_recruitment_pipeline(df)
        else:
            cleaned_df = clean_general_dataset(df)

        output_file = f"dataset{dataset_number}_cleaned.csv"
        output_path = os.path.join(CLEANED_PATH, output_file)

        cleaned_df.to_csv(output_path, index=False)

        print(f"Cleaned shape: {cleaned_df.shape}")
        print(f"Saved: {output_path}")

        dataset_number += 1

    print("\nPhase 3 completed successfully.")


if __name__ == "__main__":
    clean_all_datasets()