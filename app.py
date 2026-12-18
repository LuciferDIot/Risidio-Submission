"""Simple FastAPI web app to inspect CSV inputs, run the pipeline, and view reports."""

import html
import io
from pathlib import Path

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
import pandas as pd
import uvicorn

from src.data_loader import load_and_clean
from src.llm_client import summarize_with_llm
from src.model import train_and_predict
from src.report_writer import save_reports

DEFAULT_CSV = Path("customer_transactions.csv")
JSON_REPORT = Path("report.json")
HTML_REPORT = Path("report.html")

app = FastAPI(title="Customer Churn AI Pipeline")


def _csv_preview_html(csv_path: Path, limit: int = 8) -> str:
    """Renders a compact HTML preview table of the current input CSV."""
    if not csv_path.exists():
        return "<p>No input CSV found.</p>"
    df = pd.read_csv(csv_path).head(limit)
    headers = "".join(f"<th>{html.escape(str(col))}</th>" for col in df.columns)
    rows = []
    for record in df.to_dict(orient="records"):
        cells = "".join(f"<td>{html.escape(str(val))}</td>" for val in record.values())
        rows.append(f"<tr>{cells}</tr>")
    return f"<table><thead><tr>{headers}</tr></thead><tbody>{''.join(rows)}</tbody></table>"


def _output_preview_html() -> str:
    """Shows the generated report summary or a prompt to run the pipeline."""
    if not HTML_REPORT.exists():
        return "<p>No report generated yet. Click <strong>Run Pipeline</strong> above.</p>"
    return (
        "<p><a href='/report.html' target='_blank'>Open full report.html</a> | "
        "<a href='/report.json' target='_blank'>View report.json</a></p>"
        "<iframe src='/report.html' style='width:100%;height:560px;border:1px solid #ddd;border-radius:6px;'></iframe>"
    )


@app.get("/", response_class=HTMLResponse)
def index(error: str = "") -> str:
    """Displays input CSV preview, upload form, run trigger, and HTML report output."""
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
    <h3>Current Input Preview (first 8 rows of {html.escape(DEFAULT_CSV.name)})</h3>
    {_csv_preview_html(DEFAULT_CSV)}
  </div>
  <div class="card">
    <h2>2. Output Report</h2>
    {_output_preview_html()}
  </div>
</body>
</html>
"""


@app.post("/run")
async def run_pipeline(file: UploadFile | None = File(default=None)):
    """Runs data cleaning, ML scoring, Gemini summary, and writes report files."""
    try:
        if file and file.filename:
            raw_bytes = await file.read()
            upload_path = Path("uploaded_transactions.csv")
            upload_path.write_bytes(raw_bytes)
            df = load_and_clean(upload_path)
        else:
            df = load_and_clean(DEFAULT_CSV)

        metrics, customers = train_and_predict(df)
        ai_report = summarize_with_llm(metrics, customers)
        save_reports(metrics, customers, ai_report, JSON_REPORT, HTML_REPORT)
        return RedirectResponse(url="/", status_code=303)
    except Exception as exc:
        return RedirectResponse(url=f"/?error={exc}", status_code=303)


@app.get("/report.json")
def get_json_report():
    """Serves the generated JSON report."""
    return FileResponse(JSON_REPORT, media_type="application/json")


@app.get("/report.html")
def get_html_report():
    """Serves the generated HTML report."""
    return FileResponse(HTML_REPORT, media_type="text/html")


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
