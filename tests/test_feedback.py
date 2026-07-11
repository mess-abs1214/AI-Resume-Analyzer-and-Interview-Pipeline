import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from src.parsers.resume_parser import parse_resume_metadata
from src.recommendation.feedback_engine import generate_resume_feedback


file_path = input("Enter resume file path: ")

parsed_resume = parse_resume_metadata(file_path)
feedback = generate_resume_feedback(parsed_resume)

print("\nResume Feedback")
print("=" * 50)

print("Resume Score:", feedback["resume_score"], "/ 100")

print("\nStrengths:")
for item in feedback["strengths"]:
    print("-", item)

print("\nWeaknesses:")
for item in feedback["weaknesses"]:
    print("-", item)

print("\nSuggestions:")
for item in feedback["suggestions"]:
    print("-", item)