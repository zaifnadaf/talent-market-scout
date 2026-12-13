import os
from dotenv import load_dotenv

load_dotenv()

# LLM configuration
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GEMINI_MODEL = "gemini-3.5-flash-lite"

# Job API configuration
ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID")
ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY")
ADZUNA_COUNTRY = os.getenv("ADZUNA_COUNTRY", "in")

# Search configuration
TARGET_POSTINGS = 50
MAX_SEARCH_RETRIES = 2
BATCH_SIZE = 50
