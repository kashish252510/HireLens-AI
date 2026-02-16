import requests
import os
from dotenv import load_dotenv
from app.database import jobs_collection

load_dotenv()

APP_ID = os.getenv("ADZUNA_APP_ID")
APP_KEY = os.getenv("ADZUNA_APP_KEY")

def fetch_and_store_jobs(pages=3):

    api_job_ids = set()

    for page in range(1, pages + 1):
        print(f"\nFetching page {page}...")

        url = f"https://api.adzuna.com/v1/api/jobs/in/search/{page}"

        params = {
            "app_id": APP_ID,
            "app_key": APP_KEY,
            "results_per_page": 10,
            "what": "software intern"
        }

        response = requests.get(url, params=params)

        if response.status_code == 200:
            data = response.json()

            for job in data.get("results", []):
                job_id = job.get("id")
                api_job_ids.add(job_id)

                job_data = {
                    "job_id": job_id,
                    "title": job.get("title"),
                    "company": job.get("company", {}).get("display_name"),
                    "location": job.get("location", {}).get("display_name"),
                    "description": job.get("description"),
                    "created": job.get("created"),
                    "redirect_url": job.get("redirect_url"),
                    "status": "open"
                }

                existing_job = jobs_collection.find_one({"job_id": job_id})

                if not existing_job:
                    jobs_collection.insert_one(job_data)
                    print(f"Inserted: {job_data['title']}")
                else:
                    # If job was closed earlier, reopen it
                    jobs_collection.update_one(
                        {"job_id": job_id},
                        {"$set": {"status": "open"}}
                    )
                    print(f"Updated/Open: {job_data['title']}")

        else:
            print("Error:", response.status_code)

    # 🔥 MARK CLOSED JOBS
    print("\nChecking for closed jobs...")

    db_job_ids = set(job["job_id"] for job in jobs_collection.find({}, {"job_id": 1}))

    jobs_to_close = db_job_ids - api_job_ids

    if jobs_to_close:
        jobs_collection.update_many(
            {"job_id": {"$in": list(jobs_to_close)}},
            {"$set": {"status": "closed"}}
        )
        print(f"Marked {len(jobs_to_close)} jobs as closed")
    else:
        print("No jobs to close")

    print("\nJob sync completed successfully ✅")
