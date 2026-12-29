import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

print("Loaded database URL exists:", DATABASE_URL is not None)
print(
    "Loaded database port:",
    DATABASE_URL.split(":")[3].split("/")[0]
    if DATABASE_URL and ":" in DATABASE_URL
    else "Unknown"
)

def get_db_connection():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is missing from .env")

    return psycopg.connect(DATABASE_URL)