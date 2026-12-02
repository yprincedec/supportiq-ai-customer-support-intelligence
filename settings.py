
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")

ARTIFACTS_DIR = BASE_DIR / "artifacts"
MODELS_DIR = ARTIFACTS_DIR / "models"
KNOWLEDGE_DIR = ARTIFACTS_DIR / "knowledge"

DB_PATH = BASE_DIR / "database" / "supportiq.db"

MODEL_CONFIG_PATH = BASE_DIR / "config" / "model_config.json"

SEMANTIC_MODEL_PATH = MODELS_DIR / "semantic_classifier.joblib"
BASELINE_MODEL_PATH = MODELS_DIR / "tfidf_sgd_classifier.joblib"

FAISS_INDEX_PATH = KNOWLEDGE_DIR / "faiss_index.index"
KNOWLEDGE_BASE_PATH = KNOWLEDGE_DIR / "knowledge_base.csv"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

CLASSIFICATION_THRESHOLD = 0.70
RETRIEVAL_THRESHOLD = 0.50

API_HOST = "127.0.0.1"
API_PORT = 8000
