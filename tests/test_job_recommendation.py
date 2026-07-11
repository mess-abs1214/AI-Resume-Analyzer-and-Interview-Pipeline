import sys
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from src.parsers.resume_parser import parse_resume_metadata
from src.recommendation.recommendation_engine import recommend_jobs


resume_path = input("Enter resume file path: ")

parsed_resume = parse_resume_metadata(resume_path)

jobs_df = pd.read_csv("data_cleaned/clean_jobs.csv")

recommended_jobs = recommend_jobs(
    parsed_resume=parsed_resume,
    jobs_df=jobs_df,
    top_n=10,
    method="hybrid"
)

print("\nTop Hybrid Recommended Jobs")
print("=" * 60)

for index, row in recommended_jobs.iterrows():
    print("\nJob Title:", row.get("job_title", "N/A"))
    print("TF-IDF Score:", row.get("tfidf_score", "N/A"))
    print("Semantic Score:", row.get("semantic_score", "N/A"))
    print("Final Match Score:", row.get("job_match_score", 0), "%")
    print("Matched Skills:", row.get("matched_skills", []))
    print("Missing Skills:", row.get("missing_skills", []))
    print("-" * 60)

recommended_jobs.to_csv("outputs/hybrid_recommended_jobs_for_resume.csv", index=False)

print("\nSaved: outputs/hybrid_recommended_jobs_for_resume.csv")