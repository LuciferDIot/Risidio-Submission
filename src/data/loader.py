"""Loads and cleans customer_transactions.csv for modeling."""

from pathlib import Path
from typing import IO
import pandas as pd

REQUIRED_COLUMNS = {
    "Customer_ID",
    "Signup_Date",
    "Last_Active_Date",
    "Transactions",
    "Total_Spend_GBP",
    "Avg_Order_GBP",
    "Support_Tickets",
    "Plan_Tier",
}
NUM_FEATURES = ["Transactions", "Total_Spend_GBP", "Avg_Order_GBP", "Support_Tickets", "tenure_days"]
CAT_FEATURES = ["Plan_Tier"]


def _read_and_validate(csv_path: str | Path | IO[bytes]) -> pd.DataFrame:
    """Reads the CSV source and checks that all required columns exist."""
    if isinstance(csv_path, (str, Path)) and not Path(csv_path).exists():
        raise FileNotFoundError(f"Dataset not found: {csv_path}")

    df = pd.read_csv(csv_path)
    missing_cols = REQUIRED_COLUMNS - set(df.columns)
    if missing_cols:
        raise ValueError(f"Missing required columns: {sorted(missing_cols)}")
    return df


def _fix_spend_issues(df: pd.DataFrame) -> pd.DataFrame:
    """Fills missing Avg_Order_GBP and fixes Tukey 3*IQR spend outliers."""
    missing = df["Avg_Order_GBP"].isna() & (df["Transactions"] > 0)
    df.loc[missing, "Avg_Order_GBP"] = (df["Total_Spend_GBP"] / df["Transactions"]).round(2)

    expected = df["Transactions"] * df["Avg_Order_GBP"]
    q1, q3 = df["Total_Spend_GBP"].quantile([0.25, 0.75])
    extreme_upper_fence = q3 + 3 * (q3 - q1)
    is_outlier = (df["Total_Spend_GBP"] > extreme_upper_fence) & (df["Total_Spend_GBP"] != expected)
    df["Total_Spend_GBP"] = df["Total_Spend_GBP"].where(~is_outlier, expected).round(2)
    return df


def _add_activity_features(df: pd.DataFrame) -> pd.DataFrame:
    """Parses dates and builds tenure, inactivity days, and the 90-day churn label."""
    df["Signup_Date"] = pd.to_datetime(df["Signup_Date"])
    df["Last_Active_Date"] = pd.to_datetime(df["Last_Active_Date"])

    snapshot = df["Last_Active_Date"].max()
    df["tenure_days"] = (snapshot - df["Signup_Date"]).dt.days
    df["days_since_active"] = (snapshot - df["Last_Active_Date"]).dt.days

    # days_since_active stays out of model features to avoid target leakage.
    df["churn_risk"] = (df["days_since_active"] > 90).astype(int)
    return df


def load_and_clean(csv_path: str | Path | IO[bytes]) -> pd.DataFrame:
    """Loads customer CSV, validates columns, fixes data issues, and builds features."""
    df = _read_and_validate(csv_path)
    df = _fix_spend_issues(df)
    return _add_activity_features(df)
