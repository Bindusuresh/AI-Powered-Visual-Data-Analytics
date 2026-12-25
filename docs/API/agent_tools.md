# AI Agent analytical tools API

These endpoints are the controlled analytical layer for the AI Agent
(Member 6). The LLM is given the tool schemas from `GET /api/agent/tools`,
picks a tool and arguments, and the backend executes it here. The LLM never
runs arbitrary Python or SQL, and every answer can be grounded in the returned
values or charts.

## GET /api/agent/tools

Returns the approved tools as function-calling schemas:

```json
{"tools": [{"name": "recommend_charts", "description": "...", "parameters": {...}}]}
```

## POST /api/agent/tools/call

Multipart form:

- `file`: the active dataset as CSV (required)
- `tool`: one of the tool names (required)
- `arguments`: JSON object of tool arguments (optional, default `{}`)

Responses: `200` with `{"tool": ..., "result": ...}`, `400` for bad arguments
or an unreadable CSV, `404` for an unknown tool.

## Approved tools

| Tool | What it returns |
|---|---|
| `profile_dataset` | Shape, data quality, missing values, per-column types |
| `aggregate` | One aggregate (sum, mean, count, median, min, max) over the whole table, a filtered subset, a column group or a date bucket (`metric`, `column`, `group_by`, `filters`, `date_column`, `date_bucket`, `distinct`, `sort`, `limit`) |
| `descriptive_statistics` | Mean, median, std, quartiles, skew, outliers per numeric column |
| `correlation_analysis` | Correlation matrix + strongly correlated pairs (`method`, `threshold`) |
| `domain_kpis` | KPIs and insights for the detected business domain (`domain` = auto/retail/finance/inventory/supply_chain) |
| `recommend_charts` | Recommended chart types with columns and reasons (`max_items`) |
| `build_chart` | A chart as Plotly JSON, ready to render (`chart`, `x`, `y`, `color`, `filters`) |
| `generate_insights` | Plain-language insights about the dataset |
| `available_filters` | The interactive filter controls available per column |

`aggregate` ranks grouped and bucketed rows by the aggregated value, highest first, and cuts
them to `limit` rows (default 10, max 100), so a top-N question returns the best groups. Pass
`sort` to override the direction: with `date_column` and `date_bucket`, `sort="asc"` returns the
periods chronologically for a time series. The result says which ordering it used
(`sorted_by`: `value` or `period`) and flags a shortened list (`truncated`, plus a `note`).

Example (agent answers "what were total sales in the North region?"):

```
curl -F "file=@datasets/retail/sample_sales.csv" \
     -F "tool=aggregate" \
     -F 'arguments={"metric":"sum","column":"Sales","filters":{"Region":["North"]}}' \
     http://localhost:8000/api/agent/tools/call
```

Example (agent answers "what is the monthly revenue trend?" with a real chart):

```
curl -F "file=@datasets/retail/sample_sales.csv" \
     -F "tool=build_chart" \
     -F 'arguments={"chart":"bar","x":"Category","y":"Sales"}' \
     http://localhost:8000/api/agent/tools/call
```

Implementation: `modules/visualization/agent_tools.py` (registry and safe
dispatcher), `backend/app/api/agent_tools.py` (endpoints). Tests:
`tests/test_agent_tools.py`.
