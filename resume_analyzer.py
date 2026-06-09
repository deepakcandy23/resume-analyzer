import fitz

skills = [
    "python",
    "java",
    "sql",
    "html",
    "css",
    "javascript",
    "flask",
    "django",
    "react",
    "node",
    "mongodb",
    "mysql",
    "git",
    "github",
    "aws"
]

def extract_text(pdf_path):

    doc = fitz.open(pdf_path)

    text = ""

    for page in doc:
        text += page.get_text()

    return text


def calculate_ats(text):

    text = text.lower()

    found_skills = []
    missing_skills = []

    for skill in skills:

        if skill in text:
            found_skills.append(skill)
        else:
            missing_skills.append(skill)

    score = int(
        (len(found_skills) / len(skills)) * 100
    )

    return score, found_skills, missing_skills