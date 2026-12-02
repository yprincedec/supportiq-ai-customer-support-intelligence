
from backend.services.resource_loader import load_resources
from backend.settings import RETRIEVAL_THRESHOLD


def search_knowledge(query, top_k=5):
    resources = load_resources()
    embedding_model = resources["embedding_model"]
    faiss_index = resources["faiss_index"]
    knowledge_base = resources["knowledge_base"]

    query_embedding = embedding_model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    ).astype("float32")

    scores, indices = faiss_index.search(query_embedding, top_k)

    results = knowledge_base.iloc[indices[0]].copy()
    results["similarity_score"] = scores[0]

    return results


def build_rag_context(query, top_k=3):

    results = search_knowledge(query, top_k=top_k)

    context = ""

    for i, row in enumerate(results.itertuples(), 1):
        context += f"""
Reference {i}:
Category: {row.category}
Intent: {row.intent}
Customer Query: {row.instruction}
Suggested Response: {row.response}
Similarity: {row.similarity_score:.4f}
"""

    return context, results



def safe_knowledge_retrieval(query, top_k=5, threshold=RETRIEVAL_THRESHOLD):

    results = search_knowledge(query, top_k=top_k)

    top_score = float(results["similarity_score"].iloc[0])

    if top_score < threshold:
        return {
            "status": "NO_RELEVANT_KNOWLEDGE",
            "top_score": top_score,
            "results": None
        }

    return {
        "status": "KNOWLEDGE_FOUND",
        "top_score": top_score,
        "results": results
    }

