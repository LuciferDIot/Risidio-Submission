# Approach, Assumptions and Notes

## 1. EDA Findings (`notebooks/01_eda_and_experiments.ipynb`)

Inspecting `customer_transactions.csv` (20 rows) turned up two data quality issues:
- **Missing value (`CUS006`):** `Avg_Order_GBP` is blank. Across valid rows, `Total_Spend_GBP == Transactions * Avg_Order_GBP`, so `CUS006` is imputed as `11730 / 51 = 230.0`.
- **Entry outlier (`CUS008`):** `Transactions = 9` and `Avg_Order_GBP = 110`, yet `Total_Spend_GBP` is recorded as `99000` (100x expected `990`). The loader replaces mismatches over 10x expected spend with `Transactions * Avg_Order_GBP = 990.0`.

## 2. Target and Model Selection

- **Target definition:** Inactivity relative to the latest active date (`2026-06-30`) defines `churn_risk`: `days_since_active > 90` marks `1` (9 rows) and `<= 90` marks `0` (11 rows).
- **Leakage prevention:** `days_since_active` defines the label and stays out of model features (`Transactions`, `Total_Spend_GBP`, `Avg_Order_GBP`, `Support_Tickets`, `tenure_days`, `Plan_Tier`).
- **Model comparison (5-fold StratifiedKFold CV):**
  - `LogisticRegression`: accuracy `0.75`, F1 `0.727`, ROC-AUC `0.800`
  - `DecisionTree`: accuracy `0.75`, F1 `0.700`, ROC-AUC `0.767`
  - `RandomForest`: accuracy `0.90`, F1 `0.867`, ROC-AUC `0.950`
- **Selected approach:** `RandomForestClassifier` achieved the best CV scores while staying simple. Out-of-fold probabilities are used per customer so scores stay realistic on 20 samples.

## 3. Structured LLM Flow

- `src/llm_client.py` sends the CV metrics and all 20 customer predictions to Gemini (`google-genai` `interactions.create`) with a JSON schema derived from Pydantic (`StructuredReport`).
- Responses are validated with `StructuredReport.model_validate_json(...)` so invalid JSON fails early.
- If no API key (`GEMINI_API_KEY`, `GOOGLE_API_KEY`, or `LLM_API_KEY`) is set, the script raises an error instead of faking AI text.
