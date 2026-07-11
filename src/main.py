import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from config.config import (
    RECRUITMENT_FILE,
    TFIDF_OUTPUT,
    SEMANTIC_OUTPUT,
    SKILLS_OUTPUT,
    FINAL_RANKING_OUTPUT
)

from src.utils.data_loader import load_csv, save_csv
from src.utils.helpers import print_section
from src.features.skill_extractor import add_skill_features
from src.matching.tfidf_matcher import calculate_tfidf_scores
from src.matching.semantic_matcher import calculate_semantic_scores
from src.ranking.ranking_engine import create_final_ranking


def main():
    print_section("Loading Data")
    df = load_csv(RECRUITMENT_FILE)

    print_section("Skill Extraction")
    if SKILLS_OUTPUT.exists():
        df = load_csv(SKILLS_OUTPUT)
        print("Loaded cached skill features.")
    else:
        df = add_skill_features(df)
        save_csv(df, SKILLS_OUTPUT)

    print_section("TF-IDF Matching")
    if TFIDF_OUTPUT.exists():
        tfidf_df = load_csv(TFIDF_OUTPUT)
        df["tfidf_match_score"] = tfidf_df["tfidf_match_score"]
        print("Loaded cached TF-IDF scores.")
    else:
        df = calculate_tfidf_scores(df)
        save_csv(df[["id", "tfidf_match_score"]], TFIDF_OUTPUT)

    print_section("Semantic Matching")
    if SEMANTIC_OUTPUT.exists():
        semantic_df = load_csv(SEMANTIC_OUTPUT)
        df["semantic_match_score"] = semantic_df["semantic_match_score"]
        print("Loaded cached semantic scores.")
    else:
        df = calculate_semantic_scores(df)
        save_csv(df[["id", "semantic_match_score"]], SEMANTIC_OUTPUT)

    print_section("Final Ranking")
    final_df = create_final_ranking(df)
    save_csv(final_df, FINAL_RANKING_OUTPUT)

    print_section("Top 10 Candidates")
    print(final_df.head(10))

    print("\nModular backend pipeline completed successfully.")


if __name__ == "__main__":
    main()