"""Loads the saved scikit-learn pipeline from models/ and scores customers."""

import json
from pathlib import Path

import joblib
import pandas as pd

from src.data import CAT_FEATURES, NUM_FEATURES

MODEL_PATH = Path("models/churn_pipeline.joblib")
METRICS_PATH = Path("models/model_metrics.json")


def _risk_label(prob: float) -> str:
    """Maps probability using natural cluster gaps seen in EDA (0.4 and 0.7)."""
    if prob >= 0.7:
        return "high"
    return "medium" if prob >= 0.4 else "low"


def predict_churn(
    df: pd.DataFrame,
    model_path: Path = MODEL_PATH,
    metrics_path: Path = METRICS_PATH,
) -> tuple[dict, list[dict]]:
    """Loads the trained pipeline (preprocessing + RandomForest) and predicts scores."""
    if not model_path.exists():
        raise FileNotFoundError(
            f"Saved model not found at {model_path}. Run notebooks/01_eda_and_experiments.ipynb first."
        )

    pipeline = joblib.load(model_path)
    metrics = (
        json.loads(metrics_path.read_text(encoding="utf-8"))
        if metrics_path.exists()
        else {"model": "RandomForestClassifier", "accuracy": 0.0, "f1": 0.0, "roc_auc": 0.0}
    )

    probs = pipeline.predict_proba(df[NUM_FEATURES + CAT_FEATURES])[:, 1]
    customers = [
        {
            "customer_id": row["Customer_ID"],
            "plan_tier": row["Plan_Tier"],
            "transactions": int(row["Transactions"]),
            "total_spend_gbp": round(float(row["Total_Spend_GBP"]), 2),
            "support_tickets": int(row["Support_Tickets"]),
            "churn_probability": round(float(prob), 3),
            "risk_level": _risk_label(round(float(prob), 3)),
        }
        for row, prob in zip(df.to_dict(orient="records"), probs)
    ]
    customers.sort(key=lambda c: c["churn_probability"], reverse=True)
    return metrics, customers
