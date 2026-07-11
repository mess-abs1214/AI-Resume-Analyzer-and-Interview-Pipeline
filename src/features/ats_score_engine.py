def calculate_ats_score(parsed_resume):
    score = 0

    if parsed_resume.get("email"):
        score += 10
    if parsed_resume.get("phone"):
        score += 10
    if parsed_resume.get("linkedin"):
        score += 10
    if parsed_resume.get("github"):
        score += 5

    skills_count = len(parsed_resume.get("skills", []))
    if skills_count >= 10:
        score += 20
    elif skills_count >= 5:
        score += 12
    else:
        score += 5

    if parsed_resume.get("education"):
        score += 15

    if parsed_resume.get("certifications"):
        score += 10

    if parsed_resume.get("project_keywords"):
        score += 10

    word_count = parsed_resume.get("word_count", 0)
    if 350 <= word_count <= 800:
        score += 10
    elif word_count > 250:
        score += 5

    return min(score, 100)


def ats_breakdown(parsed_resume):
    return {
        "contact_info": bool(parsed_resume.get("email") and parsed_resume.get("phone")),
        "linkedin": bool(parsed_resume.get("linkedin")),
        "github": bool(parsed_resume.get("github")),
        "skills_count": len(parsed_resume.get("skills", [])),
        "education_found": bool(parsed_resume.get("education")),
        "certifications_found": bool(parsed_resume.get("certifications")),
        "projects_found": bool(parsed_resume.get("project_keywords")),
        "word_count": parsed_resume.get("word_count", 0),
        "ats_score": calculate_ats_score(parsed_resume)
    }