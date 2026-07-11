from src.llm.groq_client import generate_groq_response

def generate_ai_interview_questions(parsed_resume, job_description, difficulty="medium"):
    prompt = f"""
You are a technical interviewer.

Generate interview questions for this candidate.

Candidate Skills:
{parsed_resume.get("skills")}

Candidate Projects:
{parsed_resume.get("project_keywords")}

Education:
{parsed_resume.get("education")}

Job Description:
{job_description}

Difficulty:
{difficulty}

Create:
1. 5 Technical Questions
2. 5 Behavioral Questions
3. 5 Project-Based Questions
4. 5 Skill-Gap Questions
5. 3 Follow-Up Questions

Make questions specific to the resume and job description.
"""

    return generate_groq_response(prompt)