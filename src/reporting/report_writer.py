"""Saves merged ML scores and LLM summaries to report.json and report.html."""

import html
import json
from pathlib import Path

from src.llm import StructuredReport


def save_reports(
    metrics: dict,
    customers: list[dict],
    ai_report: StructuredReport,
    json_path: str | Path = "report.json",
    html_path: str | Path = "report.html",
) -> dict:
    """Merges ML predictions with AI text and writes JSON and HTML report files."""
    notes = {item.customer_id: item for item in ai_report.customers}
    rows = [
        {
            **c,
            "ai_summary": notes[c["customer_id"]].summary if c["customer_id"] in notes else "No summary returned.",
            "action": notes[c["customer_id"]].action if c["customer_id"] in notes else "Review manually.",
        }
        for c in customers
    ]

    report = {"model_metrics": metrics, "overall_summary": ai_report.overall_summary, "customers": rows}
    Path(json_path).write_text(json.dumps(report, indent=2), encoding="utf-8")
    Path(html_path).write_text(_render_html(report), encoding="utf-8")
    return report


def _render_html(report: dict) -> str:
    """Builds a clean HTML table combining ML scores and AI summaries."""
    m = report["model_metrics"]
    rows_html = "".join(
        "<tr>"
        f"<td>{html.escape(c['customer_id'])}</td><td>{html.escape(c['plan_tier'])}</td>"
        f"<td>{c['transactions']}</td><td>&pound;{c['total_spend_gbp']:,.2f}</td>"
        f"<td>{c['support_tickets']}</td><td>{c['churn_probability']:.3f}</td>"
        f"<td>{html.escape(c['risk_level'].upper())}</td>"
        f"<td>{html.escape(c['ai_summary'])}</td><td>{html.escape(c['action'])}</td>"
        "</tr>"
        for c in report["customers"]
    )
    return (
        "<!DOCTYPE html><html><head><meta charset='UTF-8'><title>Customer Churn Report</title>"
        "<style>body{font-family:Arial,sans-serif;margin:28px;color:#222}"
        "table{width:100%;border-collapse:collapse;margin-top:16px;font-size:14px}"
        "th,td{border:1px solid #ddd;padding:8px;text-align:left}th{background:#f4f4f4}</style></head><body>"
        "<h1>Customer Churn Report</h1>"
        f"<p><strong>Model:</strong> {html.escape(m['model'])} | Accuracy: {m['accuracy']} | F1: {m['f1']} | ROC-AUC: {m['roc_auc']}</p>"
        f"<p><strong>AI Summary:</strong> {html.escape(report['overall_summary'])}</p>"
        "<table><thead><tr><th>ID</th><th>Tier</th><th>Tx</th><th>Spend</th><th>Tickets</th>"
        f"<th>Prob</th><th>Risk</th><th>AI Summary</th><th>Action</th></tr></thead><tbody>{rows_html}</tbody></table></body></html>"
    )
