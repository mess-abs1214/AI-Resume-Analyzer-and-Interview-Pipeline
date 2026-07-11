LANGUAGE_KEYWORDS = [
    "english", "urdu", "hindi", "arabic", "chinese",
    "french", "german", "spanish"
]


def extract_languages(text):
    text = str(text).lower()
    return list(set([lang for lang in LANGUAGE_KEYWORDS if lang in text]))