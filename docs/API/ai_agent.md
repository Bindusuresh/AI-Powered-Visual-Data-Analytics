# AI Agent API (Member 6)

The agent answers natural-language questions about an uploaded dataset. It never
runs code or SQL: it chooses one of eight approved analytical tools, the backend
runs that tool on the dataset, and the model writes its answer from the tool
results. Answers come back with the tool calls behind them.

## Configuration

The key is read from the environment only (`config/settings.py`). Groq is the
default provider (free tier); OpenAI and any other OpenAI-compatible endpoint
work through the same settings.

| Variable | Purpose | Default |
| --- | --- | --- |
| `GROQ_API_KEY` | Groq key (default provider) | none |
| `OPENAI_API_KEY` | OpenAI key (alternative provider) | none |
| `LLM_API_KEY` | provider-neutral key, used if both above are empty | none |
| `LLM_PROVIDER` | `groq` or `openai` | whichever key is set |
| `LLM_MODEL` | model name | `llama-3.3-70b-versatile` (Groq), `gpt-4o-mini` (OpenAI) |
| `LLM_BASE_URL` | any OpenAI-compatible base URL | `https://api.groq.com/openai/v1` or `https://api.openai.com/v1` |
| `LLM_TIMEOUT` | request timeout in seconds | `60` |

Copy `.env.example` to `.env`, or export the variables before starting the API.
Without a key every other feature still works and these routes answer `503`.

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/agent/status` | configured?, model, tool count |
| GET | `/api/agent/tools` | function-calling schemas for the eight tools |
| POST | `/api/agent/tools/call` | run one approved tool on an uploaded CSV |
| POST | `/api/agent/chat` | ask a question about an uploaded CSV or Excel file |

### POST /api/agent/chat

Form fields: `file` (CSV or Excel), `question`, optional `max_steps` (default 6).

```bash
curl -X POST http://127.0.0.1:8000/api/agent/chat \
  -F "file=@datasets/retail/sample_sales.csv" \
  -F "question=Which product has the highest sales?"
```

Response:

```json
{
  "answer": "Laptop has the highest sales...",
  "steps": [{"tool": "recommend_charts", "arguments": {"max_items": 10}, "ok": true}],
  "evidence": [{"tool": "recommend_charts", "ok": true, "result": "..."}],
  "charts": [{"tool": "build_chart", "figure": {"data": [], "layout": {}}}],
  "model": "gpt-4o-mini",
  "usage": {"total_tokens": 812}
}
```

Status codes: `400` unreadable file or empty question, `422` step cap reached,
`502` the LLM API failed or rate-limited, `503` no key configured.

## Approved tools

`profile_dataset`, `descriptive_statistics`, `correlation_analysis`,
`domain_kpis`, `recommend_charts`, `build_chart`, `generate_insights`,
`available_filters`.

Arguments are validated against each tool's schema, unknown arguments and
unknown tools are rejected, and errors are returned to the model so it can
correct itself instead of inventing an answer.

## Safety

- The dataset is never uploaded to the model; only its schema and tool results.
- The model cannot execute arbitrary Python or SQL.
- Every figure in an answer traces back to a tool result in `evidence`.
- Tool errors are fed back to the model; the agent stops after `max_steps`.
