"""Trains a RandomForest churn model and scores each customer."""

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_predict, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data_loader import CAT_FEATURES, NUM_FEATURES


def _risk_label(probability: float) -> str:
    """Maps probability using natural cluster gaps seen in EDA (0.00-0.29, 0.44-0.65, 0.97-1.00)."""
    if probability >= 0.7:
        return "high"
    if probability >= 0.4:
        return "medium"
    return "low"


def train_and_predict(df: pd.DataFrame) -> tuple[dict, list[dict]]:
    """Trains the churn model using 5-fold CV and returns metrics plus customer scores."""
    features = df[NUM_FEATURES + CAT_FEATURES]
    target = df["churn_risk"]

    # Scale numbers and one-hot encode Plan_Tier inside one pipeline to avoid leakage.
    preprocessor = ColumnTransformer([
        ("num", StandardScaler(), NUM_FEATURES),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CAT_FEATURES),
    ])
    pipeline = Pipeline([
        ("prep", preprocessor),
        ("rf", RandomForestClassifier(n_estimators=50, max_depth=3, random_state=42)),
    ])

    # Stratified folds keep the active and churn ratio balanced across every split.
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_validate(pipeline, features, target, cv=cv, scoring=["accuracy", "f1", "roc_auc"])
    # Out-of-fold probabilities avoid optimistic in-sample scores on 20 rows.
    oof_probs = cross_val_predict(pipeline, features, target, cv=cv, method="predict_proba")[:, 1]

    metrics = {
        "model": "RandomForestClassifier(n_estimators=50, max_depth=3)",
        "accuracy": round(float(cv_scores["test_accuracy"].mean()), 3),
        "f1": round(float(cv_scores["test_f1"].mean()), 3),
        "roc_auc": round(float(cv_scores["test_roc_auc"].mean()), 3),
    }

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
    return metrics, customers
