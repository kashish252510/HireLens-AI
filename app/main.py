from fastapi import FastAPI, UploadFile, File, HTTPException
from app.database import jobs_collection
from app.resume.resume_parser import (
    extract_text_from_pdf,
    extract_skills,
    extract_skills_from_text,
    calculate_match
)
from app.resume.semantic_matcher import compute_semantic_similarity

app = FastAPI()


@app.get("/")
def root():
    return {"message": "HireLens Job Aggregator API Running 🚀"}


# ---------------------------------------------
# Analyze Resume for Single Job
# ---------------------------------------------
@app.post("/analyze-resume-for-job/{job_id}")
async def analyze_resume_for_job(job_id: str, file: UploadFile = File(...)):

    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files allowed")

    job = jobs_collection.find_one({"job_id": job_id})

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    # Extract resume
    text = extract_text_from_pdf(file.file)
    resume_skills = extract_skills(text)

    # Extract job info
    job_description = job.get("description", "")
    job_skills = extract_skills_from_text(job_description)

    # Keyword match
    keyword_result = calculate_match(resume_skills, job_skills)
    keyword_score = float(keyword_result["match_score"])

    # Semantic match
    semantic_score = float(compute_semantic_similarity(text, job_description))

    # Final hybrid score
    final_score = round((keyword_score * 0.6) + (semantic_score * 0.4), 2)

    return {
        "job_title": job.get("title"),
        "company": job.get("company"),
        "resume_skills": resume_skills,
        "job_required_skills": job_skills,
        "keyword_match_analysis": keyword_result,
        "semantic_match_score": semantic_score,
        "final_match_score": final_score,
        "apply_link": job.get("redirect_url")
    }


# ---------------------------------------------
# Rank All Jobs for Resume
# ---------------------------------------------
@app.post("/rank-jobs-for-resume")
async def rank_jobs_for_resume(file: UploadFile = File(...)):

    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files allowed")

    # Extract resume
    text = extract_text_from_pdf(file.file)
    resume_skills = extract_skills(text)

    # Fetch all jobs
    jobs = list(jobs_collection.find({}, {"_id": 0}))
    ranked_jobs = []

    for job in jobs:

        job_description = job.get("description", "")
        job_skills = extract_skills_from_text(job_description)

        # Keyword match
        keyword_result = calculate_match(resume_skills, job_skills)
        keyword_score = float(keyword_result["match_score"])

        # Semantic match
        semantic_score = float(compute_semantic_similarity(text, job_description))

        # Final hybrid score
        final_score = round((keyword_score * 0.6) + (semantic_score * 0.4), 2)

        matched = keyword_result["matched_skills"]
        missing = keyword_result["missing_skills"]

        improvement_text = ""
        if missing:
            improvement_text = f"Improve skills: {', '.join(missing)} to increase match score."

        ranked_jobs.append({
            "job_id": job.get("job_id"),
            "job_title": job.get("title"),
            "company": job.get("company"),
            "final_match_score": final_score,
            "matched_skills": matched,
            "missing_skills": missing,
            "improvement_advice": improvement_text,
            "apply_link": job.get("redirect_url")
        })

    # Sort by highest score
    ranked_jobs = sorted(
        ranked_jobs,
        key=lambda x: x["final_match_score"],
        reverse=True
    )

    return {
        "resume_skills": resume_skills,
        "top_matches": ranked_jobs[:10]
    }
# ---------------------------------------------
# Explore All Jobs (No Resume Required)
# ---------------------------------------------
@app.get("/jobs")
def get_jobs(
    search: str = None,
    page: int = 1,
    limit: int = 20
):

    query = {}

    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"company": {"$regex": search, "$options": "i"}}
        ]

    skip = (page - 1) * limit

    jobs = list(
        jobs_collection.find(
            query,
            {
                "_id": 0,
                "job_id": 1,
                "title": 1,
                "company": 1,
                "redirect_url": 1,
                "description": 1   # ✅ ADD THIS
            }
        )
        .skip(skip)
        .limit(limit)
    )

    total = jobs_collection.count_documents(query)

    return {
        "total_jobs": total,
        "page": page,
        "jobs": jobs
    }

# ---------------------------------------------
# Get Single Job Details
# ---------------------------------------------
@app.get("/jobs/{job_id}")
def get_job_details(job_id: str):

    job = jobs_collection.find_one(
        {"job_id": job_id},
        {"_id": 0}
    )

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return job


