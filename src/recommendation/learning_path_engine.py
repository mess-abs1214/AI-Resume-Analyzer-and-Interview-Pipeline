LEARNING_RESOURCES = {
    "python": "Practice Python basics, OOP, pandas, and real projects.",
    "sql": "Learn SELECT, JOINs, GROUP BY, subqueries, and database projects.",
    "machine learning": "Learn supervised learning, model evaluation, and scikit-learn.",
    "deep learning": "Learn neural networks, TensorFlow/PyTorch, and CNN/RNN basics.",
    "tensorflow": "Build image/text classification projects using TensorFlow.",
    "pytorch": "Practice tensors, neural networks, and transfer learning in PyTorch.",
    "aws": "Learn EC2, S3, Lambda, and deployment basics.",
    "docker": "Learn containers, Dockerfile, images, and deployment workflow.",
    "power bi": "Build dashboards using DAX, Power Query, and data modeling.",
    "statistics": "Learn probability, hypothesis testing, regression, and distributions.",
    "git": "Learn commits, branches, merge, pull requests, and GitHub workflow.",
    "github": "Upload projects, write README files, and showcase portfolio work."
}


def generate_learning_path(missing_skills):
    path = []

    for skill in missing_skills:
        skill_lower = str(skill).lower()

        path.append({
            "skill": skill,
            "recommendation": LEARNING_RESOURCES.get(
                skill_lower,
                f"Build a small project using {skill} and add it to your resume."
            )
        })

    return path