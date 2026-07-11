from src.features.education_extractor import extract_education
from src.features.experience_extractor import (
    extract_years_experience,
    extract_experience_keywords
)
from src.features.certification_extractor import extract_certifications
from src.features.project_extractor import extract_project_keywords
from src.features.language_extractor import extract_languages
from src.features.skill_extractor import extract_skills


def extract_resume_features(text):
    return {
        "skills": extract_skills(text),
        "education": extract_education(text),
        "years_experience": extract_years_experience(text),
        "experience_keywords": extract_experience_keywords(text),
        "certifications": extract_certifications(text),
        "project_keywords": extract_project_keywords(text),
        "languages": extract_languages(text),
        "word_count": len(str(text).split())
    }