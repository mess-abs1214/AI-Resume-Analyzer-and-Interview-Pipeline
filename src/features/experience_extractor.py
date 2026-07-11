import re


def extract_years_experience(text):
    text = str(text).lower()

    patterns = [
        r"(\d+)\+?\s*years?\s*of\s*experience",
        r"(\d+)\+?\s*years?\s*experience",
        r"experience\s*[:\-]?\s*(\d+)\+?\s*years?"
    ]

    years = []

    for pattern in patterns:
        matches = re.findall(pattern, text)
        years.extend([int(match) for match in matches])

    return max(years) if years else 0


def extract_experience_keywords(text):
    text = str(text).lower()

    keywords = [
        "intern", "internship", "junior", "associate", "senior",
        "manager", "lead", "developer", "engineer", "analyst",
        "scientist", "consultant", "specialist"
    ]

    return list(set([word for word in keywords if word in text]))