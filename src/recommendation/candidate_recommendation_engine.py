import pickle
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer, util

from config.config import SEMANTIC_MODEL_NAME, EMBEDDINGS_DIR
from src.features.skill_extractor import extract_skills


CANDIDATE_EMBEDDING_CACHE = EMBEDDINGS_DIR / "candidate_resume_embeddings.pkl"


def prepare_candidate_text(row):
    parts = []

    for col in ["resume_text", "resume_cleaned", "raw_text", "skills", "education"]:
        if col in row.index:
            parts.append(str(row[col]))

    return " ".join(parts)


def calculate_tfidf_candidate_scores(job_description, candidate_texts):
    corpus = [job_description] + candidate_texts

    vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
    vectors = vectorizer.fit_transform(corpus)

    job_vector = vectors[0]
    candidate_vectors = vectors[1:]

    scores = cosine_similarity(job_vector, candidate_vectors)[0]

    return [round(score * 100, 2) for score in scores]


def calculate_semantic_candidate_scores(job_description, candidate_texts):
    model = SentenceTransformer(SEMANTIC_MODEL_NAME)

    job_embedding = model.encode(
        job_description,
        convert_to_tensor=True
    )

    if CANDIDATE_EMBEDDING_CACHE.exists():
        with open(CANDIDATE_EMBEDDING_CACHE, "rb") as file:
            candidate_embeddings = pickle.load(file)

        print("Loaded cached candidate embeddings.")

    else:
        print("Creating candidate resume embeddings...")
        candidate_embeddings = model.encode(
            candidate_texts,
            convert_to_tensor=True,
            show_progress_bar=True
        )

        EMBEDDINGS_DIR.mkdir(parents=True, exist_ok=True)

        with open(CANDIDATE_EMBEDDING_CACHE, "wb") as file:
            pickle.dump(candidate_embeddings, file)

        print("Saved candidate embeddings cache.")

    scores = util.cos_sim(job_embedding, candidate_embeddings)[0]

    return [round(float(score) * 100, 2) for score in scores]


def calculate_skill_score(job_description, candidate_text):
    job_skills = set(extract_skills(job_description))
    candidate_skills = set(extract_skills(candidate_text))

    if len(job_skills) == 0:
        return 0, [], []

    matched_skills = list(job_skills & candidate_skills)
    missing_skills = list(job_skills - candidate_skills)

    score = round((len(matched_skills) / len(job_skills)) * 100, 2)

    return score, matched_skills, missing_skills


def recommend_candidates(job_description, candidates_df, top_n=20):
    candidates_df = candidates_df.copy()

    candidates_df["candidate_text"] = candidates_df.apply(
        prepare_candidate_text,
        axis=1
    )

    candidates_df["candidate_text"] = candidates_df["candidate_text"].fillna("").astype(str)

    candidate_texts = candidates_df["candidate_text"].tolist()

    tfidf_scores = calculate_tfidf_candidate_scores(
        job_description,
        candidate_texts
    )

    semantic_scores = calculate_semantic_candidate_scores(
        job_description,
        candidate_texts
    )

    skill_results = candidates_df["candidate_text"].apply(
        lambda text: calculate_skill_score(job_description, text)
    )

    candidates_df["tfidf_score"] = tfidf_scores
    candidates_df["semantic_score"] = semantic_scores
    candidates_df["skill_score"] = skill_results.apply(lambda x: x[0])
    candidates_df["matched_skills"] = skill_results.apply(lambda x: x[1])
    candidates_df["missing_skills"] = skill_results.apply(lambda x: x[2])

    candidates_df["final_candidate_match_score"] = (
        candidates_df["tfidf_score"] * 0.30 +
        candidates_df["semantic_score"] * 0.50 +
        candidates_df["skill_score"] * 0.20
    ).round(2)

    candidates_df["candidate_rank"] = candidates_df["final_candidate_match_score"].rank(
        ascending=False,
        method="dense"
    ).astype(int)

    final_cols = [
        "source_dataset",
        "resume_text",
        "tfidf_score",
        "semantic_score",
        "skill_score",
        "final_candidate_match_score",
        "candidate_rank",
        "matched_skills",
        "missing_skills"
    ]

    available_cols = [col for col in final_cols if col in candidates_df.columns]

    return candidates_df[available_cols].sort_values(
        by="candidate_rank",
        ascending=True
    ).head(top_n)