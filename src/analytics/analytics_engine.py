import pandas as pd
from collections import Counter
import ast


def safe_list(value):
    if isinstance(value, list):
        return value
    try:
        return ast.literal_eval(value)
    except Exception:
        return []


def get_resume_score_distribution(df):
    if "final_candidate_score" in df.columns:
        return df["final_candidate_score"].describe()
    return None


def get_top_roles(df, top_n=10):
    if "role" not in df.columns:
        return pd.DataFrame()
    return df["role"].value_counts().head(top_n).reset_index()


def get_decision_distribution(df):
    if "decision" not in df.columns:
        return pd.DataFrame()
    return df["decision"].value_counts().reset_index()


def get_top_missing_skills(df, top_n=15):
    if "missing_skills" not in df.columns:
        return pd.DataFrame()

    all_skills = []

    for item in df["missing_skills"]:
        all_skills.extend(safe_list(item))

    counter = Counter(all_skills)

    return pd.DataFrame(counter.most_common(top_n), columns=["skill", "count"])


def get_top_matched_skills(df, top_n=15):
    if "matched_skills" not in df.columns:
        return pd.DataFrame()

    all_skills = []

    for item in df["matched_skills"]:
        all_skills.extend(safe_list(item))

    counter = Counter(all_skills)

    return pd.DataFrame(counter.most_common(top_n), columns=["skill", "count"])