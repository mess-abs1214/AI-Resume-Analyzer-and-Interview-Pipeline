def generate_technical_questions(skills, difficulty="medium"):
    questions = []

    for skill in skills[:8]:
        if difficulty == "easy":
            questions.append(f"What is {skill} and where have you used it?")
        elif difficulty == "medium":
            questions.append(f"Explain a project where you used {skill}. What challenges did you face?")
        else:
            questions.append(f"How would you design a production-level system using {skill}?")

    return questions


def generate_behavioral_questions():
    return [
        "Tell me about yourself.",
        "Describe a difficult project you worked on.",
        "How do you handle tight deadlines?",
        "Tell me about a time you worked in a team.",
        "Why should we hire you?"
    ]


def generate_gap_questions(missing_skills):
    questions = []

    for skill in missing_skills[:6]:
        questions.append(
            f"This role requires {skill}. How would you learn or apply it if selected?"
        )

    return questions


def generate_interview_questions(parsed_resume, job_description="", missing_skills=None, difficulty="medium"):
    if missing_skills is None:
        missing_skills = []

    skills = parsed_resume.get("skills", [])

    return {
        "technical_questions": generate_technical_questions(skills, difficulty),
        "behavioral_questions": generate_behavioral_questions(),
        "gap_based_questions": generate_gap_questions(missing_skills)
    }