import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def calculate_tfidf_scores(df):
    df = df.copy()

    df["resume_cleaned"] = df["resume_cleaned"].fillna("").astype(str)
    df["job_description_cleaned"] = df["job_description_cleaned"].fillna("").astype(str)

    corpus = pd.concat(
        [df["resume_cleaned"], df["job_description_cleaned"]],
        ignore_index=True
    )

    vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
    tfidf_matrix = vectorizer.fit_transform(corpus)

    resume_vectors = tfidf_matrix[:len(df)]
    job_vectors = tfidf_matrix[len(df):]

    scores = []

    for i in range(len(df)):
        score = cosine_similarity(resume_vectors[i], job_vectors[i])[0][0]
        scores.append(round(score * 100, 2))

    df["tfidf_match_score"] = scores

    return df