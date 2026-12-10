# Capstone console

A Streamlit UI for both options of the Agentic AI (Python) capstone:

- **Knowledge assistant (RAG).** Ask questions over company documents and get
  answers that cite the source section or page, follow-ups that use the
  conversation, and a clear "I don't have that in the knowledge base" when the
  documents don't cover a question. Manage documents and re-index, and review
  hit rate@k and groundedness on a golden set.
- **Data agent (LangGraph).** Give the agent a CSV or SQLite dataset and an
  objective, then watch it plan, run read-only queries, correct itself and
  verify its numbers, inside a step limit and a token budget. It drafts a
  Markdown report and writes it only after you approve. Every run keeps its full
  step and tool-call trace, and an evaluation page reports task success and step
  efficiency.

It runs on built-in demo data out of the box, and talks to your FastAPI services
when you point it at them.

![Ask page: an answer with its cited passage highlighted beside it](docs/screenshots/ask.png)

![A data agent run waiting for approval to write its report](docs/screenshots/agent-approval.png)

## Quick start

Python 3.11 or later.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

The app opens at http://localhost:8501 using demo data. With uv instead:
`uv sync` then `uv run streamlit run streamlit_app.py`.

## Pages

| Page | What it does | Capstone requirement |
|---|---|---|
| Ask | Chat with cited answers, highlighted supporting passages, follow-ups, metadata filters, top-k, abstention | Grounded answers with source and section/page, follow-ups, filters, no fabrication |
| Knowledge base | Upload PDF, Markdown, HTML and TXT; remove documents; refresh or rebuild the index | Add, update or remove documents and re-index |
| Answer quality | Runs the golden set; hit rate@k, MRR, groundedness, citation and abstention accuracy, per-question results | 20+ golden Q/A pairs, hit rate@k and groundedness |
| New run | Dataset and schema preview, objective, step limit and token budget; live plan, phase, tool calls and token meter; approval before writes; report | Plan, act, observe, verify, finalize; typed tools; read-only access; injection defence; budgets; human approval |
| Run history | Every run with its report, trace and raw data | Full step and tool-call trace per run |
| Task success | Task success, step efficiency, failure modes, per-objective results | 10+ objectives, task success and step efficiency |
| Backend settings | Demo or live data, API URLs, timeout, token, connection check | |

## Connecting your backends

1. Implement the routes in [docs/api-contract.md](docs/api-contract.md) in your
   FastAPI services. The request and response models are in
   [ui/api/models.py](ui/api/models.py); you can import them in your API so both
   sides share one definition.
2. Point the UI at them, either on the Backend settings page or with
   environment variables (a `.env` file works too, see `.env.example`):

   ```bash
   export UI_BACKEND_MODE=live
   export RAG_API_URL=http://localhost:8000
   export AGENT_API_URL=http://localhost:8001
   streamlit run streamlit_app.py
   ```

3. On Backend settings, select **Test connections**.

To see live mode working before your services are ready, run the mock API,
which implements the whole contract on top of the demo data:

```bash
pip install -r requirements-dev.txt
uvicorn mock_api.main:app --port 8000
# in a second terminal
UI_BACKEND_MODE=live RAG_API_URL=http://localhost:8000/rag \
AGENT_API_URL=http://localhost:8000/agent streamlit run streamlit_app.py
```

On Windows PowerShell, set variables with `$env:UI_BACKEND_MODE = "live"` and
so on, or put them in `.env`.

If you'd rather call your Python code directly than over HTTP, write a class
with the methods of `RagBackend` or `AgentBackend` in
[ui/api/base.py](ui/api/base.py) and return it from `ui/state.py`.

| Variable | Default | What it sets |
|---|---|---|
| `UI_BACKEND_MODE` | `demo` | `demo` or `live` |
| `RAG_API_URL` | `http://localhost:8000` | Knowledge assistant API base URL |
| `AGENT_API_URL` | `http://localhost:8001` | Data agent API base URL |
| `UI_API_TIMEOUT` | `30` | Seconds to wait for ordinary requests |
| `UI_API_TOKEN` | not set | Sent as `Authorization: Bearer <token>` |
| `UI_DEMO_STEP_DELAY` | `0.8` | Seconds between demo agent steps |
| `UI_DEMO_LATENCY` | `0.35` | Simulated demo answer latency |

## About the demo data

Every page shows a **Demo data** badge while the built-in backends are in use.
They exist so the UI can be explored and demoed without a backend:

- The knowledge assistant searches 32 short documents of a fictional company
  with a small TF-IDF retriever and answers by quoting the best sentences. There
  is no LLM. Its evaluation numbers are real for that retriever, and the
  paraphrase questions in the golden set show where keyword matching fails.
- The data agent runs scripted scenarios against generated retail and support
  ticket data. The queries are real and read-only, so the numbers in its reports
  are correct, but the planning is scripted. The Task success page shows a fixed
  sample report.

Present your own backends' results in your capstone, not the demo's. Demo data
is shared by everyone using the running app, and Backend settings has a button
to reset it.

## Project layout

```
streamlit_app.py        entry point and navigation
ui/
  views/                one script per page
  agent_views.py        run rendering shared by New run and Run history
  api/                  contract models, backend interfaces, HTTP clients
  demo/                 demo backends, corpus, datasets, scripted agent, guardrails
  components.py         page header, status badges, error messages
  charts.py             evaluation charts (Altair)
  text.py               citation markers, passage highlighting, Markdown escaping
  theme.py              design tokens and the CSS Streamlit's theme can't express
  settings.py, state.py configuration and session state
mock_api/               FastAPI app implementing the API contract on demo data
docs/api-contract.md    routes and payloads for your backends
tests/                  pytest suite
static/fonts/           bundled fonts (SIL Open Font License)
.streamlit/config.toml  theme
```

## Tests

```bash
pip install -r requirements-dev.txt
pytest
ruff check . && ruff format --check .
```

The suite covers happy paths, edge cases and error paths: the demo backends,
the read-only SQL guard and injection scan, the HTTP clients against the mock API
(including unreachable services and responses that break the contract), and
every page through Streamlit's headless `AppTest`. GitHub Actions runs the same
checks on each push (`.github/workflows/ci.yml`).

## Design notes

- **Highlighter yellow marks what a person should check**: citation tabs in
  answers, the passage sentences that support them, and file writes waiting for
  approval. Nothing else is yellow.
- **Atkinson Hyperlegible Next and Mono** (Braille Institute) tell apart 0 and O,
  and 1, l and I. That matters in an app whose job is checking page numbers,
  figures and SQL. The fonts are bundled, so nothing loads from the internet.
- Blue-black ink for actions and headings, quiet grey surfaces, no shadows. Each
  chart has one series in ink, with a tooltip on every mark.

## More screenshots

Knowledge base with a new document waiting for re-indexing:

![Knowledge base page](docs/screenshots/knowledge-base.png)

Golden-set evaluation for the knowledge assistant:

![Answer quality page](docs/screenshots/answer-quality.png)

A finished agent run with its report:

![Completed run with report](docs/screenshots/agent-report.png)

Agent evaluation across objectives:

![Task success page](docs/screenshots/task-success.png)
