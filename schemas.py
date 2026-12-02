
from typing import Optional, Literal
from pydantic import BaseModel, Field


class SupportRequest(BaseModel):
    query: str = Field(min_length=3, max_length=2000)


class TicketRequest(BaseModel):
    issue_description: str = Field(min_length=3, max_length=2000)
    product: str
    channel: str
    region: str
    language: str
    subscription_type: str
    customer_tenure_months: int = Field(ge=0)
    previous_tickets: int = Field(ge=0)


class ReviewRequest(BaseModel):
    action: Literal["approve", "edit", "reject"]
    edited_response: Optional[str] = Field(
        default=None,
        max_length=5000
    )


class CategoryReviewRequest(BaseModel):
    reviewed_category: str
