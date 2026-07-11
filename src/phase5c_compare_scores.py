import os
import pandas as pd


OUTPUT_PATH = "outputs"


def load_files():
    tfidf_path = os.path.join(OUTPUT_PATH, "candidate_ranking_scores.csv")
    semantic_path = os.path.join(OUTPUT_PATH, "semantic_candidate_ranking_scores.csv")

    tfidf_df = pd.read_csv(tfidf_path)
    semantic_df = pd.read_csv(semantic_path)

    print("Loaded TF-IDF scores:", tfidf_df.shape)
    print("Loaded Semantic scores:", semantic_df.shape)

    return tfidf_df, semantic_df


def compare_scores(tfidf_df, semantic_df):
    tfidf_cols = [
        "id",
        "name",
        "role",
        "decision",
        "decision_encoded",
        "tfidf_match_score"
    ]

    semantic_cols = [
        "id",
        "semantic_match_score"
    ]

    tfidf_df = tfidf_df[tfidf_cols]
    semantic_df = semantic_df[semantic_cols]

    final_df = pd.merge(
        tfidf_df,
        semantic_df,
        on="id",
        how="inner"
    )

    final_df["average_match_score"] = (
        final_df["tfidf_match_score"] + final_df["semantic_match_score"]
    ) / 2

    final_df["average_match_score"] = final_df["average_match_score"].round(2)

    final_df["tfidf_rank"] = final_df["tfidf_match_score"].rank(
        ascending=False,
        method="dense"
    ).astype(int)

    final_df["semantic_rank"] = final_df["semantic_match_score"].rank(
        ascending=False,
        method="dense"
    ).astype(int)

    final_df["final_rank"] = final_df["average_match_score"].rank(
        ascending=False,
        method="dense"
    ).astype(int)

    final_df = final_df.sort_values(
        by="final_rank",
        ascending=True
    )

    return final_df


def main():
    tfidf_df, semantic_df = load_files()

    final_df = compare_scores(tfidf_df, semantic_df)

    output_file = os.path.join(OUTPUT_PATH, "final_matching_comparison.csv")
    final_df.to_csv(output_file, index=False)

    print(f"\nSaved: {output_file}")
    print("\nTop 10 Candidates:")
    print(final_df.head(10))

    print("\nPhase 5C completed successfully.")


if __name__ == "__main__":
    main()