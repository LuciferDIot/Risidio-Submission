"""Pydantic models for the Gemini JSON response."""

from pydantic import BaseModel, Field


class CustomerNote(BaseModel):
    """Summary and next step for a single customer."""

    customer_id: str = Field(description="Customer ID matching the model output.")
    summary: str = Field(description="One short factual sentence in third person.")
    action: str = Field(description="One short next step to try.")


class StructuredReport(BaseModel):
    """Full JSON shape returned by Gemini."""

    overall_summary: str = Field(description="Two to three sentences covering the whole customer list.")
    customers: list[CustomerNote] = Field(description="One entry for each customer in the input.")
