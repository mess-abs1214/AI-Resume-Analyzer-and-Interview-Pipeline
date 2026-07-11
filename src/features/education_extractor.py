import re


EDUCATION_KEYWORDS = [
    "bs", "bsc", "bachelor", "bachelors", "master", "masters", "msc",
    "ms", "phd", "doctorate", "computer science", "software engineering",
    "data science", "information technology", "artificial intelligence",
    "machine learning", "business administration"
]


def extract_education(text):
    text = str(text).lower()
    found = []

    for keyword in EDUCATION_KEYWORDS:
        if keyword in text:
            found.append(keyword)

    degree_patterns = re.findall(
        r"(bachelor|master|bs|ms|bsc|msc|phd)[a-z\s]*",
        text
    )

    found.extend(degree_patterns)
    return list(set(found))