"""Trains a RandomForest churn model and scores each customer."""

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_predict, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data import CAT_FEATURES, NUM_FEATURES


def _risk_label(prob: float) -> str:
    """Maps probability using natural cluster gaps seen in EDA (0.4 and 0.7)."""
    if prob >= 0.7:
        return "high"
    return "medium" if prob >= 0.4 else "low"


def train_and_predict(df: pd.DataFrame) -> tuple[dict, list[dict]]:
    """Trains the churn model with 5-fold CV and returns metrics plus customer scores."""
    X = df[NUM_FEATURES + CAT_FEATURES]
    y = df["churn_risk"]

    pipe = Pipeline([
        ("prep", ColumnTransformer([
            ("num", StandardScaler(), NUM_FEATURES),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CAT_FEATURES),
        ])),
        ("rf", RandomForestClassifier(n_estimators=50, max_depth=3, random_state=42)),
    ])

    min_class = int(y.value_counts().min())
    if min_class < 2:
        raise ValueError("Need at least 2 examples per class to run cross-validation.")
    cv = StratifiedKFold(n_splits=min(5, min_class), shuffle=True, random_state=42)
    scores = cross_validate(pipe, X, y, cv=cv, scoring=["accuracy", "f1", "roc_auc"])
    probs = cross_val_predict(pipe, X, y, cv=cv, method="predict_proba")[:, 1]

    metrics = {
        "model": "RandomForestClassifier(n_estimators=50, max_depth=3)",
        "accuracy": round(float(scores["test_accuracy"].mean()), 3),
        "f1": round(float(scores["test_f1"].mean()), 3),
        "roc_auc": round(float(scores["test_roc_auc"].mean()), 3),
    }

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
"""Trains a RandomForest churn model and scores each customer."""

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_predict, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data import CAT_FEATURES, NUM_FEATURES


def _risk_label(prob: float) -> str:
    """Maps probability using natural cluster gaps seen in EDA (0.4 and 0.7)."""
    if prob >= 0.7:
        return "high"
    return "medium" if prob >= 0.4 else "low"


def train_and_predict(df: pd.DataFrame) -> tuple[dict, list[dict]]:
    """Trains the churn model with 5-fold CV and returns metrics plus customer scores."""
    X = df[NUM_FEATURES + CAT_FEATURES]
    y = df["churn_risk"]

    pipe = Pipeline([
        ("prep", ColumnTransformer([
            ("num", StandardScaler(), NUM_FEATURES),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CAT_FEATURES),
        ])),
        ("rf", RandomForestClassifier(n_estimators=50, max_depth=3, random_state=42)),
    ])

    min_class = int(y.value_counts().min())
    if min_class < 2:
        raise ValueError("Need at least 2 examples per class to run cross-validation.")
    cv = StratifiedKFold(n_splits=min(5, min_class), shuffle=True, random_state=42)
    scores = cross_validate(pipe, X, y, cv=cv, scoring=["accuracy", "f1", "roc_auc"])
    probs = cross_val_predict(pipe, X, y, cv=cv, method="predict_proba")[:, 1]

    metrics = {
        "model": "RandomForestClassifier(n_estimators=50, max_depth=3)",
        "accuracy": round(float(scores["test_accuracy"].mean()), 3),
        "f1": round(float(scores["test_f1"].mean()), 3),
        "roc_auc": round(float(scores["test_roc_auc"].mean()), 3),
    }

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

