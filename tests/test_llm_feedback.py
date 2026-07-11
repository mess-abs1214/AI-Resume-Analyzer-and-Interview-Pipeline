import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from src.parsers.resume_parser import parse_resume_metadata
from src.llm.llm_feedback import generate_ai_resume_feedback


resume_path = input("Enter resume path: ")

parsed_resume = parse_resume_metadata(resume_path)

feedback = generate_ai_resume_feedback(parsed_resume)

print("\nAI Resume Feedback")
print("=" * 60)
print(feedback)