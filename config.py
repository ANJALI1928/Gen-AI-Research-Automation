"""Public configuration; all credentials must be supplied locally."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
BASE_DIR = Path(__file__).resolve().parent
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY")
JINA_API_KEY = os.getenv("JINA_API_KEY")
USE_OPENAI = os.getenv("USE_OPENAI", "false").lower() == "true"
DEDUPLICATION_INDEX_PATH = str(BASE_DIR / "instance" / "faiss_hnsw.index")
encoding_name = "cl100k_base"
max_input_token = 128000
