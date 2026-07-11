def extract_project_keywords(text):
    text = str(text).lower()

    keywords = [
        "project", "projects", "built", "developed", "created",
        "implemented", "designed", "deployed", "dashboard",
        "recommendation system", "chatbot", "classification",
        "prediction", "detection", "automation", "api"
    ]

    return list(set([word for word in keywords if word in text]))