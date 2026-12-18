"""Loads and cleans customer_transactions.csv for modeling."""

from pathlib import Path
from typing import IO
import pandas as pd

NUM_FEATURES = ["Transactions", "Total_Spend_GBP", "Avg_Order_GBP", "Support_Tickets", "tenure_days"]
CAT_FEATURES = ["Plan_Tier"]


def load_and_clean(csv_path: str | Path | IO[bytes]) -> pd.DataFrame:
    """Loads customer CSV, fixes verified data issues, and adds target and tenure."""
    df = pd.read_csv(csv_path)
    df["Signup_Date"] = pd.to_datetime(df["Signup_Date"])
    df["Last_Active_Date"] = pd.to_datetime(df["Last_Active_Date"])

    # Fill missing Avg_Order_GBP (e.g. CUS006) using the 1:1 spend identity observed in valid rows.
    missing = df["Avg_Order_GBP"].isna() & (df["Transactions"] > 0)
    df.loc[missing, "Avg_Order_GBP"] = (df["Total_Spend_GBP"] / df["Transactions"]).round(2)

    # Fix spend anomalies that cross Tukey's 3*IQR extreme fence AND break Transactions * Avg_Order_GBP (CUS008).
    expected = df["Transactions"] * df["Avg_Order_GBP"]
    q1, q3 = df["Total_Spend_GBP"].quantile([0.25, 0.75])
    extreme_upper_fence = q3 + 3 * (q3 - q1)
    is_outlier = (df["Total_Spend_GBP"] > extreme_upper_fence) & (df["Total_Spend_GBP"] != expected)
    df["Total_Spend_GBP"] = df["Total_Spend_GBP"].where(~is_outlier, expected).round(2)

    # Use latest active date in the file as snapshot date.
    snapshot = df["Last_Active_Date"].max()
    df["tenure_days"] = (snapshot - df["Signup_Date"]).dt.days
    df["days_since_active"] = (snapshot - df["Last_Active_Date"]).dt.days

    # Target: quarterly 90-day inactivity cutoff (justified against median gap in EDA notebook).
    # days_since_active stays out of model features to avoid target leakage.
    df["churn_risk"] = (df["days_since_active"] > 90).astype(int)
    return df
