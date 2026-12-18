"""Loads and cleans customer_transactions.csv for modeling."""

from pathlib import Path
from typing import IO
import pandas as pd

NUM_FEATURES = ["Transactions", "Total_Spend_GBP", "Avg_Order_GBP", "Support_Tickets", "tenure_days"]
CAT_FEATURES = ["Plan_Tier"]


def load_and_clean(csv_path: str | Path | IO[bytes]) -> pd.DataFrame:
    """Loads customer CSV, fixes bad rows, and adds target and tenure."""
    df = pd.read_csv(csv_path)
    df["Signup_Date"] = pd.to_datetime(df["Signup_Date"])
    df["Last_Active_Date"] = pd.to_datetime(df["Last_Active_Date"])

    # Fill missing Avg_Order_GBP (e.g. CUS006) using spend / transactions.
    missing = df["Avg_Order_GBP"].isna() & (df["Transactions"] > 0)
    df.loc[missing, "Avg_Order_GBP"] = (df["Total_Spend_GBP"] / df["Transactions"]).round(2)

    # Fix entry typos where spend is over 10x expected (e.g. CUS008: 99000 to 990).
    expected = df["Transactions"] * df["Avg_Order_GBP"]
    df["Total_Spend_GBP"] = df["Total_Spend_GBP"].where(df["Total_Spend_GBP"] <= expected * 10, expected).round(2)

    # Use latest active date in the file as snapshot date.
    snapshot = df["Last_Active_Date"].max()
    df["tenure_days"] = (snapshot - df["Signup_Date"]).dt.days
    df["days_since_active"] = (snapshot - df["Last_Active_Date"]).dt.days

    # Target: inactive over 90 days (days_since_active stays out of features to avoid leakage).
    df["churn_risk"] = (df["days_since_active"] > 90).astype(int)
    return df
