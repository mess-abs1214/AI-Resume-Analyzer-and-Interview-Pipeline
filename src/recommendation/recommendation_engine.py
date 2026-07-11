import os
import pickle
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer, util

from config.config import SEMANTIC_MODEL_NAME, EMBEDDINGS_DIR
from src.features.skill_extractor import extract_skills


JOB_EMBEDDING_CACHE = EMBEDDINGS_DIR / "job_recommendation_embeddings.pkl"


def prepare_job_text(row):
    parts = []

    for col in ["job_title", "job_description", "title", "skills", "responsibilities", "keywords"]:
        if col in row.index:
            parts.append(str(row[col]))

    return " ".join(parts)


def calculate_tfidf_recommendation_score(resume_text, job_texts):
    corpus = [resume_text] + job_texts

    vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
    vectors = vectorizer.fit_transform(corpus)

    resume_vector = vectors[0]
    job_vectors = vectors[1:]

    scores = cosine_similarity(resume_vector, job_vectors)[0]

    return [round(score * 100, 2) for score in scores]


def calculate_semantic_recommendation_score(resume_text, job_texts):
    model = SentenceTransformer(SEMANTIC_MODEL_NAME)

    resume_embedding = model.encode(
        resume_text,
        convert_to_tensor=True
    )

    if JOB_EMBEDDING_CACHE.exists():
        with open(JOB_EMBEDDING_CACHE, "rb") as file:
            job_embeddings = pickle.load(file)
        print("Loaded cached job embeddings.")
    else:
        print("Creating job embeddings for recommendation...")
        job_embeddings = model.encode(
            job_texts,
            convert_to_tensor=True,
            show_progress_bar=True
        )

        EMBEDDINGS_DIR.mkdir(parents=True, exist_ok=True)

        with open(JOB_EMBEDDING_CACHE, "wb") as file:
            pickle.dump(job_embeddings, file)

        print("Saved job embeddings cache.")

    scores = util.cos_sim(resume_embedding, job_embeddings)[0]

    return [round(float(score) * 100, 2) for score in scores]


def recommend_jobs(parsed_resume, jobs_df, top_n=10, method="hybrid"):
    jobs_df = jobs_df.copy()

    resume_text = parsed_resume.get("raw_text", "")
    resume_skills = set(parsed_resume.get("skills", []))

    if "job_description" not in jobs_df.columns:
        raise ValueError("jobs_df must contain job_description column.")

    jobs_df["job_text"] = jobs_df.apply(prepare_job_text, axis=1)
    jobs_df["job_text"] = jobs_df["job_text"].fillna("").astype(str)

    job_texts = jobs_df["job_text"].tolist()

    if method == "tfidf":
        jobs_df["job_match_score"] = calculate_tfidf_recommendation_score(
            resume_text,
            job_texts
        )

    elif method == "semantic":
        jobs_df["job_match_score"] = calculate_semantic_recommendation_score(
            resume_text,
            job_texts
        )

    elif method == "hybrid":
        tfidf_scores = calculate_tfidf_recommendation_score(resume_text, job_texts)
        semantic_scores = calculate_semantic_recommendation_score(resume_text, job_texts)

        jobs_df["tfidf_score"] = tfidf_scores
        jobs_df["semantic_score"] = semantic_scores

        jobs_df["job_match_score"] = (
            jobs_df["tfidf_score"] * 0.40 +
            jobs_df["semantic_score"] * 0.60
        ).round(2)

    else:
        raise ValueError("Invalid method. Use: tfidf, semantic, or hybrid.")

    jobs_df["required_skills"] = jobs_df["job_text"].apply(extract_skills)

    jobs_df["matched_skills"] = jobs_df["required_skills"].apply(
        lambda skills: list(set(skills) & resume_skills)
    )

    jobs_df["missing_skills"] = jobs_df["required_skills"].apply(
        lambda skills: list(set(skills) - resume_skills)
    )

    jobs_df["matched_skill_count"] = jobs_df["matched_skills"].apply(len)
    jobs_df["missing_skill_count"] = jobs_df["missing_skills"].apply(len)

    final_cols = [
        "job_title",
        "job_description",
        "tfidf_score",
        "semantic_score",
        "job_match_score",
        "required_skills",
        "matched_skills",
        "missing_skills",
        "matched_skill_count",
        "missing_skill_count"
    ]

    available_cols = [col for col in final_cols if col in jobs_df.columns]

    return jobs_df[available_cols].sort_values(
        by="job_match_score",
        ascending=False
    ).head(top_n)