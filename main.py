"""Entry point for the customer churn ML and LLM reporting pipeline."""

import json
import sys

from src.data_loader import load_and_clean
from src.llm_client import build_prompt, summarize_with_llm
from src.model import train_and_predict
from src.report_writer import save_reports

INPUT_CSV = "customer_transactions.csv"
JSON_OUT = "report.json"
HTML_OUT = "report.html"


def main() -> None:
    """Runs data cleaning, ML scoring, Gemini summary, and report saving."""
    dry_run = "--dry-run" in sys.argv[1:]

    try:
        df = load_and_clean(INPUT_CSV)
        metrics, customers = train_and_predict(df)
        print(f"Model CV: accuracy={metrics['accuracy']}, f1={metrics['f1']}, roc_auc={metrics['roc_auc']}")

        if dry_run:
            prompt = build_prompt(metrics, customers)
            print(f"Dry-run OK (prompt length={len(prompt)} chars).")
            print(json.dumps(metrics, indent=2))
            return

        ai_report = summarize_with_llm(metrics, customers)
        save_reports(metrics, customers, ai_report, JSON_OUT, HTML_OUT)
        print(f"Saved {JSON_OUT} and {HTML_OUT}.")
    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
