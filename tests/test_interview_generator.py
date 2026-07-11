import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from src.interview.interview_pipeline import create_interview_pipeline


resume_path = input("Enter resume file path: ")

print("\nEnter job description. Press Enter twice to finish:\n")

lines = []
while True:
    line = input()
    if line == "":
        break
    lines.append(line)

job_description = " ".join(lines)

if not job_description.strip():
    job_description = """
    We are hiring a Data Scientist with Python, SQL, machine learning,
    statistics, TensorFlow, PyTorch, AWS, Docker, and communication skills.
    """

result = create_interview_pipeline(
    resume_path=resume_path,
    job_description=job_description,
    difficulty="medium"
)

print("\nInterview Pipeline Result")
print("=" * 60)

print("Candidate:", result["candidate_name"])
print("Email:", result["candidate_email"])
print("Resume Skills:", result["resume_skills"])
print("Job Skills:", result["job_skills"])
print("Missing Skills:", result["missing_skills"])

print("\nTechnical Questions:")
for q in result["questions"]["technical_questions"]:
    print("-", q)

print("\nBehavioral Questions:")
for q in result["questions"]["behavioral_questions"]:
    print("-", q)

print("\nGap-Based Questions:")
for q in result["questions"]["gap_based_questions"]:
    print("-", q)