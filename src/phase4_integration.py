import os
import pandas as pd


CLEANED_PATH = "data_cleaned"
OUTPUT_PATH = "data_cleaned"


def load_dataset(file_name):
    path = os.path.join(CLEANED_PATH, file_name)

    if not os.path.exists(path):
        print(f"Missing file: {file_name}")
        return None

    df = pd.read_csv(path)
    print(f"Loaded {file_name}: {df.shape}")
    return df


def validate_dataset(df, name):
    print(f"\n===== {name} =====")
    print("Shape:", df.shape)
    print("Duplicates:", df.duplicated().sum())
    print("Missing values:")
    print(df.isnull().sum())


def save_file(df, file_name):
    path = os.path.join(OUTPUT_PATH, file_name)
    df.to_csv(path, index=False)
    print(f"Saved: {path}")


def create_clean_resumes(datasets):
    resume_frames = []

    possible_resume_cols = [
        "resume",
        "resume_cleaned",
        "resume_text",
        "cleaned_resume",
        "text",
        "skills",
        "experience"
    ]

    for name, df in datasets.items():
        if df is None:
            continue

        for col in possible_resume_cols:
            if col in df.columns:
                temp = pd.DataFrame()
                temp["source_dataset"] = name
                temp["resume_text"] = df[col].astype(str)
                resume_frames.append(temp)
                break

    if resume_frames:
        final_df = pd.concat(resume_frames, ignore_index=True)
        final_df = final_df.drop_duplicates()
        save_file(final_df, "clean_resumes.csv")


def create_clean_jobs(datasets):
    job_frames = []

    possible_job_cols = [
        "job_description",
        "job_description_cleaned",
        "description",
        "job_desc",
        "requirements"
    ]

    possible_title_cols = [
        "job_title",
        "title",
        "role",
        "position"
    ]

    for name, df in datasets.items():
        if df is None:
            continue

        job_col = None
        title_col = None

        for col in possible_job_cols:
            if col in df.columns:
                job_col = col
                break

        for col in possible_title_cols:
            if col in df.columns:
                title_col = col
                break

        if job_col:
            temp = pd.DataFrame()
            temp["source_dataset"] = name
            temp["job_description"] = df[job_col].astype(str)

            if title_col:
                temp["job_title"] = df[title_col].astype(str)
            else:
                temp["job_title"] = ""

            job_frames.append(temp)

    if job_frames:
        final_df = pd.concat(job_frames, ignore_index=True)
        final_df = final_df.drop_duplicates()
        save_file(final_df, "clean_jobs.csv")


def create_clean_resume_job_pairs(datasets):
    pair_frames = []

    resume_cols = ["resume", "resume_cleaned", "resume_text", "cleaned_resume"]
    job_cols = ["job_description", "job_description_cleaned", "description", "job_desc"]
    label_cols = ["decision_encoded", "decision", "match_score", "label", "matched"]

    for name, df in datasets.items():
        if df is None:
            continue

        resume_col = next((col for col in resume_cols if col in df.columns), None)
        job_col = next((col for col in job_cols if col in df.columns), None)
        label_col = next((col for col in label_cols if col in df.columns), None)

        if resume_col and job_col:
            temp = pd.DataFrame()
            temp["source_dataset"] = name
            temp["resume_text"] = df[resume_col].astype(str)
            temp["job_description"] = df[job_col].astype(str)

            if label_col:
                temp["label"] = df[label_col]
            else:
                temp["label"] = ""

            pair_frames.append(temp)

    if pair_frames:
        final_df = pd.concat(pair_frames, ignore_index=True)
        final_df = final_df.drop_duplicates()
        save_file(final_df, "clean_resume_job_pairs.csv")


def create_clean_recruitment_pipeline(df):
    if df is None:
        return

    selected_cols = []

    useful_cols = [
        "id",
        "name",
        "role",
        "resume_cleaned",
        "transcript_cleaned",
        "job_description_cleaned",
        "decision",
        "decision_encoded",
        "reason_for_decision_cleaned",
        "resume_length",
        "transcript_length",
        "job_description_length",
        "combined_text",
        "combined_full_text"
    ]

    for col in useful_cols:
        if col in df.columns:
            selected_cols.append(col)

    final_df = df[selected_cols].copy()
    save_file(final_df, "clean_recruitment_pipeline.csv")


def main():
    files = {
        "dataset1": "dataset1_cleaned.csv",
        "dataset2": "dataset2_cleaned.csv",
        "dataset3": "dataset3_cleaned.csv",
        "dataset4": "dataset4_cleaned.csv",
        "dataset5": "dataset5_cleaned.csv",
        "dataset6": "dataset6_cleaned.csv",
    }

    datasets = {}

    for name, file in files.items():
        datasets[name] = load_dataset(file)

    for name, df in datasets.items():
        if df is not None:
            validate_dataset(df, name)

    create_clean_resumes(datasets)
    create_clean_jobs(datasets)
    create_clean_resume_job_pairs(datasets)
    create_clean_recruitment_pipeline(datasets["dataset6"])

    print("\nPhase 4 completed successfully.")


if __name__ == "__main__":
    main()