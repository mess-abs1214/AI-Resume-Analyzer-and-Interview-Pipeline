from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_CLEANED_DIR = BASE_DIR / "data_cleaned"
OUTPUTS_DIR = BASE_DIR / "outputs"
EMBEDDINGS_DIR = BASE_DIR / "embeddings"
LOGS_DIR = BASE_DIR / "logs"

RECRUITMENT_FILE = DATA_CLEANED_DIR / "clean_recruitment_pipeline.csv"

TFIDF_OUTPUT = OUTPUTS_DIR / "tfidf_scores.csv"
SEMANTIC_OUTPUT = OUTPUTS_DIR / "semantic_scores.csv"
SKILLS_OUTPUT = OUTPUTS_DIR / "candidate_skills.csv"
FINAL_RANKING_OUTPUT = OUTPUTS_DIR / "final_candidate_ranking_modular.csv"

SEMANTIC_MODEL_NAME = "all-MiniLM-L6-v2"