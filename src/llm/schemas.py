"""Pydantic schemas for structured Gemini JSON output."""

from pydantic import BaseModel, Field


class CustomerNote(BaseModel):
    """Structured LLM summary for one customer."""

    customer_id: str = Field(description="Customer ID matching the model output.")
    summary: str = Field(description="One short factual sentence in 3rd person.")
    action: str = Field(description="One short recommended next step.")


class StructuredReport(BaseModel):
    """Validated JSON schema expected from Gemini."""

    overall_summary: str = Field(description="Two to three sentence summary across all customers.")
    customers: list[CustomerNote] = Field(description="One entry per customer in the input.")
