import os
import pandas as pd
from sentence_transformers import SentenceTransformer, util


CLEANED_PATH = "data_cleaned"
OUTPUT_PATH = "outputs"

os.makedirs(OUTPUT_PATH, exist_ok=True)


def load_data():
    path = os.path.join(CLEANED_PATH, "clean_recruitment_pipeline.csv")
    df = pd.read_csv(path)

    print("Loaded clean_recruitment_pipeline:", df.shape)
    return df


def semantic_matching(df):
    df = df.copy()

    df["resume_cleaned"] = df["resume_cleaned"].fillna("").astype(str)
    df["job_description_cleaned"] = df["job_description_cleaned"].fillna("").astype(str)

    model = SentenceTransformer("all-MiniLM-L6-v2")

    print("\nCreating resume embeddings...")
    resume_embeddings = model.encode(
        df["resume_cleaned"].tolist(),
        convert_to_tensor=True,
        show_progress_bar=True
    )

    print("\nCreating job description embeddings...")
    job_embeddings = model.encode(
        df["job_description_cleaned"].tolist(),
        convert_to_tensor=True,
        show_progress_bar=True
    )

    print("\nCalculating semantic similarity scores...")

    scores = []

    for i in range(len(df)):
        score = util.cos_sim(resume_embeddings[i], job_embeddings[i]).item()
        scores.append(round(score * 100, 2))

    df["semantic_match_score"] = scores

    output_cols = [
        "id",
        "name",
        "role",
        "decision",
        "decision_encoded",
        "resume_length",
        "job_description_length",
        "semantic_match_score"
    ]

    available_cols = [col for col in output_cols if col in df.columns]

    ranked_df = df[available_cols].sort_values(
        by="semantic_match_score",
        ascending=False
    )

    return ranked_df


def main():
    df = load_data()

    ranked_df = semantic_matching(df)

    output_file = os.path.join(OUTPUT_PATH, "semantic_candidate_ranking_scores.csv")
    ranked_df.to_csv(output_file, index=False)

    print(f"\nSaved: {output_file}")
    print("\nPhase 5B completed successfully.")


if __name__ == "__main__":
    main()