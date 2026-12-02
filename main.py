
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from backend.schemas import (
    SupportRequest,
    TicketRequest,
    ReviewRequest,
    CategoryReviewRequest
)

from backend.services.database import (
    initialize_database,
    database_health,
    get_connection
)

from backend.services.classification import intelligent_classification

from backend.services.response_generation import safe_supportiq_response_v2

from backend.services.safety import (
    audit_response,
    detect_unsupported_actions
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="SupportIQ API",
    description="AI-Powered Customer Support & Intelligence Platform",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def home():
    return {
        "application": "SupportIQ",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
def health_check():

    try:
        health = database_health()

        if health["integrity"] != "ok":
            raise RuntimeError("Database integrity check failed.")

        return {
            "status": "healthy",
            "service": "SupportIQ Backend",
            "database": health
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database service unavailable."
        )


@app.post("/classify")
def classify_ticket(request: TicketRequest):

    query = request.issue_description.strip()

    if len(query) < 3:
        raise HTTPException(
            status_code=422,
            detail="Please enter a valid issue description."
        )

    try:
        return intelligent_classification(query)

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Classification service temporarily unavailable."
        )


@app.post("/support")
def process_support_query(request: SupportRequest):

    query = request.query.strip()

    if len(query) < 3:
        raise HTTPException(
            status_code=422,
            detail="Please enter a valid query."
        )

    try:
        result = safe_supportiq_response_v2(query)

        response = result["ai_response"]

        audit = audit_response(response)

        action_audit = detect_unsupported_actions(response)

        safety_flag = (
            audit["safety_review_required"]
            or action_audit["requires_review"]
        )

        audit["unsupported_action_claims"] = (
            action_audit["unsupported_action_claims"]
        )

        audit["safety_review_required"] = safety_flag

        if safety_flag:
            response = (
                "A safe response could not be generated. "
                "Human support review is required."
            )

        return {
            "customer_query": query,
            "ai_response": response,
            "retrieval_status": result["retrieval_status"],
            "safety_override_applied": (
                result["safety_override_applied"] or safety_flag
            ),
            "safety_audit": audit,
            "human_approval_required": True,
            "response_status": "PENDING_APPROVAL"
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Support service temporarily unavailable."
        )



import json

from datetime import datetime, timezone
from typing import Optional


@app.post("/tickets", status_code=201)
def create_ticket(request: TicketRequest):

    classification = classify_ticket(request)

    support = process_support_query(
        SupportRequest(query=request.issue_description)
    )

    created_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:

        cursor = conn.execute("""
            INSERT INTO tickets (
                created_at,
                issue_description,
                product,
                channel,
                region,
                language,
                subscription_type,
                customer_tenure_months,
                previous_tickets,
                predicted_category,
                confidence_score,
                ai_response,
                retrieval_status,
                safety_override,
                safety_flag,
                approval_status,
                classification_status,
                alternative_categories,
                classification_model
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            created_at,
            request.issue_description.strip(),
            request.product,
            request.channel,
            request.region,
            request.language,
            request.subscription_type,
            request.customer_tenure_months,
            request.previous_tickets,
            classification["predicted_category"],
            classification["confidence_score"],
            support["ai_response"],
            support["retrieval_status"],
            int(support["safety_override_applied"]),
            int(support["safety_audit"]["safety_review_required"]),
            "PENDING_APPROVAL",
            classification["classification_status"],
            json.dumps(classification["alternative_categories"]),
            classification["model"]
        ))

        ticket_id = cursor.lastrowid

    return {
        "ticket_id": ticket_id,
        "created_at": created_at,
        **classification,
        "ai_response": support["ai_response"],
        "retrieval_status": support["retrieval_status"],
        "approval_status": "PENDING_APPROVAL",
        "human_approval_required": True
    }


@app.get("/tickets")
def get_tickets(approval_status: Optional[str] = None):

    with get_connection() as conn:

        if approval_status is not None:

            rows = conn.execute("""
                SELECT * FROM tickets
                WHERE approval_status = ?
                ORDER BY ticket_id DESC
            """, (approval_status,)).fetchall()

        else:

            rows = conn.execute("""
                SELECT * FROM tickets
                ORDER BY ticket_id DESC
            """).fetchall()

        tickets = [dict(row) for row in rows]

    return {
        "total_tickets": len(tickets),
        "tickets": tickets
    }


@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: int):

    with get_connection() as conn:

        row = conn.execute("""
            SELECT * FROM tickets
            WHERE ticket_id = ?
        """, (ticket_id,)).fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found."
        )

    return dict(row)



from backend.services.resource_loader import load_resources


@app.post("/tickets/{ticket_id}/review")
def review_ticket(ticket_id: int, request: ReviewRequest):

    ticket = get_ticket(ticket_id)

    if ticket["approval_status"] != "PENDING_APPROVAL":
        raise HTTPException(
            status_code=409,
            detail="Ticket has already been reviewed."
        )

    if request.action == "approve":

        if ticket["safety_flag"]:
            raise HTTPException(
                status_code=422,
                detail="Flagged responses must be edited or rejected."
            )

        final_response = ticket["ai_response"]
        approval_status = "APPROVED"

    elif request.action == "edit":

        final_response = (request.edited_response or "").strip()

        if not final_response:
            raise HTTPException(
                status_code=422,
                detail="Edited response cannot be empty."
            )

        approval_status = "EDITED_AND_APPROVED"

    else:

        final_response = None
        approval_status = "REJECTED"

    if request.action != "reject":

        if not final_response or not final_response.strip():
            raise HTTPException(
                status_code=422,
                detail="Response cannot be empty."
            )

        audit = audit_response(final_response)
        action_audit = detect_unsupported_actions(final_response)

        if (
            audit["safety_review_required"]
            or action_audit["requires_review"]
        ):
            raise HTTPException(
                status_code=422,
                detail="Response failed safety validation."
            )

    reviewed_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:

        cursor = conn.execute("""
            UPDATE tickets
            SET approval_status = ?,
                approved_response = ?,
                reviewed_at = ?
            WHERE ticket_id = ?
            AND approval_status = 'PENDING_APPROVAL'
        """, (
            approval_status,
            final_response,
            reviewed_at,
            ticket_id
        ))

        if cursor.rowcount != 1:
            raise HTTPException(
                status_code=409,
                detail="Ticket has already been reviewed."
            )

    return {
        "ticket_id": ticket_id,
        "approval_status": approval_status,
        "approved_response": final_response,
        "reviewed_at": reviewed_at
    }


@app.post("/tickets/{ticket_id}/category-review")
def review_category(
    ticket_id: int,
    request: CategoryReviewRequest
):

    ticket = get_ticket(ticket_id)

    reviewed_category = request.reviewed_category.strip()

    valid_categories = (
        load_resources()["semantic_classifier"]
        .classes_.tolist()
    )

    if reviewed_category not in valid_categories:
        raise HTTPException(
            status_code=422,
            detail="Invalid category."
        )

    if ticket["reviewed_category"] is not None:
        raise HTTPException(
            status_code=409,
            detail="Category has already been reviewed."
        )

    with get_connection() as conn:

        cursor = conn.execute("""
            UPDATE tickets
            SET reviewed_category = ?,
                classification_status = 'HUMAN_REVIEWED'
            WHERE ticket_id = ?
            AND reviewed_category IS NULL
        """, (
            reviewed_category,
            ticket_id
        ))

        if cursor.rowcount != 1:
            raise HTTPException(
                status_code=409,
                detail="Category has already been reviewed."
            )

    return {
        "ticket_id": ticket_id,
        "original_prediction": ticket["predicted_category"],
        "reviewed_category": reviewed_category,
        "category_corrected": (
            reviewed_category != ticket["predicted_category"]
        ),
        "classification_status": "HUMAN_REVIEWED"
    }



import pandas as pd


@app.get("/analytics")
def support_analytics():

    with get_connection() as conn:
        tickets_df = pd.read_sql_query(
            "SELECT * FROM tickets",
            conn
        )

    total = len(tickets_df)

    status = tickets_df["approval_status"]

    pending = int((status == "PENDING_APPROVAL").sum())
    approved = int((status == "APPROVED").sum())
    edited = int((status == "EDITED_AND_APPROVED").sum())
    rejected = int((status == "REJECTED").sum())

    reviewed = approved + edited + rejected

    def percentage(numerator, denominator):
        return round(100 * numerator / denominator, 2) if denominator else 0.0

    def distribution(series):
        return {
            str(key): int(value)
            for key, value in series.value_counts().items()
        }

    effective_category = tickets_df["reviewed_category"].fillna(
        tickets_df["predicted_category"]
    )

    category_reviewed = tickets_df["reviewed_category"].notna()

    category_corrected = (
        category_reviewed
        & (
            tickets_df["reviewed_category"]
            != tickets_df["predicted_category"]
        )
    )

    confidence = tickets_df["confidence_score"].mean()

    return {
        "total_tickets": total,
        "pending_tickets": pending,
        "reviewed_tickets": reviewed,
        "approved_tickets": approved,
        "edited_and_approved_tickets": edited,
        "rejected_tickets": rejected,

        "approval_rate": percentage(
            approved + edited, reviewed
        ),

        "review_completion_rate": percentage(
            reviewed, total
        ),

        "safety_override_rate": percentage(
            tickets_df["safety_override"].fillna(0).sum(),
            total
        ),

        "safety_flag_rate": percentage(
            tickets_df["safety_flag"].fillna(0).sum(),
            total
        ),

        "average_model_confidence": (
            round(float(confidence) * 100, 2)
            if pd.notna(confidence) else 0.0
        ),

        "category_distribution": distribution(
            effective_category
        ),

        "predicted_category_distribution": distribution(
            tickets_df["predicted_category"]
        ),

        "channel_distribution": distribution(
            tickets_df["channel"]
        ),

        "region_distribution": distribution(
            tickets_df["region"]
        ),

        "retrieval_distribution": distribution(
            tickets_df["retrieval_status"]
        ),

        "human_reviewed_categories": int(
            category_reviewed.sum()
        ),

        "corrected_categories": int(
            category_corrected.sum()
        ),

        "classification_model_distribution": distribution(
            tickets_df["classification_model"].fillna(
                "Legacy Baseline"
            )
        ),

        "classification_status_distribution": distribution(
            tickets_df["classification_status"].fillna(
                "Legacy Record"
            )
        )
    }
