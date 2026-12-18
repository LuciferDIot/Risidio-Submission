# Customer Churn Risk and LLM Reporting Pipeline

This project cleans `customer_transactions.csv`, scores churn risk using a trained scikit-learn pipeline, sends the scores to Gemini for structured JSON summaries, and writes `report.json` and `report.html`.

## 1. Setup

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Windows PowerShell
   .venv\Scripts\Activate.ps1
   # macOS or Linux
   source .venv/bin/activate
   ```

2. Install the required packages:

   ```bash
   pip install -r requirements.txt
   ```

3. Set up your API key in `.env` (never hardcode keys in source files):

   ```bash
   cp .env.example .env
   ```

   Open `.env` and add your Gemini key:
   - `GEMINI_API_KEY=your_gemini_api_key_here` (or `LLM_API_KEY`)
   - Optional: `GEMINI_MODEL=gemini-3.5-flash-lite`

## 2. How to Run

### Step 1: Run the Browser UI (`app.py`)

```bash
python app.py
```

Open `http://127.0.0.1:8000` in your browser. From there you can preview `customer_transactions.csv`, upload a different CSV if needed, click **Run ML and Gemini Pipeline**, and view `report.html` or `report.json` on the same page.

### Step 2: Run from the Terminal (`main.py`)

```bash
python main.py
```

This runs data cleaning, loads the saved ML pipeline, calls Gemini, and saves `report.json` and `report.html` in the main folder. To test data cleaning and model scoring without calling Gemini, run:

```bash
python main.py --dry-run
```

### Optional: Run the Bonus Console Tool (`bonus/main.py`)

```bash
python bonus/main.py
```

Follow the console menu to pick a team role (`art`, `camera`, `dev`) and output view (`all`, `groups`, `unused`, `missing`, `summary`), go back (`b`), or exit (`q`).

## 3. Reading the Outputs (`report.json` and `report.html`)

Both `report.json` and `report.html` combine the ML numbers and Gemini text:
- `model_metrics`: 5-fold cross-validation scores (`accuracy`, `f1`, `roc_auc`) from the trained `RandomForestClassifier`.
- `overall_summary`: Short portfolio summary written by Gemini.
- `customers`: List sorted from highest to lowest `churn_probability` (`0.00` to `1.00`), showing `risk_level` (`high` >= `0.70`, `medium` `0.40` to `0.69`, `low` < `0.40`), `ai_summary`, and `action`.

## 4. Project Structure

- `notebooks/01_eda_and_experiments.ipynb`: Explores the data, checks outliers and cluster gaps, compares models, and saves the trained pipeline to `models/`.
- `models/`: Saved scikit-learn pipeline (`churn_pipeline.joblib`) and CV metrics (`model_metrics.json`) used for inference.
- `src/data/`: Loads the CSV, validates columns, fixes missing/outlier spend values, and builds input features.
- `src/ml/`: Loads `models/churn_pipeline.joblib` and scores customers without retraining.
- `src/llm/`: Holds Pydantic JSON schemas and calls Gemini (`gemini-3.5-flash-lite`).
- `src/reporting/`: Writes `report.json`, `report.html`, and renders the FastAPI web pages.
- `app.py` and `main.py`: Browser UI and terminal entry points.
- `NOTES.md`: Short notes on EDA evidence, assumptions, and design choices.
- `bonus/`: Optional Unreal metadata answers (`answers.md`), package (`implementation/`), and console runner (`main.py`).
