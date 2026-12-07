"""Tests for Experiment 1 (chart recommendation quality). Run: python -m pytest tests/test_chart_evaluation.py"""
import pandas as pd

from modules.visualization.chart_evaluation import (
    DATASETS,
    TASKS,
    is_suitable,
    run_evaluation,
)


def test_task_set_covers_all_domains():
    assert set(TASKS) == set(DATASETS) == {"retail", "finance", "inventory", "supply_chain"}
    for domain, tasks in TASKS.items():
        assert len(tasks) >= 5
        for task in tasks:
            assert task["question"] and task["charts"]


def test_suitability_rules():
    task = {"charts": ["scatter"], "x": "A", "y": "B"}
    assert is_suitable({"chart": "scatter", "x": "A", "y": "B"}, task)
    assert is_suitable({"chart": "scatter", "x": "B", "y": "A"}, task)  # order-free pair
    assert not is_suitable({"chart": "scatter", "x": "A", "y": "C"}, task)
    assert not is_suitable({"chart": "bar", "x": "A", "y": "B"}, task)
    assert is_suitable({"chart": "line", "x": "D", "y": "V"},
                       {"charts": ["line"], "x": "D", "y": "V"})
    assert not is_suitable({"chart": "line", "x": "D", "y": None},
                           {"charts": ["line"], "x": "D", "y": "V"})


def test_run_evaluation(tmp_path):
    summary = run_evaluation(tmp_path)
    assert summary["overall"]["tasks"] == sum(len(t) for t in TASKS.values())
    assert set(summary["per_domain"]) == set(DATASETS)
    for name in ("experiment1_chart_recommendation_results.csv",
                 "experiment1_chart_recommendation_results_m2_recommender.csv",
                 "experiment1_chart_recommendation_tasks.csv",
                 "experiment1_chart_recommendation_summary.json"):
        assert (tmp_path / name).exists()
    results = pd.read_csv(tmp_path / "experiment1_chart_recommendation_results.csv")
    assert len(results) == summary["overall"]["tasks"]


def test_m3_recommender_beats_m2_and_baseline(tmp_path):
    """Regression guard: the ranked recommender must stay ahead of both arms."""
    summary = run_evaluation(tmp_path)
    overall = summary["overall"]
    assert overall["top5_pct"] > summary["previous_recommender_overall"]["top5_pct"]
    assert overall["top5_pct"] > overall["default_suitable_pct"]
    assert overall["top5_pct"] >= 40.0
    assert overall["top10_coverage_pct"] >= 70.0
