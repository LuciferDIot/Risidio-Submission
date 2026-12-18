"""Entry point for the customer churn ML and LLM reporting pipeline."""

import argparse
import json

from src.data_loader import load_and_clean
from src.llm_client import build_prompt, summarize_with_llm
from src.model import train_and_predict
from src.report_writer import save_reports


def main() -> None:
    """Runs cleaning, ML training, LLM summarization, and report output."""
    parser = argparse.ArgumentParser(description="Customer churn ML and LLM report pipeline.")
    parser.add_argument("--input", default="customer_transactions.csv")
    parser.add_argument("--json-out", default="report.json")
    parser.add_argument("--html-out", default="report.html")
    parser.add_argument("--dry-run", action="store_true", help="Skip LLM API call.")
    args = parser.parse_args()

    df = load_and_clean(args.input)
    metrics, customers = train_and_predict(df)
    print(f"Model CV: accuracy={metrics['accuracy']}, f1={metrics['f1']}, roc_auc={metrics['roc_auc']}")

    if args.dry_run:
        prompt = build_prompt(metrics, customers)
        print(f"Dry-run OK (prompt length={len(prompt)} chars).")
        print(json.dumps(metrics, indent=2))
        return

    ai_report = summarize_with_llm(metrics, customers)
    save_reports(metrics, customers, ai_report, args.json_out, args.html_out)
    print(f"Saved {args.json_out} and {args.html_out}.")


if __name__ == "__main__":
    main()
