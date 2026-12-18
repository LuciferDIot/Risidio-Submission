# Approach, Assumptions and Notes

## 1. EDA Evidence (`notebooks/01_eda_and_experiments.ipynb`)

Inspecting `customer_transactions.csv` (20 rows) turned up two data quality issues backed by charts and IQR checks:
- **Missing value (`CUS006`):** `Avg_Order_GBP` is blank. All 19 other rows follow `Total_Spend_GBP == Transactions * Avg_Order_GBP` (ratio `1.0`), so `CUS006` is imputed as `11730 / 51 = 230.0`.
- **Entry outlier (`CUS008`):** On raw `Total_Spend_GBP`, `Q1 = 645.0`, `Q3 = 6072.5`, and Tukey's extreme upper fence (`Q3 + 3 * IQR`) is `22355.0`. `CUS003` (`19360`) stays below this fence and satisfies `Transactions * Avg_Order_GBP`, whereas `CUS008` (`99000`) sits above `22355.0` and breaks the accounting identity (`9 * 110 = 990`). It is replaced with `990.0`.

## 2. Target and Model Selection

- **Target cutoff (`> 90` days):** The sorted `days_since_active` plot shows two clusters separated by a 43-day gap (`43` to `86` days, median `64.5`), while `90` days represents a standard quarterly retention cutoff. Testing both in the notebook showed `90` days (11 active, 9 churn risk) yielded higher CV accuracy (`0.900` vs `0.750`) and F1 (`0.867` vs `0.653`), so `> 90` days was kept.
- **Leakage prevention:** `days_since_active` defines `churn_risk` and stays out of model features (`Transactions`, `Total_Spend_GBP`, `Avg_Order_GBP`, `Support_Tickets`, `tenure_days`, `Plan_Tier`).
- **Model comparison (5-fold StratifiedKFold CV):**
  - `LogisticRegression`: accuracy `0.75`, F1 `0.727`, ROC-AUC `0.800`
  - `DecisionTree`: accuracy `0.75`, F1 `0.700`, ROC-AUC `0.767`
  - `RandomForest`: accuracy `0.90`, F1 `0.867`, ROC-AUC `0.950`
- **Risk band thresholds (`0.4` and `0.7`):** Plotting the sorted out-of-fold probabilities shows three clear clusters (`0.000` to `0.287`, `0.440` to `0.648`, and `0.970` to `1.000`), so `0.4` and `0.7` sit directly inside the natural gaps.
- **Training vs inference:** `notebooks/01_eda_and_experiments.ipynb` handles EDA, CV evaluation, and saves the fitted scikit-learn pipeline (`models/churn_pipeline.joblib`) plus its CV metrics (`models/model_metrics.json`). `main.py` and `app.py` only run preprocessing (`src/data`) and inference (`src/ml`) on input CSVs without retraining.

## 3. Structured LLM Flow

- `src/llm_client.py` sends the CV metrics and all 20 customer predictions to Gemini (`google-genai` `interactions.create`) with a JSON schema derived from Pydantic (`StructuredReport`).
- Responses are validated with `StructuredReport.model_validate_json(...)` so invalid JSON fails early.
- If no API key (`GEMINI_API_KEY`, `GOOGLE_API_KEY`, or `LLM_API_KEY`) is set, the script raises an error instead of faking AI text.
