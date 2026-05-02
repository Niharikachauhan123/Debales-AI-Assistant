import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

SCRAPED_DATA_PATH = "data/debales_pages.json"
CHROMA_DIR = "data/chroma_db"

SEED_URLS = [
    "https://debales.ai/",
    "https://debales.ai/blog",
    "https://debales.ai/integrations",
]

MAX_DISCOVERED_LINKS = 35
RAG_DISTANCE_THRESHOLD = 1.35
