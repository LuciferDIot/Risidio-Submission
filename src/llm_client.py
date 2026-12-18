"""Sends model scores to Gemini via google-genai and validates structured JSON."""

import json
import os

from dotenv import load_dotenv
from google import genai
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


def build_prompt(metrics: dict, customers: list[dict]) -> str:
    """Builds a compact prompt with model metrics and per-customer churn predictions."""
    payload = {"model_metrics": metrics, "customers": customers}
    return (
        "Analyze the churn model results below.\n"
        "Write short, factual 3rd-person summaries using the numbers.\n"
        "Include every customer_id.\n\n"
        f"Data:\n{json.dumps(payload, separators=(',', ':'))}"
    )


def summarize_with_llm(metrics: dict, customers: list[dict]) -> StructuredReport:
    """Calls Gemini Interactions API with a JSON schema and returns validated output."""
    load_dotenv()

    # Support GEMINI_API_KEY, GOOGLE_API_KEY, or LLM_API_KEY from .env or environment.
    api_key = (
        os.getenv("GEMINI_API_KEY")
        or os.getenv("GOOGLE_API_KEY")
        or os.getenv("LLM_API_KEY")
        or ""
    ).strip()
    if not api_key:
        raise RuntimeError("Missing API key. Set GEMINI_API_KEY (or LLM_API_KEY) in .env.")

    # Default to gemini-3.5-flash-lite for lower token usage.
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"
    client = genai.Client(api_key=api_key)

    interaction = client.interactions.create(
        model=model,
        input=build_prompt(metrics, customers),
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": StructuredReport.model_json_schema(),
        },
    )
    return StructuredReport.model_validate_json(interaction.output_text)
