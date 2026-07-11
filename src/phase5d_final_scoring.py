import os
import pandas as pd


OUTPUT_PATH = "outputs"


def load_data():
    comparison_path = os.path.join(OUTPUT_PATH, "final_matching_comparison.csv")
    tfidf_path = os.path.join(OUTPUT_PATH, "candidate_ranking_scores.csv")

    comparison_df = pd.read_csv(comparison_path)
    tfidf_df = pd.read_csv(tfidf_path)

    print("Loaded final comparison:", comparison_df.shape)
    print("Loaded candidate ranking:", tfidf_df.shape)

    return comparison_df, tfidf_df


def create_final_score(comparison_df, tfidf_df):
    extra_cols = [
        "id",
        "resume_length",
        "job_description_length"
    ]

    extra_df = tfidf_df[extra_cols].copy()

    df = pd.merge(
        comparison_df,
        extra_df,
        on="id",
        how="left"
    )

    df["tfidf_component"] = df["tfidf_match_score"] * 0.35
    df["semantic_component"] = df["semantic_match_score"] * 0.50
    df["decision_component"] = df["decision_encoded"] * 10

    df["resume_length_component"] = df["resume_length"].apply(
        lambda x: 5 if x >= 80 else 2
    )

    df["job_description_component"] = df["job_description_length"].apply(
        lambda x: 5 if x >= 50 else 2
    )

    df["final_candidate_score"] = (
        df["tfidf_component"] +
        df["semantic_component"] +
        df["decision_component"] +
        df["resume_length_component"] +
        df["job_description_component"]
    ).round(2)

    df["final_candidate_rank"] = df["final_candidate_score"].rank(
        ascending=False,
        method="dense"
    ).astype(int)

    df = df.sort_values(
        by="final_candidate_rank",
        ascending=True
    )

    final_cols = [
        "id",
        "name",
        "role",
        "decision",
        "decision_encoded",
        "tfidf_match_score",
        "semantic_match_score",
        "average_match_score",
        "resume_length",
        "job_description_length",
        "final_candidate_score",
        "final_candidate_rank"
    ]

    return df[final_cols]


def main():
    comparison_df, tfidf_df = load_data()

    final_df = create_final_score(comparison_df, tfidf_df)

    output_file = os.path.join(OUTPUT_PATH, "final_candidate_ranking.csv")
    final_df.to_csv(output_file, index=False)

    print(f"\nSaved: {output_file}")

    print("\nTop 10 Final Candidates:")
    print(final_df.head(10))

    print("\nPhase 5D completed successfully.")


if __name__ == "__main__":
    main()