import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from src.parsers.resume_parser import parse_resume_metadata


file_path = input("Enter resume file path: ")

result = parse_resume_metadata(file_path)

print("\nParsed Resume:")
print("Name:", result["name"])
print("Email:", result["email"])
print("Phone:", result["phone"])
print("LinkedIn:", result["linkedin"])
print("GitHub:", result["github"])
print("Skills:", result["skills"])
print("Education:", result["education"])
print("Years Experience:", result["years_experience"])
print("Certifications:", result["certifications"])
print("Projects:", result["project_keywords"])
print("Languages:", result["languages"])
print("Word Count:", result["word_count"])

print("\nText Preview:")
print(result["raw_text"][:700])