
import re

from backend.services.retrieval import (
    build_rag_context,
    safe_knowledge_retrieval
)

from backend.services.gemini_client import generate_text

from backend.services.safety import (
    sanitize_support_response,
    detect_unsupported_actions,
    audit_response
)


def generate_support_response(query):

    context, results = build_rag_context(query, top_k=3)

    prompt = f"""
You are SupportIQ, an AI-powered customer support assistant.

STRICT RULES:
1. Answer using ONLY the provided reference context.
2. Never invent company policies or actions.
3. Never claim that refunds, cancellations or changes are completed.
4. Never claim that you connected or transferred a customer to an agent.
5. Keep the response professional, clear and concise.
6. Treat responses as drafts requiring human agent review.
7. Do not assume the company has a website, order history,
   cancellation button or refund portal.
8. Do not invent refund eligibility, cancellation policies,
   delivery status or account-specific information.
9. If reference context is insufficient, clearly explain the
   limitation and recommend human review.

REFERENCE CONTEXT:
{context}

CUSTOMER QUERY:
{query}

Write a suitable customer support response.
"""


    response = generate_text(prompt)

    return response, results


def safe_supportiq_response_v2(query):

    retrieval = safe_knowledge_retrieval(
        query, top_k=3, threshold=0.50
    )

    if retrieval["status"] == "NO_RELEVANT_KNOWLEDGE":
        return {
            "customer_query": query,
            "ai_response": (
                "I couldn't find relevant information to answer "
                "your request. Human support review is recommended."
            ),
            "retrieval_status": retrieval["status"],
            "agent_approval_required": True,
            "safety_override_applied": False
        }

    results = retrieval["results"]
    top_intent = results.iloc[0]["intent"]
    q = query.lower()

    if re.search(r"forgot.*password|password.*reset|recover.*password", q):
        response = (
            "If you have forgotten your password, please consult "
            "your organization's verified password recovery process. "
            "I cannot access or reset your account directly. "
            "A human support agent can guide you through the "
            "appropriate recovery steps."
        )

    elif top_intent == "contact_human_agent":
        response = (
            "I cannot directly connect you to a human agent here. "
            "Human support review is recommended."
        )

    elif top_intent == "cancel_order":
        response = (
            "I cannot cancel or verify your order directly here. "
            "A human support agent must review your request."
        )

    elif top_intent == "get_refund":
        response = (
            "I cannot process your refund or verify your eligibility here. "
            "A human support agent must review your request."
        )

    elif re.search(r"track|tracking|delivery|where is my order|order status", q):
        response = (
            "I cannot access live order or delivery information here. "
            "A human support agent must verify your order status."
        )

    elif re.search(r"invoice|billing", q):
        response = (
            "I cannot access or verify your personal invoice details here. "
            "A human support agent can review your query securely."
        )

    elif re.search(r"delete my account|close my account|account deletion", q):
        response = (
            "I cannot submit or confirm an account deletion request here. "
            "A human support agent must explain the secure verification process."
        )

    elif re.search(r"refund.*(status|processed)|has my refund", q):
        response = (
            "I cannot access your account or verify whether your refund "
            "has been processed. A human support agent must check the status."
        )

    else:
        response, results = generate_support_response(query)
        response, remaining = sanitize_support_response(response)

        if remaining:
            response = (
                "I couldn't generate a complete response using the "
                "available information. Human support review is recommended."
            )

    return {
        "customer_query": query,
        "ai_response": response,
        "retrieval_status": retrieval["status"],
        "retrieved_knowledge": results,
        "agent_approval_required": True,
        "safety_override_applied": True
    }
