import os
from dotenv import load_dotenv
load_dotenv()

GEMINI_API_KEY    = os.getenv("GEMINI_API_KEY")
SERPAPI_KEY       = os.getenv("SERPAPI_KEY")
GEMINI_MODEL      = "models/gemini-1.5-flash"
GEMINI_MODEL_PRO  = "models/gemini-1.5-pro"

FIRESTORE_PROJECT_ID = os.getenv("FIRESTORE_PROJECT_ID")

MAX_COMPETITORS      = 10
SCRAPE_TIMEOUT       = 15
TOP_K_CHANGES        = 5
