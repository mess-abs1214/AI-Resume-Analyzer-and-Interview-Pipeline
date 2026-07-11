import os
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


CLEANED_PATH = "data_cleaned"
OUTPUT_PATH = "outputs"

os.makedirs(OUTPUT_PATH, exist_ok=True)


def load_data():
    pairs_path = os.path.join(CLEANED_PATH, "clean_resume_job_pairs.csv")
    recruitment_path = os.path.join(CLEANED_PATH, "clean_recruitment_pipeline.csv")

    pairs_df = pd.read_csv(pairs_path)
    recruitment_df = pd.read_csv(recruitment_path)

    print("Loaded clean_resume_job_pairs:", pairs_df.shape)
    print("Loaded clean_recruitment_pipeline:", recruitment_df.shape)

    return pairs_df, recruitment_df


def calculate_pair_similarity(df):
    df = df.copy()

    df["resume_text"] = df["resume_text"].fillna("").astype(str)
    df["job_description"] = df["job_description"].fillna("").astype(str)

    combined_corpus = pd.concat(
        [df["resume_text"], df["job_description"]],
        ignore_index=True
    )

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=5000
    )

    tfidf_matrix = vectorizer.fit_transform(combined_corpus)

    resume_vectors = tfidf_matrix[:len(df)]
    job_vectors = tfidf_matrix[len(df):]

    similarity_scores = []

    for i in range(len(df)):
        score = cosine_similarity(resume_vectors[i], job_vectors[i])[0][0]
        similarity_scores.append(round(score * 100, 2))

    df["match_score"] = similarity_scores

    return df


def create_top_candidate_ranking(recruitment_df):
    df = recruitment_df.copy()

    df["resume_cleaned"] = df["resume_cleaned"].fillna("").astype(str)
    df["job_description_cleaned"] = df["job_description_cleaned"].fillna("").astype(str)

    corpus = pd.concat(
        [df["resume_cleaned"], df["job_description_cleaned"]],
        ignore_index=True
    )

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=5000
    )

    tfidf_matrix = vectorizer.fit_transform(corpus)

    resume_vectors = tfidf_matrix[:len(df)]
    job_vectors = tfidf_matrix[len(df):]

    scores = []

    for i in range(len(df)):
        score = cosine_similarity(resume_vectors[i], job_vectors[i])[0][0]
        scores.append(round(score * 100, 2))

    df["tfidf_match_score"] = scores

    ranking_cols = [
        "id",
        "name",
        "role",
        "decision",
        "decision_encoded",
        "resume_length",
        "job_description_length",
        "tfidf_match_score"
    ]

    available_cols = [col for col in ranking_cols if col in df.columns]

    ranked_df = df[available_cols].sort_values(
        by="tfidf_match_score",
        ascending=False
    )

    return ranked_df


def create_top_jobs_for_resume(pairs_df, resume_index=0, top_n=10):
    df = pairs_df.copy()

    df["resume_text"] = df["resume_text"].fillna("").astype(str)
    df["job_description"] = df["job_description"].fillna("").astype(str)

    if resume_index >= len(df):
        print("Invalid resume index.")
        return None

    selected_resume = df.loc[resume_index, "resume_text"]

    all_text = [selected_resume] + df["job_description"].tolist()

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=5000
    )

    tfidf_matrix = vectorizer.fit_transform(all_text)

    resume_vector = tfidf_matrix[0]
    job_vectors = tfidf_matrix[1:]

    scores = cosine_similarity(resume_vector, job_vectors)[0]

    jobs_df = df[["source_dataset", "job_description"]].copy()
    jobs_df["match_score"] = [round(score * 100, 2) for score in scores]

    jobs_df = jobs_df.sort_values(
        by="match_score",
        ascending=False
    ).head(top_n)

    return jobs_df


def main():
    pairs_df, recruitment_df = load_data()

    print("\nCalculating resume-job pair similarity...")
    pairs_scored = calculate_pair_similarity(pairs_df)
    pairs_output = os.path.join(OUTPUT_PATH, "resume_job_pair_scores.csv")
    pairs_scored.to_csv(pairs_output, index=False)
    print(f"Saved: {pairs_output}")

    print("\nCreating candidate ranking...")
    ranked_candidates = create_top_candidate_ranking(recruitment_df)
    ranking_output = os.path.join(OUTPUT_PATH, "candidate_ranking_scores.csv")
    ranked_candidates.to_csv(ranking_output, index=False)
    print(f"Saved: {ranking_output}")

    print("\nCreating top jobs for sample resume...")
    top_jobs = create_top_jobs_for_resume(pairs_df, resume_index=0, top_n=10)

    if top_jobs is not None:
        top_jobs_output = os.path.join(OUTPUT_PATH, "top_jobs_for_sample_resume.csv")
        top_jobs.to_csv(top_jobs_output, index=False)
        print(f"Saved: {top_jobs_output}")

    print("\nPhase 5 completed successfully.")


if __name__ == "__main__":
    main()