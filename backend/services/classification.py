
import numpy as np

from backend.settings import CLASSIFICATION_THRESHOLD
from backend.services.resource_loader import load_resources


def intelligent_classification(query: str):

    query = " ".join(query.lower().split())

    if len(query) < 3 or len(query) > 2000:
        raise ValueError("Query must contain 3 to 2000 characters.")

    resources = load_resources()

    embedding = resources["embedding_model"].encode(
        [query],
        normalize_embeddings=True
    )

    classifier = resources["semantic_classifier"]

    probabilities = classifier.predict_proba(embedding)[0]

    ranked_indices = np.argsort(probabilities)[::-1][:3]

    best_index = ranked_indices[0]

    predicted_category = str(classifier.classes_[best_index])
    confidence = float(probabilities[best_index])

    alternatives = [
        {
            "category": str(classifier.classes_[index]),
            "confidence": round(float(probabilities[index]), 4)
        }
        for index in ranked_indices
    ]

    classification_status = (
        "CATEGORY_SUGGESTED"
        if confidence >= CLASSIFICATION_THRESHOLD
        else "MANUAL_REVIEW_REQUIRED"
    )

    return {
        "predicted_category": predicted_category,
        "confidence_score": round(confidence, 4),
        "classification_status": classification_status,
        "alternative_categories": alternatives,
        "model": "Sentence Transformer + Logistic Regression",
        "human_review_required": True
    }
