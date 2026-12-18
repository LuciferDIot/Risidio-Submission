# Customer Churn Risk and LLM Reporting Pipeline

This project cleans `customer_transactions.csv`, trains a small scikit-learn churn model, sends the scores to Gemini for structured JSON summaries, and saves `report.json` and `report.html`.

## Files

- `notebooks/01_eda_and_experiments.ipynb`: Data checks, plots, model comparison, clustering, and saving `models/churn_pipeline.joblib`.
- `models/`: Saved scikit-learn pipeline (`churn_pipeline.joblib`) and its 5-fold CV metrics (`model_metrics.json`).
- `src/data/`: Loads the CSV, fixes missing or outlier spend values, and builds input features.
- `src/ml/`: Loads the saved `churn_pipeline.joblib` and scores each customer without retraining.
- `src/llm/`: Holds Pydantic output schemas and calls Gemini (`gemini-3.5-flash-lite`).
- `src/reporting/`: Combines model numbers and AI summaries into `report.json`, `report.html`, and the web UI views.
- `main.py`: Runs the full pipeline from the terminal.
- `app.py`: Simple FastAPI page to view the CSV, upload a file, run the pipeline, and check reports in a browser.
- `NOTES.md`: Short notes on data fixes, assumptions, and model choices.
- `report.json` and `report.html`: Generated sample outputs.
- `bonus/`: Optional Unreal metadata answers (`answers.md`), package (`implementation/`), and console runner (`main.py`).

## Setup

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Windows PowerShell
   .venv\Scripts\Activate.ps1
   # macOS or Linux
   source .venv/bin/activate
   ```

2. Install the packages:

   ```bash
   pip install -r requirements.txt
   ```

3. Add your API key in `.env` (keep keys out of source files):

   ```bash
   cp .env.example .env
   ```

   Open `.env` and add:
   - `GEMINI_API_KEY=your_gemini_api_key_here` (or `LLM_API_KEY`)
   - Optional: `GEMINI_MODEL=gemini-3.5-flash-lite`

## How to Run

### Browser UI

```bash
python app.py
```

Go to `http://127.0.0.1:8000` to view the CSV preview, upload another CSV if needed, run the pipeline, and open `report.html` or `report.json`.

### Terminal Run

```bash
python main.py
```

This creates `report.json` and `report.html` in the main folder. To test data cleaning and ML scoring without calling Gemini, run:

```bash
python main.py --dry-run
```

### Optional Bonus Tool

```bash
python bonus/main.py
```
