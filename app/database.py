import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")

client = MongoClient(MONGODB_URI, tls=True, tlsAllowInvalidCertificates=True)
db = client["hirelens_db"]
jobs_collection = db["jobs"]
