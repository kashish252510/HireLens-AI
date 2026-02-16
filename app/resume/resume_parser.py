import PyPDF2
import spacy

nlp = spacy.load("en_core_web_sm")

def extract_text_from_pdf(file):
    reader = PyPDF2.PdfReader(file)
    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    return text

def extract_skills(text):
    doc = nlp(text.lower())

    # Basic skill keywords (we improve later)
    skill_keywords = [
    "python", "java", "c++", "fastapi", "django",
    "mongodb", "sql", "machine learning",
    "data structures", "algorithms", "react",
    "aws", "docker", "selenium",
    "manual testing", "automation testing",
    "qa", "testing", "jira", "api",
    "rest api", "git", "linux"
]


    found_skills = []

    for skill in skill_keywords:
        if skill in text.lower():
            found_skills.append(skill)

    return list(set(found_skills))
def extract_skills_from_text(text):
    skill_keywords = [
    "python", "java", "c++", "fastapi", "django",
    "mongodb", "sql", "machine learning",
    "data structures", "algorithms", "react",
    "aws", "docker", "selenium",
    "manual testing", "automation testing",
    "qa", "testing", "jira", "api",
    "rest api", "git", "linux"
]


    found_skills = []

    for skill in skill_keywords:
        if skill in text.lower():
            found_skills.append(skill)

    return list(set(found_skills))
def calculate_match(resume_skills, job_skills):

    resume_set = set(resume_skills)
    job_set = set(job_skills)

    matched = resume_set.intersection(job_set)
    missing = job_set - resume_set

    if len(resume_set) + len(job_set) == 0:
        score = 0
    else:
        score = (2 * len(matched)) / (len(resume_set) + len(job_set)) * 100

    return {
        "match_score": round(score, 2),
        "matched_skills": list(matched),
        "missing_skills": list(missing)
    }


