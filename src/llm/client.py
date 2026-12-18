"""Sends model scores to Gemini via google-genai and validates structured JSON."""

import json
import os

from dotenv import load_dotenv
from google import genai

from src.llm.schemas import StructuredReport


def _get_api_config() -> tuple[str, str]:
    """Reads the Gemini API key and model name from .env or environment variables."""
    load_dotenv()
    api_key = (
        os.getenv("GEMINI_API_KEY")
        or os.getenv("GOOGLE_API_KEY")
        or os.getenv("LLM_API_KEY")
        or ""
    ).strip()
    if not api_key:
        raise RuntimeError("Missing API key. Set GEMINI_API_KEY (or LLM_API_KEY) in .env.")

    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"
    return api_key, model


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
    api_key, model = _get_api_config()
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
    if not interaction.output_text:
        raise RuntimeError("Gemini returned an empty response.")
    return StructuredReport.model_validate_json(interaction.output_text)
