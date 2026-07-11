def calculate_resume_score(parsed_resume):
    score = 0

    if parsed_resume.get("email"):
        score += 10

    if parsed_resume.get("phone"):
        score += 10

    if parsed_resume.get("linkedin"):
        score += 10

    if parsed_resume.get("github"):
        score += 5

    if len(parsed_resume.get("skills", [])) >= 8:
        score += 20
    elif len(parsed_resume.get("skills", [])) >= 4:
        score += 12
    else:
        score += 5

    if parsed_resume.get("education"):
        score += 15

    if parsed_resume.get("project_keywords"):
        score += 15

    if parsed_resume.get("certifications"):
        score += 10

    if parsed_resume.get("word_count", 0) >= 350:
        score += 5

    return min(score, 100)


def generate_strengths(parsed_resume):
    strengths = []

    if len(parsed_resume.get("skills", [])) >= 8:
        strengths.append("Strong technical skill set detected.")

    if parsed_resume.get("project_keywords"):
        strengths.append("Project experience is present in the resume.")

    if parsed_resume.get("education"):
        strengths.append("Education background is clearly mentioned.")

    if parsed_resume.get("linkedin"):
        strengths.append("LinkedIn profile is included.")

    if parsed_resume.get("certifications"):
        strengths.append("Certifications are mentioned.")

    return strengths


def generate_weaknesses(parsed_resume):
    weaknesses = []

    if not parsed_resume.get("github"):
        weaknesses.append("GitHub profile is missing.")

    if not parsed_resume.get("certifications"):
        weaknesses.append("Certifications are missing or not clearly mentioned.")

    if len(parsed_resume.get("skills", [])) < 6:
        weaknesses.append("Resume has limited technical skills.")

    if parsed_resume.get("word_count", 0) < 300:
        weaknesses.append("Resume content is too short.")

    if parsed_resume.get("years_experience", 0) == 0:
        weaknesses.append("Years of experience are not clearly detected.")

    return weaknesses


def generate_suggestions(parsed_resume):
    suggestions = []

    missing_common_skills = []

    important_skills = ["python", "sql", "machine learning", "power bi", "excel", "git", "github"]

    resume_skills = parsed_resume.get("skills", [])

    for skill in important_skills:
        if skill not in resume_skills:
            missing_common_skills.append(skill)

    if missing_common_skills:
        suggestions.append(
            "Consider adding or highlighting these skills if you have them: "
            + ", ".join(missing_common_skills)
        )

    if not parsed_resume.get("github"):
        suggestions.append("Add a GitHub profile link to showcase your projects.")

    if not parsed_resume.get("certifications"):
        suggestions.append("Add relevant certifications such as IBM, Google, Microsoft, AWS, or Coursera certificates.")

    if parsed_resume.get("word_count", 0) < 350:
        suggestions.append("Add more measurable achievements, project details, and tools used.")

    suggestions.append("Use quantified impact wherever possible, such as accuracy improved by 18% or processed 50K+ records.")

    return suggestions


def generate_resume_feedback(parsed_resume):
    score = calculate_resume_score(parsed_resume)

    feedback = {
        "resume_score": score,
        "strengths": generate_strengths(parsed_resume),
        "weaknesses": generate_weaknesses(parsed_resume),
        "suggestions": generate_suggestions(parsed_resume)
    }

    return feedback