"""LLM integration subpackage for structured Gemini summaries."""

from src.llm.client import build_prompt, summarize_with_llm
from src.llm.schemas import CustomerNote, StructuredReport

__all__ = ["CustomerNote", "StructuredReport", "build_prompt", "summarize_with_llm"]
