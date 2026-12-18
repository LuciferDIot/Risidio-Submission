"""Saves merged ML scores and LLM summaries to report.json and report.html."""

import html
import json
from pathlib import Path

from src.llm import StructuredReport


def _merge_customer_notes(customers: list[dict], ai_report: StructuredReport) -> list[dict]:
    """Combines ML predictions with matching AI summaries and actions per customer."""
    notes_by_id = {item.customer_id: item for item in ai_report.customers}
    merged = []
    for customer in customers:
        note = notes_by_id.get(customer["customer_id"])
        merged.append({
            **customer,
            "ai_summary": note.summary if note else "No summary returned.",
            "action": note.action if note else "Review manually.",
        })
    return merged


def _render_customer_row(customer: dict) -> str:
    """Builds one escaped HTML table row for a customer."""
    return (
        "<tr>"
        f"<td>{html.escape(customer['customer_id'])}</td>"
        f"<td>{html.escape(customer['plan_tier'])}</td>"
        f"<td>{customer['transactions']}</td>"
        f"<td>&pound;{customer['total_spend_gbp']:,.2f}</td>"
        f"<td>{customer['support_tickets']}</td>"
        f"<td>{customer['churn_probability']:.3f}</td>"
        f"<td>{html.escape(customer['risk_level'].upper())}</td>"
        f"<td>{html.escape(customer['ai_summary'])}</td>"
        f"<td>{html.escape(customer['action'])}</td>"
        "</tr>"
    )


def _render_html(report: dict) -> str:
    """Builds a clean HTML table combining ML scores and AI summaries."""
    metrics = report["model_metrics"]
    rows_html = "".join(_render_customer_row(c) for c in report["customers"])

    return f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>Customer Churn Report</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 28px; color: #222; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 16px; font-size: 14px; }}
    th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
    th {{ background: #f4f4f4; }}
  </style>
</head>
<body>
  <h1>Customer Churn Report</h1>
  <p>
    <strong>Model:</strong> {html.escape(metrics['model'])} |
    Accuracy: {metrics['accuracy']} | F1: {metrics['f1']} | ROC-AUC: {metrics['roc_auc']}
  </p>
  <p><strong>AI Summary:</strong> {html.escape(report['overall_summary'])}</p>
  <table>
    <thead>
      <tr>
        <th>ID</th><th>Tier</th><th>Tx</th><th>Spend</th><th>Tickets</th>
        <th>Prob</th><th>Risk</th><th>AI Summary</th><th>Action</th>
      </tr>
    </thead>
    <tbody>
      {rows_html}
    </tbody>
  </table>
</body>
</html>
"""


def save_reports(
    metrics: dict,
    customers: list[dict],
    ai_report: StructuredReport,
    json_path: str | Path = "report.json",
    html_path: str | Path = "report.html",
) -> dict:
    """Merges ML predictions with AI text and writes JSON and HTML report files."""
    report = {
        "model_metrics": metrics,
        "overall_summary": ai_report.overall_summary,
        "customers": _merge_customer_notes(customers, ai_report),
    }
    Path(json_path).write_text(json.dumps(report, indent=2), encoding="utf-8")
    Path(html_path).write_text(_render_html(report), encoding="utf-8")
    return report
