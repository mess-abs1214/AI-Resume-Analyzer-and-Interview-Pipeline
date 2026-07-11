from sentence_transformers import SentenceTransformer, util
from config.config import SEMANTIC_MODEL_NAME


def calculate_semantic_scores(df):
    df = df.copy()

    df["resume_cleaned"] = df["resume_cleaned"].fillna("").astype(str)
    df["job_description_cleaned"] = df["job_description_cleaned"].fillna("").astype(str)

    model = SentenceTransformer(SEMANTIC_MODEL_NAME)

    print("Creating resume embeddings...")
    resume_embeddings = model.encode(
        df["resume_cleaned"].tolist(),
        convert_to_tensor=True,
        show_progress_bar=True
    )

    print("Creating job description embeddings...")
    job_embeddings = model.encode(
        df["job_description_cleaned"].tolist(),
        convert_to_tensor=True,
        show_progress_bar=True
    )

    scores = []

    for i in range(len(df)):
        score = util.cos_sim(resume_embeddings[i], job_embeddings[i]).item()
        scores.append(round(score * 100, 2))

    df["semantic_match_score"] = scores

    return df