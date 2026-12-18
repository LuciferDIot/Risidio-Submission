# Approach, Assumptions and Notes

## 1. EDA Evidence (`notebooks/01_eda_and_experiments.ipynb`)

Checking `customer_transactions.csv` (20 rows) turned up two data issues backed by plots and IQR checks:
- **Missing value (`CUS006`):** `Avg_Order_GBP` is blank. Every other row matches `Total_Spend_GBP == Transactions * Avg_Order_GBP` (ratio `1.0`), so `CUS006` is filled in as `11730 / 51 = 230.0`.
- **Entry outlier (`CUS008`):** On raw `Total_Spend_GBP`, `Q1 = 645.0`, `Q3 = 6072.5`, and Tukey's extreme upper fence (`Q3 + 3 * IQR`) is `22355.0`. `CUS003` (`19360`) stays below this line and matches `Transactions * Avg_Order_GBP`, while `CUS008` (`99000`) sits way above `22355.0` and breaks the math (`9 * 110 = 990`). It gets replaced with `990.0`.

## 2. Target and Model Selection

- **Target cutoff (`> 90` days):** The sorted `days_since_active` chart shows two groups split by a 43 day gap (`43` to `86` days, median `64.5`), while `90` days is a common quarterly cutoff. Testing both in the notebook showed `90` days (11 active, 9 churn risk) gave better CV accuracy (`0.900` vs `0.750`) and F1 (`0.867` vs `0.653`), so I kept `> 90` days.
- **Avoiding leakage:** `days_since_active` creates `churn_risk`, so it stays out of the model features (`Transactions`, `Total_Spend_GBP`, `Avg_Order_GBP`, `Support_Tickets`, `tenure_days`, `Plan_Tier`).
- **Model comparison (5 fold StratifiedKFold CV):**
  - `LogisticRegression`: accuracy `0.75`, F1 `0.727`, ROC AUC `0.800`
  - `DecisionTree`: accuracy `0.75`, F1 `0.700`, ROC AUC `0.767`
  - `RandomForest`: accuracy `0.90`, F1 `0.867`, ROC AUC `0.950`
- **Risk cutoffs (`0.4` and `0.7`):** Plotting the sorted out of fold probabilities shows three clear groups (`0.000` to `0.287`, `0.440` to `0.648`, and `0.970` to `1.000`), so `0.4` and `0.7` sit right inside those gaps.
- **Training vs inference:** `notebooks/01_eda_and_experiments.ipynb` handles EDA, CV checks, and saves the fitted pipeline (`models/churn_pipeline.joblib`) plus its CV metrics (`models/model_metrics.json`). `main.py` and `app.py` only run cleaning (`src/data`) and scoring (`src/ml`) on input CSVs without retraining.

## 3. Structured LLM Flow

- `src/llm/client.py` sends the CV metrics and all 20 customer scores to Gemini (`google-genai` `interactions.create`) with a JSON schema built from Pydantic (`StructuredReport`).
- Outputs are checked with `StructuredReport.model_validate_json(...)` so bad JSON fails right away.
- If no API key (`GEMINI_API_KEY`, `GOOGLE_API_KEY`, or `LLM_API_KEY`) is set, the code raises an error instead of making up fake AI text.
