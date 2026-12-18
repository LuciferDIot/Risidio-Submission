"""Unit tests for data cleaning, ML scoring, Gemini handling, and web routes."""

import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

import app as web_app
from bonus.costume_art_view import SAMPLE_ASSETS, build_costume_art_view
from src.data_loader import load_and_clean
from src.llm_client import StructuredReport, summarize_with_llm
from src.model import train_and_predict
from src.report_writer import save_reports

CSV_PATH = Path(__file__).resolve().parent.parent / "customer_transactions.csv"


def _fake_llm_json(customers: list[dict]) -> str:
    """Builds a valid structured JSON string matching StructuredReport."""
    return json.dumps({
        "overall_summary": "Basic tier customers with high support tickets show higher churn risk.",
        "customers": [
            {
                "customer_id": customer["customer_id"],
                "summary": f"Model scored {customer['churn_probability']:.2f} churn probability.",
                "action": "Follow up with support.",
            }
            for customer in customers
        ],
    })


def test_load_and_clean_fixes_known_issues():
    df = load_and_clean(CSV_PATH)
    assert len(df) == 20
    assert df.loc[df["Customer_ID"] == "CUS006", "Avg_Order_GBP"].iloc[0] == 230.0
    assert df.loc[df["Customer_ID"] == "CUS008", "Total_Spend_GBP"].iloc[0] == 990.0


def test_train_and_predict_outputs_valid_scores():
    df = load_and_clean(CSV_PATH)
    metrics, customers = train_and_predict(df)

    assert len(customers) == 20
    assert metrics["accuracy"] >= 0.7
    for customer in customers:
        assert 0.0 <= customer["churn_probability"] <= 1.0
        assert customer["risk_level"] in {"low", "medium", "high"}


def test_llm_structured_report_and_files(tmp_path, monkeypatch):
    df = load_and_clean(CSV_PATH)
    metrics, customers = train_and_predict(df)

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    fake_interaction = SimpleNamespace(output_text=_fake_llm_json(customers))

    with patch("src.llm_client.genai.Client") as mock_client:
        mock_client.return_value.interactions.create.return_value = fake_interaction
        ai_report = summarize_with_llm(metrics, customers)

    assert isinstance(ai_report, StructuredReport)

    json_out = tmp_path / "report.json"
    html_out = tmp_path / "report.html"
    save_reports(metrics, customers, ai_report, json_out, html_out)

    assert json_out.exists()
    assert html_out.exists()
    saved = json.loads(json_out.read_text(encoding="utf-8"))
    assert len(saved["customers"]) == 20
    assert "ai_summary" in saved["customers"][0]


def test_web_app_routes(tmp_path, monkeypatch):
    _, customers = train_and_predict(load_and_clean(CSV_PATH))
    monkeypatch.setattr(web_app, "JSON_REPORT", tmp_path / "report.json")
    monkeypatch.setattr(web_app, "HTML_REPORT", tmp_path / "report.html")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    client = TestClient(web_app.app)
    home = client.get("/")
    assert home.status_code == 200
    assert "Customer Churn AI Pipeline" in home.text

    fake_interaction = SimpleNamespace(output_text=_fake_llm_json(customers))
    with patch("src.llm_client.genai.Client") as mock_client:
        mock_client.return_value.interactions.create.return_value = fake_interaction
        run_res = client.post("/run", follow_redirects=False)

    assert run_res.status_code == 303
    assert client.get("/report.json").status_code == 200
    assert client.get("/report.html").status_code == 200


def test_bonus_costume_art_view_flags_unused():
    view = build_costume_art_view(SAMPLE_ASSETS)
    assert view["total_assets"] == 6
    assert view["total_size_kb"] == 34650
    assert [asset["name"] for asset in view["potentially_unused"]] == ["SK_Gown_Lady"]
