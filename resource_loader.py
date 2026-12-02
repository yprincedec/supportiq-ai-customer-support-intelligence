
import json
import joblib
import faiss
import pandas as pd

from functools import lru_cache
from sentence_transformers import SentenceTransformer
from backend.settings import (
    SEMANTIC_MODEL_PATH,
    BASELINE_MODEL_PATH,
    FAISS_INDEX_PATH,
    KNOWLEDGE_BASE_PATH,
    MODEL_CONFIG_PATH,
    EMBEDDING_MODEL
)

@lru_cache(maxsize=1)
def load_resources():

    with open(MODEL_CONFIG_PATH, encoding="utf-8") as file:
        model_config = json.load(file)

    semantic_classifier = joblib.load(SEMANTIC_MODEL_PATH)
    baseline_classifier = joblib.load(BASELINE_MODEL_PATH)

    embedding_model = SentenceTransformer(
        EMBEDDING_MODEL,
        device="cpu"
    )

    faiss_index = faiss.read_index(str(FAISS_INDEX_PATH))

    knowledge_base = pd.read_csv(KNOWLEDGE_BASE_PATH)

    if faiss_index.ntotal != len(knowledge_base):
        raise ValueError("FAISS index and knowledge base size mismatch.")

    if faiss_index.d != embedding_model.get_embedding_dimension():
        raise ValueError("Embedding dimension mismatch.")

    if semantic_classifier.n_features_in_ != faiss_index.d:
        raise ValueError("Classifier feature dimension mismatch.")

    return {
        "semantic_classifier": semantic_classifier,
        "baseline_classifier": baseline_classifier,
        "embedding_model": embedding_model,
        "faiss_index": faiss_index,
        "knowledge_base": knowledge_base,
        "model_config": model_config
    }
