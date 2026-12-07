"""Experiment 1 - Intelligent Visualization: chart recommendation quality.

Compares automatically recommended charts against a default chart choice
(the naive bar chart a user gets without recommendations) on a fixed set of
analytical tasks across the four business domains. For each task, the
recommendations for that domain's dataset are scored for suitability:
chart type and, where the task needs them, the chosen columns must fit the
question.

Metrics per domain and overall:
- default_suitable: would the default chart answer this task?
- top1 / top3 / top5: is a suitable chart in the first 1 / 3 / 5 recommendations?
- first_suitable_rank: rank of the first suitable recommendation (0 if none).
- recommendation_time_ms: time to produce recommendations for the dataset.

Run from the repo root:
    python -m modules.visualization.chart_evaluation
Writes per-task results and a JSON summary under research/benchmark_results/.
"""
import json
import time
from pathlib import Path

import pandas as pd

from modules.visualization.chart_recommender import datetime_columns, recommend_charts

ROOT = Path(__file__).resolve().parent.parent.parent
RESULTS_DIR = ROOT / "research" / "benchmark_results"

DATASETS = {
    "retail": "datasets/retail/sample_sales.csv",
    "finance": "datasets/finance/financial_transactions.csv",
    "inventory": "datasets/inventory/inventory_management.csv",
    "supply_chain": "datasets/supply_chain/supply_chain_shipments.csv",
}

# Analytical tasks per domain. charts = suitable chart types; x / y (optional)
# = columns the chart must use to answer the question. For scatter tasks the
# x/y pair is accepted in either order.
TASKS = {
    "retail": [
        {"question": "Which products have the highest or lowest sales?",
         "charts": ["bar"], "x": "Product", "y": "Sales"},
        {"question": "What share of sales does each category contribute?",
         "charts": ["pie", "bar"], "x": "Category"},
        {"question": "How are sales values distributed?",
         "charts": ["histogram", "box"], "x": "Sales"},
        {"question": "Is there a relationship between quantity sold and sales?",
         "charts": ["scatter"], "x": "Sales", "y": "Quantity"},
        {"question": "How do sales compare across regions?",
         "charts": ["bar"], "x": "Region", "y": "Sales"},
    ],
    "finance": [
        {"question": "What is the daily trend of transaction amounts?",
         "charts": ["line"], "x": "Transaction_Date", "y": "Amount_INR"},
        {"question": "How are transaction amounts distributed?",
         "charts": ["histogram", "box"], "x": "Amount_INR"},
        {"question": "Which payment methods are used most often?",
         "charts": ["bar", "pie"], "x": "Payment_Method"},
        {"question": "What is the share of credit vs debit transactions?",
         "charts": ["pie", "bar"], "x": "Transaction_Type"},
        {"question": "Is the transaction amount related to the merchant risk score?",
         "charts": ["scatter"], "x": "Amount_INR", "y": "Merchant_Risk_Score"},
    ],
    "inventory": [
        {"question": "How does closing stock change over time?",
         "charts": ["line"], "x": "Date", "y": "Closing_Stock"},
        {"question": "How are units sold distributed?",
         "charts": ["histogram", "box"], "x": "Units_Sold"},
        {"question": "How many records fall in each stock status?",
         "charts": ["bar", "pie"], "x": "Stock_Status"},
        {"question": "Is opening stock related to closing stock?",
         "charts": ["scatter"], "x": "Opening_Stock", "y": "Closing_Stock"},
        {"question": "Which product categories have the highest units sold?",
         "charts": ["bar"], "x": "Category", "y": "Units_Sold"},
    ],
    "supply_chain": [
        {"question": "What is the trend of delivery days over the order date?",
         "charts": ["line"], "x": "Order_Date", "y": "Delivery_Days"},
        {"question": "Is freight cost related to shipment distance?",
         "charts": ["scatter"], "x": "Distance_KM", "y": "Freight_Cost"},
        {"question": "Which carriers handle the most shipments?",
         "charts": ["bar", "pie"], "x": "Carrier"},
        {"question": "How are delivery times distributed?",
         "charts": ["histogram", "box"], "x": "Delivery_Days"},
        {"question": "How do the numeric shipment measures correlate?",
         "charts": ["heatmap"]},
    ],
}


def is_suitable(rec: dict, task: dict) -> bool:
    """True when a recommendation answers the analytical task."""
    if rec.get("chart") not in task["charts"]:
        return False
    tx, ty = task.get("x"), task.get("y")
    rx, ry = rec.get("x"), rec.get("y")
    if rec.get("chart") == "scatter" and tx and ty:
        return {rx, ry} == {tx, ty}
    if tx is not None and rx != tx:
        return False
    if ty is not None and ry != ty:
        return False
    return True


def _legacy_recommend_charts(df: pd.DataFrame, max_items: int = 10) -> list:
    """The Milestone 2 recommender, kept as the 'before' arm of the experiment."""
    from modules.analytics.data_profiling import column_kind
    kinds = {str(c): column_kind(df[c]) for c in df.columns}
    num = [c for c, k in kinds.items() if k == "numeric"]
    cat = [c for c, k in kinds.items() if k in ("categorical", "boolean")]
    dt = [c for c, k in kinds.items() if k == "datetime"]
    recs = []
    for t in dt:
        for n in num[:3]:
            recs.append({"chart": "line", "x": t, "y": n})
    for n in num[:4]:
        recs.append({"chart": "histogram", "x": n, "y": None})
        recs.append({"chart": "box", "x": None, "y": n})
    for c in cat[:3]:
        if df[c].nunique() <= 6:
            recs.append({"chart": "pie", "x": c, "y": None})
        recs.append({"chart": "bar", "x": c, "y": None})
        if num:
            recs.append({"chart": "bar", "x": c, "y": num[0]})
    for i, a in enumerate(num[:4]):
        for b in num[i + 1:4]:
            recs.append({"chart": "scatter", "x": a, "y": b})
    if len(num) >= 3:
        recs.append({"chart": "heatmap", "x": None, "y": None})
    return recs[:max_items]


def default_chart(df: pd.DataFrame) -> dict:
    """The naive default: a bar chart of the first category vs the first number."""
    dt = set(datetime_columns(df))
    num = [str(c) for c in df.columns
           if pd.api.types.is_numeric_dtype(df[c]) and not pd.api.types.is_bool_dtype(df[c])]
    cat = [str(c) for c in df.columns
           if str(c) not in dt and str(c) not in num and df[c].nunique(dropna=True) <= 20]
    return {"chart": "bar", "x": cat[0] if cat else None, "y": num[0] if num else None}


def _evaluate(recs: list, default: dict) -> list:
    """Score one set of recommendations on every task."""
    rows = []
    for domain, tasks in TASKS.items():
        for task in tasks:
            rank = next((i + 1 for i, r in enumerate(recs[domain]) if is_suitable(r, task)), 0)
            top1 = recs[domain][0] if recs[domain] else {}
            rows.append({
                "domain": domain,
                "question": task["question"],
                "expected_charts": "|".join(task["charts"]),
                "expected_x": task.get("x", ""),
                "expected_y": task.get("y", ""),
                "default_chart": f"bar({default[domain]['x']},{default[domain]['y']})",
                "default_suitable": is_suitable(default[domain], task),
                "top1_chart": f"{top1.get('chart')}({top1.get('x')},{top1.get('y')})",
                "first_suitable_rank": rank,
                "suitable_in_top1": rank == 1,
                "suitable_in_top3": 0 < rank <= 3,
                "suitable_in_top5": 0 < rank <= 5,
                "suitable_in_top10": rank > 0,
            })
    return rows


def _block(df_block: pd.DataFrame) -> dict:
    ranks = df_block["first_suitable_rank"]
    return {
        "tasks": int(len(df_block)),
        "default_suitable_pct": round(float(df_block["default_suitable"].mean() * 100), 1),
        "top1_pct": round(float(df_block["suitable_in_top1"].mean() * 100), 1),
        "top3_pct": round(float(df_block["suitable_in_top3"].mean() * 100), 1),
        "top5_pct": round(float(df_block["suitable_in_top5"].mean() * 100), 1),
        "top10_coverage_pct": round(float(df_block["suitable_in_top10"].mean() * 100), 1),
        "mean_reciprocal_rank": round(float((1 / ranks.where(ranks > 0)).fillna(0).mean()), 3),
    }


def run_evaluation(results_dir: Path = RESULTS_DIR) -> dict:
    """Score recommendations on every task and save CSV/JSON results.

    Arms compared: a default chart choice (baseline), the Milestone 2
    recommender, and the current Milestone 3 recommender.
    """
    frames, timing = {}, {}
    for domain, path in DATASETS.items():
        df = pd.read_csv(ROOT / path)
        start = time.perf_counter()
        recs = recommend_charts(df, max_items=10)
        timing[domain] = round((time.perf_counter() - start) * 1000, 2)
        frames[domain] = (df, recs)

    current = _evaluate({d: recs for d, (df, recs) in frames.items()},
                        {d: default_chart(df) for d, (df, recs) in frames.items()})
    legacy = _evaluate({d: _legacy_recommend_charts(df, 10) for d, (df, _) in frames.items()},
                       {d: default_chart(df) for d, (df, _) in frames.items()})

    results = pd.DataFrame(current)
    legacy_results = pd.DataFrame(legacy)

    summary = {
        "experiment": "Experiment 1 - Intelligent Visualization (chart recommendation quality)",
        "recommender": {"max_items": 10},
        "baseline": "default bar chart of the first categorical column vs the first numeric column",
        "overall": _block(results),
        "per_domain": {d: _block(g) for d, g in results.groupby("domain")},
        "previous_recommender_overall": _block(legacy_results),
        "previous_recommender_per_domain": {d: _block(g) for d, g in legacy_results.groupby("domain")},
        "recommendation_time_ms": timing,
    }

    results_dir.mkdir(parents=True, exist_ok=True)
    results.to_csv(results_dir / "experiment1_chart_recommendation_results.csv", index=False)
    legacy_results.to_csv(results_dir / "experiment1_chart_recommendation_results_m2_recommender.csv", index=False)
    pd.DataFrame(
        [{"domain": d, **t} for d, tasks in TASKS.items() for t in tasks]
    ).to_csv(results_dir / "experiment1_chart_recommendation_tasks.csv", index=False)
    (results_dir / "experiment1_chart_recommendation_summary.json").write_text(
        json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    print(json.dumps(run_evaluation(), indent=2))
