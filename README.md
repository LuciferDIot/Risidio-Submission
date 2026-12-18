# Customer Churn Risk and LLM Reporting Pipeline

This project cleans `customer_transactions.csv`, scores churn risk with a saved scikit learn pipeline, sends those scores to Gemini for structured JSON summaries, and writes `report.json` and `report.html`.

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

3. Add your API key to `.env` (never put API keys straight into code):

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

Open `http://127.0.0.1:8000` in your browser. From there you can preview `customer_transactions.csv`, upload another CSV if you want, click **Run ML and Gemini Pipeline**, and check `report.html` or `report.json` right on the page.

### Step 2: Run from the Terminal (`main.py`)

```bash
python main.py
```

This cleans the CSV, loads the saved ML pipeline, calls Gemini, and saves `report.json` and `report.html` in the root folder. If you want to test cleaning and scoring without calling Gemini, run:

```bash
python main.py --dry-run
```

### Optional: Run the Bonus Console Tool (`bonus/main.py`)

```bash
python bonus/main.py
```

Use the menu in the terminal to pick a team role (`art`, `camera`, `dev`) and output view (`all`, `groups`, `unused`, `missing`, `summary`), go back (`b`), or exit (`q`).

## 3. Reading the Outputs (`report.json` and `report.html`)

Both `report.json` and `report.html` put the ML scores and Gemini notes together:
- `model_metrics`: 5 fold cross validation scores (`accuracy`, `f1`, `roc_auc`) from the trained `RandomForestClassifier`.
- `overall_summary`: Short overview across all customers written by Gemini.
- `customers`: List sorted from highest to lowest `churn_probability` (`0.00` to `1.00`), with `risk_level` (`high` >= `0.70`, `medium` `0.40` to `0.69`, `low` < `0.40`), `ai_summary`, and `action`.

## 4. Project Structure

- `notebooks/01_eda_and_experiments.ipynb`: Explores the data, checks outliers and cluster gaps, compares models, and saves the trained pipeline to `models/`.
- `models/`: Saved pipeline (`churn_pipeline.joblib`) and CV metrics (`model_metrics.json`) loaded at inference time.
- `src/data/`: Loads the CSV, checks columns, fixes missing or outlier spend values, and adds `tenure_days`.
- `src/ml/`: Loads `models/churn_pipeline.joblib` and scores customers without retraining.
- `src/llm/`: Holds the Pydantic JSON schemas and calls Gemini (`gemini-3.5-flash-lite`).
- `src/reporting/`: Writes `report.json`, `report.html`, and builds the FastAPI pages.
- `app.py` and `main.py`: Browser UI and terminal entry points.
- `NOTES.md`: Short notes on the EDA checks, assumptions, and design decisions.
- `bonus/`: Optional Unreal metadata answers (`answers.md`), package (`implementation/`), and console tool (`main.py`).
