"""CLI runner for cleaning data, scoring churn, calling Gemini, and saving reports."""

import json
import sys

from src.data import load_and_clean
from src.llm import build_prompt, summarize_with_llm
from src.ml import predict_churn
from src.reporting import save_reports

INPUT_CSV = "customer_transactions.csv"
JSON_OUT = "report.json"
HTML_OUT = "report.html"


def main() -> None:
    """Runs data cleaning, saved model scoring, Gemini notes, and writes report files."""
    dry_run = "--dry-run" in sys.argv[1:]

    try:
        df = load_and_clean(INPUT_CSV)
        metrics, customers = predict_churn(df)
        print(f"Model CV: accuracy={metrics['accuracy']}, f1={metrics['f1']}, roc_auc={metrics['roc_auc']}")

        if dry_run:
            prompt = build_prompt(metrics, customers)
            print(f"Dry run OK (prompt length={len(prompt)} chars).")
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
