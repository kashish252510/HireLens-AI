from app.services.adzuna_service import fetch_and_store_jobs

if __name__ == "__main__":
    print("Starting job sync...")
    fetch_and_store_jobs()
