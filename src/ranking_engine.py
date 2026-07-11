def create_final_ranking(df):
    df = df.copy()

    df["average_match_score"] = (
        df["tfidf_match_score"] + df["semantic_match_score"]
    ) / 2

    df["average_match_score"] = df["average_match_score"].round(2)

    df["tfidf_component"] = df["tfidf_match_score"] * 0.25
    df["semantic_component"] = df["semantic_match_score"] * 0.40
    df["skill_component"] = df["skill_match_score"] * 0.20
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
        df["skill_component"] +
        df["decision_component"] +
        df["resume_length_component"] +
        df["job_description_component"]
    ).round(2)

    df["final_candidate_rank"] = df["final_candidate_score"].rank(
        ascending=False,
        method="dense"
    ).astype(int)

    final_cols = [
        "id",
        "name",
        "role",
        "decision",
        "decision_encoded",
        "tfidf_match_score",
        "semantic_match_score",
        "skill_match_score",
        "average_match_score",
        "resume_skill_count",
        "job_skill_count",
        "matched_skill_count",
        "missing_skill_count",
        "resume_length",
        "job_description_length",
        "final_candidate_score",
        "final_candidate_rank"
    ]

    available_cols = [col for col in final_cols if col in df.columns]

    return df[available_cols].sort_values(
        by="final_candidate_rank",
        ascending=True
    )