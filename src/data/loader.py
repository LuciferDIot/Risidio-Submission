"""Loads and cleans customer_transactions.csv for modeling."""

from pathlib import Path
from typing import IO
import pandas as pd

REQUIRED_COLS = {
    "Customer_ID", "Signup_Date", "Last_Active_Date",
    "Transactions", "Total_Spend_GBP", "Avg_Order_GBP", "Support_Tickets", "Plan_Tier",
}
NUM_FEATURES = ["Transactions", "Total_Spend_GBP", "Avg_Order_GBP", "Support_Tickets", "tenure_days"]
CAT_FEATURES = ["Plan_Tier"]


def load_and_clean(csv_path: str | Path | IO[bytes]) -> pd.DataFrame:
    """Loads customer CSV, validates columns, fixes bad values, and builds features."""
    if isinstance(csv_path, (str, Path)) and not Path(csv_path).exists():
        raise FileNotFoundError(f"Dataset not found: {csv_path}")

    df = pd.read_csv(csv_path)
    if df.empty:
        raise ValueError("Dataset is empty.")
    missing_cols = REQUIRED_COLS - set(df.columns)
    if missing_cols:
        raise ValueError(f"Missing columns: {sorted(missing_cols)}")

    # Ensure numeric columns parse cleanly before arithmetic checks.
    for col in ("Transactions", "Total_Spend_GBP", "Avg_Order_GBP", "Support_Tickets"):
        df[col] = pd.to_numeric(df[col], errors="raise")

    # Fill missing Avg_Order_GBP (e.g. CUS006) using spend / transactions.
    missing = df["Avg_Order_GBP"].isna() & (df["Transactions"] > 0)
    df.loc[missing, "Avg_Order_GBP"] = (df["Total_Spend_GBP"] / df["Transactions"]).round(2)
    df["Avg_Order_GBP"] = df["Avg_Order_GBP"].fillna(0.0)

    # Fix spend outliers past Tukey's 3*IQR fence that break Transactions * Avg_Order_GBP (CUS008).
    expected = df["Transactions"] * df["Avg_Order_GBP"]
    q1, q3 = df["Total_Spend_GBP"].quantile([0.25, 0.75])
    is_outlier = (df["Total_Spend_GBP"] > q3 + 3 * (q3 - q1)) & (df["Total_Spend_GBP"] != expected)
    df["Total_Spend_GBP"] = df["Total_Spend_GBP"].where(~is_outlier, expected).round(2)

    df["Signup_Date"] = pd.to_datetime(df["Signup_Date"])
    df["Last_Active_Date"] = pd.to_datetime(df["Last_Active_Date"])
    snapshot = df["Last_Active_Date"].max()
    df["tenure_days"] = (snapshot - df["Signup_Date"]).dt.days
    df["days_since_active"] = (snapshot - df["Last_Active_Date"]).dt.days

    # Target: inactive > 90 days (days_since_active stays out of features to prevent leakage).
    df["churn_risk"] = (df["days_since_active"] > 90).astype(int)
    return df
