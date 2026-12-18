"""Simple FastAPI routes to inspect CSV inputs, run the pipeline, and view reports."""

import io
from pathlib import Path
from urllib.parse import quote_plus

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
import uvicorn

from src.data_loader import load_and_clean
from src.llm_client import summarize_with_llm
from src.model import train_and_predict
from src.report_writer import save_reports
from src.web_views import render_dashboard

DEFAULT_CSV = Path("customer_transactions.csv")
JSON_REPORT = Path("report.json")
HTML_REPORT = Path("report.html")

app = FastAPI(title="Customer Churn AI Pipeline")


@app.get("/", response_class=HTMLResponse)
def index(error: str = "") -> str:
    """Displays input CSV preview, upload form, run button, and HTML report output."""
    return render_dashboard(DEFAULT_CSV, HTML_REPORT, error=error)


@app.post("/run")
async def run_pipeline(file: UploadFile | None = File(default=None)):
    """Runs data cleaning, ML scoring, Gemini summary, and writes report files."""
    try:
        csv_source = io.BytesIO(await file.read()) if (file and file.filename) else DEFAULT_CSV
        df = load_and_clean(csv_source)
        metrics, customers = train_and_predict(df)
        ai_report = summarize_with_llm(metrics, customers)
        save_reports(metrics, customers, ai_report, JSON_REPORT, HTML_REPORT)
        return RedirectResponse(url="/", status_code=303)
    except Exception as exc:
        return RedirectResponse(url=f"/?error={quote_plus(str(exc))}", status_code=303)


@app.get("/report.json")
def get_json_report():
    """Serves the generated JSON report."""
    if not JSON_REPORT.exists():
        raise HTTPException(status_code=404, detail="report.json not generated yet.")
    return FileResponse(JSON_REPORT, media_type="application/json")


@app.get("/report.html")
def get_html_report():
    """Serves the generated HTML report."""
    if not HTML_REPORT.exists():
        raise HTTPException(status_code=404, detail="report.html not generated yet.")
    return FileResponse(HTML_REPORT, media_type="text/html")


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
