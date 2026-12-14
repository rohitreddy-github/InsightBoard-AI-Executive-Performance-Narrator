# InsightBoard AI – Executive Performance Narrator

Turn a raw KPI CSV into a board-ready executive report: cleaned time series, statistically detected anomalies, auto-generated charts, and an AI-written narrative with recommended actions.

**Live demo:** https://insight-board-ai-executive-performa.vercel.app/

![Python](https://img.shields.io/badge/Python-3.12-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688) ![Tests](https://img.shields.io/badge/tests-45%20passing-brightgreen) ![Deploy](https://img.shields.io/badge/deployed-Vercel-black)

---

## Why

Analytics teams spend hours every reporting cycle turning dashboards into leadership commentary. InsightBoard automates that step while keeping the numbers trustworthy: all statistics and anomaly flags are computed deterministically in Pandas, and the LLM only writes the narrative around proven facts. This keeps the model from inventing numbers.

## Features

- **CSV ingestion with a strict data contract:** long-format `date, metric_name, value`, validated with Pydantic
- **Preprocessing:** date normalization, duplicate removal, missing-value handling (`drop`, `forward_fill`, `interpolate`), weekly or monthly aggregation
- **Deterministic anomaly detection:** rolling z-score with configurable threshold and window, with HIGH/MEDIUM/LOW severity
- **Correlation analysis:** Pearson correlation between metrics, strong-pair and lagged-correlation detection
- **Automated charts:** Matplotlib trend and dashboard charts rendered in memory and returned as Base64
- **Multimodal LLM narration:** OpenAI (Responses API) or Google Gemini, with the charts sent alongside the statistics
- **Structured output:** the narrative is returned as validated JSON (executive summary, trend narrative, anomaly commentary, recommended actions)
- **Executive personas:** CFO, COO, CRO, analyst or operations framing
- **Resilience:** retries with exponential backoff, timeouts and graceful fallback to a deterministic mock narrator
- **Web UI:** single-page HTML/CSS/JS frontend served by FastAPI
- **Deployment:** Vercel (serverless), Docker multi-stage image and Docker Compose

## Architecture

```text
CSV upload
   │
   ▼
Ingestion & validation ──► Preprocessing (clean, impute, aggregate)
   │
   ▼
KPI analytics ──► Anomaly detection (rolling z-score) ──► Correlation analysis
   │
   ▼
Visualization (Matplotlib → Base64)
   │
   ▼
Prompt assembly (persona + statistics + anomalies + charts)
   │
   ▼
LLM inference (OpenAI / Gemini / mock) ──► JSON schema validation
   │
   ▼
Executive report (API response + web UI)
```

## Tech stack

| Layer | Tools |
| --- | --- |
| API | FastAPI, Uvicorn, Pydantic v2 |
| Data | Pandas, NumPy |
| Charts | Matplotlib |
| LLM | OpenAI SDK, Google GenAI SDK, Tenacity |
| Frontend | HTML, CSS, vanilla JavaScript |
| Testing | Pytest |
| Deployment | Vercel, Docker, Docker Compose |

## Quick start

```powershell
git clone https://github.com/rohitreddy-github/InsightBoard-AI-Executive-Performance-Narrator.git
cd InsightBoard-AI-Executive-Performance-Narrator

python -m venv .venv
.venv\Scripts\Activate.ps1        # Linux/macOS: source .venv/bin/activate

pip install -e .[dev]
Copy-Item .env.example .env        # Linux/macOS: cp .env.example .env

python -m uvicorn app.main:app --reload
```

Open http://localhost:8000/ for the UI or http://localhost:8000/docs for the interactive API docs.

### Run tests

```powershell
pytest
```

## Configuration

Without an API key the app runs with the deterministic mock narrator. To use a real model, set these in `.env` (or in your hosting provider's environment variables):

```text
# Gemini
INSIGHTBOARD_DEFAULT_LLM_PROVIDER=gemini
INSIGHTBOARD_GEMINI_API_KEY=your_key
INSIGHTBOARD_GEMINI_MODEL=gemini-2.5-flash

# or OpenAI
INSIGHTBOARD_DEFAULT_LLM_PROVIDER=openai
INSIGHTBOARD_OPENAI_API_KEY=your_key
INSIGHTBOARD_OPENAI_MODEL=gpt-4.1-mini
```

Never commit `.env`. It is already in `.gitignore`.

## Input format

```csv
date,metric_name,value
2025-01-06,revenue,10250.40
2025-01-06,orders,42
2025-01-13,revenue,11870.15
2025-01-13,orders,47
```

Sample datasets are included: `large_sales_data.csv`, `large_sales_data_transformed.csv` and `tests/fixtures/`.

## API

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/` | Web UI |
| GET | `/api/v1/health` | Health check |
| POST | `/api/v1/reports/generate` | Generate an executive report |
| GET | `/api/v1/contracts/input-schema` | Input CSV contract |
| GET | `/api/v1/contracts/workflow` | Processing workflow definition |

`POST /api/v1/reports/generate` takes multipart form fields:

| Field | Required | Values |
| --- | --- | --- |
| `csv_file` | yes | CSV file |
| `report_title` | no | string |
| `aggregation_granularity` | no | `weekly`, `monthly` |
| `missing_value_strategy` | no | `drop`, `forward_fill`, `interpolate` |
| `persona` | no | `cfo`, `coo`, `cro`, `analyst`, `operations` |
| `chart_image` | no | image file for multimodal explanation |

Example:

```bash
curl -X POST https://insight-board-ai-executive-performa.vercel.app/api/v1/reports/generate \
  -F "csv_file=@large_sales_data.csv" \
  -F "aggregation_granularity=monthly" \
  -F "persona=cfo"
```

The response includes `executive_summary`, `trend_narrative`, `anomaly_commentary`, `recommended_actions`, `metric_snapshots`, `preprocessing_summary` and `chart_base64`.

## Deployment

### Vercel

The repo is Vercel-ready: `app/main.py` exposes the FastAPI `app`, and `vercel.json` sets a 60 s function timeout for LLM calls. Import the repository in Vercel, add the LLM environment variables, and deploy.

### Docker

```powershell
docker build -t insightboard-ai .
docker run --env-file .env -p 8000:8000 insightboard-ai
```

or

```powershell
docker compose up --build
```

## Project structure

```text
app/
  api/          FastAPI routes (health, reports, contracts)
  core/         settings and logging
  models/       Pydantic schemas
  prompts/      persona system prompts and context templates
  services/     ingestion, analytics, anomaly, correlation, visualization,
                prompt engineering, LLM clients, narrative, pipeline
  static/       web UI (index.html, styles.css, app.js)
docs/           architecture and data-contract notes
tests/          pytest suite and fixtures
```

## Known limitations

- Trend direction is not yet metric-aware: an increase in a "lower is better" KPI (e.g. cancellation rate, churn, cost) can be described as positive momentum.
- Reports are not persisted; each request is stateless.
- No authentication on the public demo.

## Author

**Rohit Nagendra Reddy Chinta**: [GitHub](https://github.com/rohitreddy-github/) · [Portfolio](https://rohit-chinta.vercel.app) · [LinkedIn](https://www.linkedin.com/in/rohit-reddy-27626b392/)
