# Customer Churn Risk and LLM Reporting Pipeline

An end-to-end Python pipeline that cleans `customer_transactions.csv`, trains a scikit-learn churn model, sends predictions to Gemini (`google-genai`) for structured JSON summaries, and writes `report.json` and `report.html`.

## Project Structure

- `notebooks/01_eda_and_experiments.ipynb`: Exploratory data analysis, cleaning checks, and 5-fold CV model comparison.
- `src/data_loader.py`: Loads CSV data, fixes `CUS006` and `CUS008`, and builds features.
- `src/model.py`: Trains `RandomForestClassifier` with 5-fold CV and scores each customer.
- `src/llm_client.py`: Calls Gemini Interactions API (`gemini-3.5-flash-lite`) with a Pydantic JSON schema.
- `src/report_writer.py`: Merges ML scores and AI text into `report.json` and `report.html`.
- `main.py`: CLI entry point for one-shot runs.
- `app.py`: Minimal FastAPI web UI to preview CSV inputs, upload files, run the pipeline, and view reports in a browser.
- `bonus/`: Optional Unreal metadata tooling answers (`answers.md`) and read-only view script (`costume_art_view.py`), kept separate since it is an optional bonus task.
- `tests/test_pipeline.py`: Automated unit and route tests.

## Setup

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Configure environment variables (never hardcode API keys):

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and set:
   - `GEMINI_API_KEY=your_gemini_api_key_here` (or `LLM_API_KEY`)
   - Optional: `GEMINI_MODEL=gemini-3.5-flash-lite`

## How to Run

### Option 1: Interactive Browser UI

```bash
python app.py
```

Open `http://127.0.0.1:8000` in a browser to inspect the CSV input, optionally upload a new CSV, click **Run ML and Gemini Pipeline**, and view `report.html` and `report.json`.

### Option 2: CLI Pipeline

```bash
python main.py
```

This generates `report.json` and `report.html` in the project root. Use `python main.py --dry-run` to test ML scoring without calling Gemini.

### Run tests

```bash
pytest
```

### Run the optional bonus script

```bash
python bonus/costume_art_view.py
```
