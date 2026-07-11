from src.parsers.resume_parser import parse_resume_metadata
from src.features.skill_extractor import extract_skills
from src.interview.interview_generator import generate_interview_questions


def create_interview_pipeline(resume_path, job_description="", difficulty="medium"):
    parsed_resume = parse_resume_metadata(resume_path)

    resume_skills = set(parsed_resume.get("skills", []))
    job_skills = set(extract_skills(job_description))

    missing_skills = list(job_skills - resume_skills)

    questions = generate_interview_questions(
        parsed_resume=parsed_resume,
        job_description=job_description,
        missing_skills=missing_skills,
        difficulty=difficulty
    )

    return {
        "candidate_name": parsed_resume.get("name", ""),
        "candidate_email": parsed_resume.get("email", ""),
        "resume_skills": list(resume_skills),
        "job_skills": list(job_skills),
        "missing_skills": missing_skills,
        "questions": questions
    }