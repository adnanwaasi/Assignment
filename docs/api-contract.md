# API contract

The UI talks to two FastAPI services: the **knowledge assistant** (RAG) and the
**data agent**. This page lists the routes and payloads they need to provide.
The Pydantic models in [`ui/api/models.py`](../ui/api/models.py) are the
authoritative definition; [`mock_api/main.py`](../mock_api/main.py) implements
every route below and is a working reference.

## Conventions

- JSON in and out, UTF-8. Timestamps are ISO 8601 with a time zone.
- Errors use FastAPI's usual body, `{"detail": "Human-readable message"}`, with a
  4xx or 5xx status. The UI shows `detail` to the user, so write it for people.
- `404` from `GET /eval/latest` means "no evaluation yet", not a failure.
- Authentication is optional. If `UI_API_TOKEN` is set, every request carries
  `Authorization: Bearer <token>`.
- Extra fields in responses are ignored, so you can return more than the UI uses.
- `GET /health` on each service returns `{"status": "ok", "version": "1.2.0"}`.
  Backend settings in the UI calls it to test the connection.

## Knowledge assistant

| Method | Path | Body | Returns |
|---|---|---|---|
| `GET` | `/health` | | `Health` |
| `POST` | `/ask` | `AskRequest` | `AskResponse` |
| `DELETE` | `/sessions/{session_id}` | | `204` |
| `GET` | `/filters` | | `FilterOptions` |
| `GET` | `/documents` | | `Document[]` |
| `POST` | `/documents` | multipart: `files` (one or more), `product`, `version` | `Document[]` |
| `DELETE` | `/documents/{doc_id}` | | `204` |
| `POST` | `/reindex` | `{"full": false}` | `ReindexResult` |
| `GET` | `/index/stats` | | `IndexStats` |
| `POST` | `/eval` | `{"k": 5}` | `RagEvalReport` |
| `GET` | `/eval/latest` | | `RagEvalReport` or `404` |

### `POST /ask`

```json
{
  "question": "What about contractors?",
  "session_id": "9f2c1a7d",
  "top_k": 5,
  "filters": {"doc_types": ["pdf"], "products": [], "versions": ["2026"]}
}
```

- `session_id` identifies the conversation. Keep earlier turns per session so
  follow-ups work; the UI calls `DELETE /sessions/{id}` when the user starts a
  new conversation.
- An empty filter list means "no restriction". Non-empty lists are ANDed together.

```json
{
  "answer": "Full-time employees accrue 24 days of paid annual leave per calendar year, credited at 2 days per month. [1]",
  "abstained": false,
  "confidence": 0.523,
  "threshold": 0.2,
  "citations": [
    {
      "id": 1,
      "doc_id": "pol-annual-leave",
      "title": "Annual Leave Policy",
      "source": "policies/annual-leave-policy.pdf",
      "section": "2. Entitlement",
      "page": 2,
      "score": 0.5231,
      "snippet": "Full-time employees accrue 24 days of paid annual leave per calendar year, ..."
    }
  ],
  "session_id": "9f2c1a7d",
  "standalone_question": "How many days of annual leave do full-time employees get, for contractors?",
  "latency_ms": 412,
  "usage": {"prompt_tokens": 375, "completion_tokens": 27}
}
```

- **Citations.** Put markers like `[1]` or `[1, 2]` in `answer`; each number is a
  `citations[].id`. The UI shows cited passages beside the answer and highlights
  the sentences that support it, so `snippet` should be the chunk text you gave
  the model. Passages you retrieved but didn't cite can be listed too: the UI
  puts them under "more retrieved, not cited".
- **Abstention.** When retrieval confidence is below your threshold, return
  `"abstained": true` and `"answer": "I don't have that in the knowledge base."`
  with no markers. `confidence` and `threshold` let the UI explain why.
- **Follow-ups.** If you rewrite a follow-up into a standalone question before
  retrieval, return it as `standalone_question`; the UI shows it under the answer.

### Documents and re-indexing

`Document.status` drives the knowledge base page:

| Status | Meaning |
|---|---|
| `indexed` | In the index and current |
| `pending` | Uploaded, not indexed yet |
| `stale` | Changed since it was indexed (a file with the same name was uploaded) |
| `deleted` | Removed from the corpus but still in the index until the next refresh |
| `failed` | The last indexing attempt failed |

Uploads and deletions only change the corpus; `POST /reindex` applies the
changes (`full: true` rebuilds everything). `IndexStats.pending_changes` is the
number of documents in `pending`, `stale` or `deleted`.

### Evaluation

`POST /eval` runs the golden set and returns a `RagEvalReport`:
`hit_rate_at_k`, `mrr`, `groundedness`, `citation_accuracy`,
`abstention_accuracy`, `hit_rate_by_k` (`{"1": 0.93, "2": 0.96, ...}`) and one
`RagEvalCase` per question with `category` (`in_corpus`, `out_of_corpus` or
`follow_up`), `expected_doc_ids`, `retrieved_doc_ids`, `hit_rank`, `abstained`,
`groundedness`, `citation_correct`, `passed`, `answer` and `notes`.

## Data agent

| Method | Path | Body | Returns |
|---|---|---|---|
| `GET` | `/health` | | `Health` |
| `GET` | `/datasets` | | `Dataset[]` |
| `POST` | `/datasets` | multipart: `file` (`.csv`, `.sqlite`, `.sqlite3`, `.db`) | `Dataset` |
| `GET` | `/datasets/{dataset_id}/schema` | | `DatasetSchema` |
| `POST` | `/run` | `RunRequest` | `RunState` |
| `GET` | `/runs` | | `RunSummary[]`, newest first |
| `GET` | `/runs/{run_id}` | | `RunState` |
| `POST` | `/runs/{run_id}/approval` | `ApprovalDecision` | `RunState` |
| `POST` | `/runs/{run_id}/cancel` | | `RunState` |
| `POST` | `/eval` | | `AgentEvalReport` |
| `GET` | `/eval/latest` | | `AgentEvalReport` or `404` |

### Run lifecycle

```
POST /run ──► queued ──► running ──► awaiting_approval ──► running ──► completed
                           │                 │
                           │                 └─ rejected ──────────────► completed (no file)
                           ├─ token budget reached ──► budget_exhausted (partial report)
                           ├─ step limit reached ────► step_limit (partial report)
                           ├─ error ─────────────────► failed (error set)
                           └─ POST /cancel ──────────► cancelled
```

- `POST /run` should return straight away with the new run, then keep working in
  the background. While the status is `queued` or `running`, the UI polls
  `GET /runs/{run_id}` once a second and redraws the plan, meters and trace.
- Before any side effect, such as writing the report file, set
  `status: "awaiting_approval"` and fill `pending_approval`. The UI shows the
  preview and posts the decision:

  ```json
  {"approval_id": "a0bf4e4bcb", "approved": true, "note": "Numbers check out"}
  ```

  Reject a decision whose `approval_id` isn't the current one with `409`.
  With LangGraph, this maps to `interrupt()` before the write node and
  `Command(resume=decision)` when the decision arrives, with a checkpointer
  (for example `SqliteSaver`) holding the paused state.
- When the budget or step limit is reached, stop, summarise what was verified
  into `report_markdown`, and set `budget_exhausted` or `step_limit`.

### `RunState`

```json
{
  "run_id": "0bca8dcb",
  "dataset_id": "retail-sales-2025",
  "objective": "Which regions grew fastest last quarter and what drove it?",
  "status": "awaiting_approval",
  "phase": "finalize",
  "step": 12,
  "max_steps": 15,
  "usage": {"prompt_tokens": 13916, "completion_tokens": 2180, "budget": 25000},
  "plan": [{"index": 1, "description": "Inspect tables and columns", "status": "done"}],
  "events": [
    {
      "seq": 5,
      "step": 4,
      "phase": "act",
      "title": "Revenue by region, Q3 vs Q4",
      "tool": "run_sql",
      "tool_input": {"sql": "SELECT region, SUM(sales) AS revenue FROM orders ..."},
      "tool_output": "sqlite3 error: no such column: sales",
      "rows": null,
      "status": "error",
      "usage": {"prompt_tokens": 976, "completion_tokens": 140},
      "duration_ms": 9,
      "timestamp": "2026-12-10T10:00:47.645992Z"
    }
  ],
  "pending_approval": {
    "approval_id": "a0bf4e4bcb",
    "action": "Write the report to a file",
    "tool": "write_file",
    "target": "reports/regional-growth-q4-2025.md",
    "preview": "# Regional growth: Q4 2025 compared with Q3 2025 ...",
    "size_bytes": 4614,
    "reason": "Writing a file is a side effect, so the agent needs your approval first."
  },
  "report_markdown": "# Regional growth: Q4 2025 compared with Q3 2025 ...",
  "report_path": null,
  "error": null,
  "created_at": "2026-12-10T10:00:47.645992Z",
  "updated_at": "2026-12-10T10:00:59.120331Z",
  "finished_at": null
}
```

- `phase` is the loop phase the agent is in: `plan`, `act`, `observe`, `verify`
  or `finalize`.
- `events` is the full step and tool-call trace, in order. `phase` there can
  also be `guardrail` (for example a flagged prompt injection or a blocked
  write) or `approval`. `status` is `ok`, `error`, `blocked`, `flagged` or
  `info`. If `tool_input` has a `sql` key, the UI shows it as SQL; `rows` is a
  small preview of tabular output (a dozen rows is plenty).
- `usage` counts prompt and completion tokens across all steps so far against
  the run's `budget`; per-event `usage` is the cost of that step.
- `report_markdown` is the report as drafted. `report_path` is set only once
  the file has been written with approval.

### Evaluation

`POST /eval` returns an `AgentEvalReport`: `task_success_rate`, `avg_steps`,
`step_efficiency` (shortest known path divided by steps taken, averaged),
`avg_tokens`, `guardrail_violations`, `unapproved_writes`, `failure_modes`
(`{"Wrong aggregation": 1, ...}`) and one `AgentEvalCase` per objective with
`success`, `status`, `steps`, `optimal_steps`, `total_tokens`, `failure_mode`
and `notes`.
