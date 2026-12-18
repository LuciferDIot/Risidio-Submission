"""Calls Gemini with the model scores and checks the JSON output."""

import json
import os

from dotenv import load_dotenv
from google import genai

from src.llm.schemas import StructuredReport


def build_prompt(metrics: dict, customers: list[dict]) -> str:
    """Packs the model metrics and customer scores into a short prompt."""
    payload = {"model_metrics": metrics, "customers": customers}
    return (
        "Look over the churn scores below.\n"
        "Write short, factual summaries in third person using the numbers, and include every customer_id.\n\n"
        f"Data:\n{json.dumps(payload, separators=(',', ':'))}"
    )


def summarize_with_llm(metrics: dict, customers: list[dict]) -> StructuredReport:
    """Sends scores to Gemini using a JSON schema and validates the response."""
    load_dotenv()
    api_key = (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or os.getenv("LLM_API_KEY") or "").strip()
    if not api_key:
        raise RuntimeError("Missing API key. Add GEMINI_API_KEY (or LLM_API_KEY) to .env.")

    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"
    # Keep the client inside `with` so the underlying HTTP session stays open until the call finishes.
    with genai.Client(api_key=api_key) as client:
        interaction = client.interactions.create(
            model=model,
            input=build_prompt(metrics, customers),
            generation_config={"thinking_level": "minimal"},
            response_format={
                "type": "text",
                "mime_type": "application/json",
                "schema": StructuredReport.model_json_schema(),
            },
            timeout=60,
        )
    if not interaction.output_text:
        raise RuntimeError("Gemini returned an empty response.")
    return StructuredReport.model_validate_json(interaction.output_text)
