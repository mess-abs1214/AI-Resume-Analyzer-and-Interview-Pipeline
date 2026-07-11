import sys
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from src.recommendation.candidate_recommendation_engine import recommend_candidates


print("Enter job description. Press Enter twice to finish:\n")

lines = []

while True:
    line = input()
    if line == "":
        break
    lines.append(line)

job_description = " ".join(lines)

if not job_description.strip():
    job_description = """
    We are hiring a Data Scientist with experience in Python, SQL, machine learning,
    data visualization, pandas, numpy, scikit-learn, Power BI, and strong communication skills.
    """

candidates_df = pd.read_csv("data_cleaned/clean_resumes.csv")

top_candidates = recommend_candidates(
    job_description=job_description,
    candidates_df=candidates_df,
    top_n=20
)

print("\nTop Recommended Candidates")
print("=" * 60)

for index, row in top_candidates.head(10).iterrows():
    print("\nRank:", row.get("candidate_rank", "N/A"))
    print("Final Score:", row.get("final_candidate_match_score", 0), "%")
    print("TF-IDF Score:", row.get("tfidf_score", 0))
    print("Semantic Score:", row.get("semantic_score", 0))
    print("Skill Score:", row.get("skill_score", 0))
    print("Matched Skills:", row.get("matched_skills", []))
    print("Missing Skills:", row.get("missing_skills", []))
    print("Resume Preview:", str(row.get("resume_text", ""))[:250])
    print("-" * 60)

top_candidates.to_csv("outputs/top_candidates_for_job.csv", index=False)

print("\nSaved: outputs/top_candidates_for_job.csv")