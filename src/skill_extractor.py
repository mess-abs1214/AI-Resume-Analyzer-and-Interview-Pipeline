import re
import pandas as pd


SKILL_KEYWORDS = [
    "python", "java", "c++", "c#", "javascript", "typescript",
    "sql", "mysql", "postgresql", "mongodb",
    "html", "css", "react", "angular", "node.js", "django", "flask",
    "machine learning", "deep learning", "nlp", "computer vision",
    "tensorflow", "keras", "pytorch", "scikit-learn",
    "pandas", "numpy", "matplotlib", "seaborn",
    "power bi", "tableau", "excel",
    "aws", "azure", "google cloud", "docker", "kubernetes",
    "git", "github", "api", "rest api",
    "data analysis", "data visualization", "statistics",
    "communication", "leadership", "teamwork", "problem solving"
]


def extract_skills(text):
    if pd.isna(text):
        return []

    text = str(text).lower()
    found_skills = []

    for skill in SKILL_KEYWORDS:
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, text):
            found_skills.append(skill)

    return list(set(found_skills))


def add_skill_features(df):
    df = df.copy()

    df["resume_cleaned"] = df["resume_cleaned"].fillna("").astype(str)
    df["job_description_cleaned"] = df["job_description_cleaned"].fillna("").astype(str)

    df["resume_skills"] = df["resume_cleaned"].apply(extract_skills)
    df["job_required_skills"] = df["job_description_cleaned"].apply(extract_skills)

    df["matched_skills"] = df.apply(
        lambda row: list(set(row["resume_skills"]) & set(row["job_required_skills"])),
        axis=1
    )

    df["missing_skills"] = df.apply(
        lambda row: list(set(row["job_required_skills"]) - set(row["resume_skills"])),
        axis=1
    )

    df["resume_skill_count"] = df["resume_skills"].apply(len)
    df["job_skill_count"] = df["job_required_skills"].apply(len)
    df["matched_skill_count"] = df["matched_skills"].apply(len)
    df["missing_skill_count"] = df["missing_skills"].apply(len)

    df["skill_match_score"] = df.apply(
        lambda row: round(
            (row["matched_skill_count"] / row["job_skill_count"]) * 100, 2
        ) if row["job_skill_count"] > 0 else 0,
        axis=1
    )

    return df