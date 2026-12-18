"""Trains a RandomForest churn model and scores each customer."""

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_predict, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data import CAT_FEATURES, NUM_FEATURES


def _risk_label(probability: float) -> str:
    """Maps probability using natural cluster gaps seen in EDA (0.00-0.29, 0.44-0.65, 0.97-1.00)."""
    if probability >= 0.7:
        return "high"
    if probability >= 0.4:
        return "medium"
    return "low"


def _build_pipeline() -> Pipeline:
    """Builds the preprocessing and RandomForest model pipeline."""
    preprocessor = ColumnTransformer([
        ("num", StandardScaler(), NUM_FEATURES),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CAT_FEATURES),
    ])
    return Pipeline([
        ("prep", preprocessor),
        ("rf", RandomForestClassifier(n_estimators=50, max_depth=3, random_state=42)),
    ])


def _format_metrics(cv_scores: dict) -> dict:
    """Summarizes cross-validation scores into a compact metrics dict."""
    return {
        "model": "RandomForestClassifier(n_estimators=50, max_depth=3)",
        "accuracy": round(float(cv_scores["test_accuracy"].mean()), 3),
        "f1": round(float(cv_scores["test_f1"].mean()), 3),
        "roc_auc": round(float(cv_scores["test_roc_auc"].mean()), 3),
    }


def _format_predictions(df: pd.DataFrame, oof_probs) -> list[dict]:
    """Combines customer records with rounded churn probabilities and risk bands."""
    customers = []
    for row, prob in zip(df.to_dict(orient="records"), oof_probs):
        score = round(float(prob), 3)
        customers.append({
            "customer_id": row["Customer_ID"],
            "plan_tier": row["Plan_Tier"],
            "transactions": int(row["Transactions"]),
            "total_spend_gbp": round(float(row["Total_Spend_GBP"]), 2),
            "support_tickets": int(row["Support_Tickets"]),
            "churn_probability": score,
            "risk_level": _risk_label(score),
        })
    customers.sort(key=lambda item: item["churn_probability"], reverse=True)
    return customers


def train_and_predict(df: pd.DataFrame) -> tuple[dict, list[dict]]:
    """Trains the churn model using 5-fold CV and returns metrics plus customer scores."""
    features = df[NUM_FEATURES + CAT_FEATURES]
    target = df["churn_risk"]
    pipeline = _build_pipeline()

    # Stratified folds keep active/churn balance; out-of-fold probabilities prevent optimistic bias.
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_validate(pipeline, features, target, cv=cv, scoring=["accuracy", "f1", "roc_auc"])
    oof_probs = cross_val_predict(pipeline, features, target, cv=cv, method="predict_proba")[:, 1]

    return _format_metrics(cv_scores), _format_predictions(df, oof_probs)
