"""HTML page builders for the FastAPI browser dashboard."""

import html
from pathlib import Path
import pandas as pd


def render_csv_preview(csv_path: Path, limit: int = 8) -> str:
    """Renders a compact HTML preview table of the current input CSV."""
    if not csv_path.exists():
        return "<p>No input CSV found.</p>"
    df = pd.read_csv(csv_path).head(limit)
    headers = "".join(f"<th>{html.escape(str(col))}</th>" for col in df.columns)
    rows = [
        "<tr>" + "".join(f"<td>{html.escape(str(val))}</td>" for val in record.values()) + "</tr>"
        for record in df.to_dict(orient="records")
    ]
    return f"<table><thead><tr>{headers}</tr></thead><tbody>{''.join(rows)}</tbody></table>"


def render_output_preview(html_report: Path) -> str:
    """Shows the generated report preview or a message if none exists yet."""
    if not html_report.exists():
        return "<p>No report generated yet. Click <strong>Run ML and Gemini Pipeline</strong> above.</p>"
    return (
        "<p><a href='/report.html' target='_blank'>Open full report.html</a> | "
        "<a href='/report.json' target='_blank'>View report.json</a></p>"
        "<iframe src='/report.html' style='width:100%;height:560px;border:1px solid #ddd;border-radius:6px;'></iframe>"
    )


def render_dashboard(csv_path: Path, html_report: Path, error: str = "") -> str:
    """Builds the main FastAPI dashboard page."""
    error_banner = (
        f"<p style='color:#991b1b;background:#fee2e2;padding:10px;border-radius:6px;'>{html.escape(error)}</p>"
        if error
        else ""
    )
    return f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>Customer Churn AI Pipeline</title>
  <style>
    body {{ font-family: Arial, sans-serif; max-width: 1100px; margin: 28px auto; padding: 0 16px; color: #222; }}
    .card {{ background: #f9fafb; border: 1px solid #e5e7eb; border-radius: 8px; padding: 16px; margin-bottom: 20px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; margin-top: 8px; }}
    th, td {{ border: 1px solid #ddd; padding: 6px 8px; text-align: left; }}
    th {{ background: #f3f4f6; }}
    button {{ background: #111827; color: #fff; border: 0; padding: 9px 16px; border-radius: 6px; cursor: pointer; }}
  </style>
</head>
<body>
  <h1>Customer Churn AI Pipeline</h1>
  {error_banner}
  <div class="card">
    <h2>1. Input Data and Run</h2>
    <form action="/run" method="post" enctype="multipart/form-data">
      <label>Optional CSV upload (uses <code>customer_transactions.csv</code> if empty): </label>
      <input type="file" name="file" accept=".csv" />
      <button type="submit">Run ML and Gemini Pipeline</button>
    </form>
    <h3>Current Input Preview (first 8 rows of {html.escape(csv_path.name)})</h3>
    {render_csv_preview(csv_path)}
  </div>
  <div class="card">
    <h2>2. Output Report</h2>
    {render_output_preview(html_report)}
  </div>
</body>
</html>
"""
