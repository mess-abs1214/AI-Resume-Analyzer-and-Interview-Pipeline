CERTIFICATION_KEYWORDS = [
    "certified", "certification", "certificate",
    "aws certified", "azure certified", "google cloud certified",
    "pmp", "scrum", "cisco", "ccna", "ccnp",
    "ibm data science", "coursera", "udemy",
    "tensorflow developer", "microsoft certified"
]


def extract_certifications(text):
    text = str(text).lower()
    return list(set([cert for cert in CERTIFICATION_KEYWORDS if cert in text]))