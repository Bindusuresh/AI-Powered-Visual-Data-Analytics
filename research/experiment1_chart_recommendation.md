# Experiment 1 - Intelligent Visualization: Chart Recommendation Quality

Milestone 3, Member 5 (Intelligent Analytics and Visualization). This document
records the method and results of Experiment 1 from the Milestone 3 plan, so
they can be reused directly in the evaluation section of the final report and
the research paper.

## 1. Objective

Measure how suitable the platform's automatic chart recommendations are for
realistic analytical questions, compared with:

- **Baseline (default chart):** the naive bar chart of the first categorical
  column against the first numeric column - what a user gets without
  recommendations.
- **Milestone 2 recommender:** the previous, single-pass version of the chart
  recommender.
- **Milestone 3 recommender:** the current ranked recommender
  (`modules/visualization/chart_recommender.py`).

## 2. Method

### 2.1 Task set

Twenty analytical tasks (five per domain) were written from the business
questions the platform targets, covering trends, comparisons, distributions,
relationships and correlation overviews. Each task defines the suitable chart
type(s) and, where the question needs them, the columns the chart must use.
The full task set is in
`research/benchmark_results/experiment1_chart_recommendation_tasks.csv`.

Example tasks:

- Retail: "Which products have the highest or lowest sales?" (bar, Product vs Sales)
- Finance: "What is the daily trend of transaction amounts?" (line, date vs amount)
- Inventory: "How many records fall in each stock status?" (bar/pie, Stock_Status)
- Supply Chain: "Is freight cost related to shipment distance?" (scatter)

### 2.2 Datasets

The four sample datasets shipped with the platform (`datasets/retail`,
`datasets/finance`, `datasets/inventory`, `datasets/supply_chain`), 20-200
rows each.

### 2.3 Procedure

For each domain, the recommender produces its top 10 recommendations
(`recommend_charts`, default settings). A recommendation is **suitable** for a
task when the chart type matches one of the suitable types and the chosen
columns answer the question (scatter pairs are accepted in either order). The
same suitability check scores the default-chart baseline. Suitability was
judged against the fixed task definitions, not by the recommender's author.

### 2.4 Metrics

- **Top-1 / Top-3 / Top-5 suitability:** a suitable chart appears in the first
  1 / 3 / 5 recommendations.
- **Top-10 coverage:** a suitable chart appears anywhere in the 10 shown.
- **MRR:** mean reciprocal rank of the first suitable recommendation.
- **Recommendation time:** wall-clock time to produce the 10 recommendations.

Reproduce with:

```
python -m modules.visualization.chart_evaluation
```

Outputs land in `research/benchmark_results/` (per-task CSVs and a JSON
summary). Regression guards live in `tests/test_chart_evaluation.py`.

## 3. Results

### 3.1 Overall (20 tasks)

| Arm | Top-1 | Top-3 | Top-5 | Top-10 coverage | MRR |
|---|---|---|---|---|---|
| Default chart (baseline) | 10%* | - | - | - | - |
| Milestone 2 recommender | 10% | 10% | 15% | 30% | 0.131 |
| Milestone 3 recommender | 10% | 25% | **40%** | **75%** | 0.243 |

\* the default chart is a single chart, so "suitable" is binary per task.

### 3.2 Per domain, Milestone 3 recommender

| Domain | Top-1 | Top-3 | Top-5 | Top-10 coverage | MRR |
|---|---|---|---|---|---|
| Finance | 20% | 60% | 80% | 100% | 0.435 |
| Retail | 20% | 40% | 60% | 80% | 0.375 |
| Inventory | 0% | 0% | 0% | 60% | 0.074 |
| Supply Chain | 0% | 0% | 20% | 60% | 0.089 |

Recommendation time: 7-17 ms per dataset on a developer machine - negligible
inside an interactive workflow.

## 4. Findings

1. **The recommender clearly beats the default chart.** A fixed bar chart
   answers only 10% of the tasks; a suitable recommendation is in the top 5
   for 40% of tasks and somewhere in the 10 shown for 75%.
2. **Ranking changes matter more than new chart types.** The Milestone 2
   recommender already generated most suitable charts but buried them (30%
   coverage). Interleaving chart families, treating CSV date strings as
   temporal, treating 0/1 flags as categories, and ranking scatter pairs by
   correlation raised coverage to 75% without changing the chart catalogue.
3. **Remaining mismatches are column-selection problems, not chart-type
   problems.** All five tasks with no suitable recommendation ask about a
   specific column that is not among the first few numeric columns (e.g.
   `Closing_Stock`, `Delivery_Days`, `Units_Sold`). A heuristic ranking cannot
   know which measure a question is about. This is exactly the gap the AI
   Agent integration closes: the agent understands the question and calls
   `build_chart` with the right columns through the controlled tool layer
   (`/api/agent/tools`, Member 5 × Member 6 work).
4. **Domains with a date column and few numeric measures (finance) score
   best; measure-heavy domains (inventory, supply chain) are hardest**, which
   is where question-aware selection helps most.

## 5. Limitations and next steps

- Suitability is judged against a fixed task set defined by the team; the
  Milestone 3 plan also calls for user preference and task completion time,
  which belong to the usability study (Member 7's protocol).
- Task expectations should be reviewed by the team before the results are
  cited externally.
- Next technical step: use the task set as the test bed for the AI Agent's
  chart tool (Experiment 2 territory) and re-run this evaluation with the
  agent selecting charts.

## 6. Reuse in the paper

- Section 2 maps to the paper's *Experimental Setup* (task set, baseline,
  metrics); Section 3 to *Results*; Section 4 to *Discussion*.
- Contribution claim supported here: context-driven visualization
  recommendation outperforms a default-chart baseline across four business
  domains (Milestone 3 plan, research contribution 2). Novelty of the
  contribution itself still needs the literature review named in the plan.
