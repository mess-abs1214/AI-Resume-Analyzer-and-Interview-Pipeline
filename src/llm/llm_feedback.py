from src.llm.groq_client import generate_groq_response


def generate_ai_resume_feedback(parsed_resume):
    prompt = f"""
You are an expert ATS resume reviewer.

Analyze this parsed resume and give professional feedback.

Candidate Name: {parsed_resume.get("name")}
Email Found: {bool(parsed_resume.get("email"))}
Phone Found: {bool(parsed_resume.get("phone"))}
LinkedIn Found: {bool(parsed_resume.get("linkedin"))}
GitHub Found: {bool(parsed_resume.get("github"))}
Skills: {parsed_resume.get("skills")}
Education: {parsed_resume.get("education")}
Certifications: {parsed_resume.get("certifications")}
Projects: {parsed_resume.get("project_keywords")}
Word Count: {parsed_resume.get("word_count")}

Give output in this format:

1. Overall Summary
2. Strengths
3. Weaknesses
4. ATS Improvement Suggestions
5. Skills to Add
6. Final Recommendation

Keep it clear and practical.
"""

    return generate_groq_response(prompt)