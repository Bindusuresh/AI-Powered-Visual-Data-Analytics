"""Anomaly detection for business records (Member 6).

Two unsupervised detectors run on the numeric part of a dataset:

* Isolation Forest - isolates records with unusually short random-split paths.
* Local Outlier Factor - flags records whose neighbourhood is far sparser than
  their neighbours' neighbourhoods.

Every flagged record comes back with the columns that pushed it out, so a user
sees why a row looks unusual instead of a bare score. Callers only pick a
method name from METHODS; nothing here executes arbitrary code.

`evaluate_with_synthetic_anomalies` injects labelled outliers into a copy of
the data so precision, recall and F1 can be measured (Experiment 4).
"""
from __future__ import annotations

import time

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor

METHODS = ("isolation_forest", "lof")
METHOD_LABELS = {
    "isolation_forest": "Isolation Forest",
    "lof": "Local Outlier Factor",
}


def numeric_columns(df: pd.DataFrame, columns=None) -> list:
    """Numeric columns to analyse: the caller's list, or every numeric column."""
    if columns:
        missing = [c for c in columns if c not in df.columns]
        if missing:
            raise ValueError(
                f"Unknown column(s): {', '.join(map(str, missing))}. "
                f"Available: {', '.join(map(str, df.columns))}"
            )
        non_numeric = [c for c in columns if not pd.api.types.is_numeric_dtype(df[c])]
        if non_numeric:
            raise ValueError(f"Not numeric: {', '.join(map(str, non_numeric))}")
        return list(columns)
    cols = df.select_dtypes(include="number").columns.tolist()
    if not cols:
        raise ValueError("No numeric columns to analyse for anomalies")
    return cols


def _matrix(df: pd.DataFrame, cols) -> pd.DataFrame:
    matrix = df[cols].apply(pd.to_numeric, errors="coerce")
    return matrix.fillna(matrix.median()).fillna(0.0)


def _check(contamination: float) -> float:
    try:
        value = float(contamination)
    except (TypeError, ValueError):
        raise ValueError("contamination must be a number between 0 and 0.5")
    if not 0 < value <= 0.5:
        raise ValueError("contamination must be greater than 0 and at most 0.5")
    return value


def _fit(method: str, matrix: pd.DataFrame, contamination: float):
    if method not in METHODS:
        raise ValueError(f"method must be one of {', '.join(METHODS)}")
    if len(matrix) < 3:
        raise ValueError("Need at least 3 rows to detect anomalies")
    if method == "isolation_forest":
        model = IsolationForest(
            n_estimators=100, contamination=contamination, random_state=42
        )
        labels = model.fit_predict(matrix)
        scores = -model.score_samples(matrix)  # higher means more unusual
    else:
        neighbours = max(2, min(20, len(matrix) - 1))
        model = LocalOutlierFactor(n_neighbors=neighbours, contamination=contamination)
        labels = model.fit_predict(matrix)
        scores = -model.negative_outlier_factor_
    return labels, scores


def _reasons(row: pd.Series, stats: dict, top: int = 3) -> list:
    """Plain-language reasons: which columns sit furthest from the norm."""
    ranked = []
    for col, value in row.items():
        mean, std = stats[col]
        if not np.isfinite(value) or not std:
            continue
        z = (float(value) - mean) / std
        ranked.append((abs(z), col, float(value), z, mean))
    ranked.sort(reverse=True)
    out = []
    for magnitude, col, value, z, mean in ranked[:top]:
        side = "above" if z > 0 else "below"
        out.append(
            f"{col} = {value:,.3f} is {magnitude:.1f} standard deviations "
            f"{side} the column mean ({mean:,.3f})"
        )
    return out


def detect_anomalies(
    df: pd.DataFrame,
    method: str = "isolation_forest",
    contamination: float = 0.05,
    columns=None,
    top_n: int = 20,
) -> dict:
    """Flag unusual records and explain why each one stands out."""
    contamination = _check(contamination)
    cols = numeric_columns(df, columns)
    frame = df.reset_index(drop=True)
    matrix = _matrix(frame, cols)

    started = time.perf_counter()
    labels, scores = _fit(method, matrix, contamination)
    elapsed_ms = (time.perf_counter() - started) * 1000

    stats = {col: (float(matrix[col].mean()), float(matrix[col].std(ddof=0))) for col in cols}
    flagged = [i for i, label in enumerate(labels) if label == -1]
    flagged.sort(key=lambda i: scores[i], reverse=True)

    records = []
    for position in flagged[: max(1, int(top_n))]:
        values = {col: float(matrix.at[position, col]) for col in cols}
        records.append(
            {
                "row": int(position),
                "score": float(scores[position]),
                "reasons": _reasons(matrix.loc[position], stats),
                "values": values,
            }
        )

    pct = (len(flagged) / len(frame) * 100) if len(frame) else 0.0
    return {
        "method": method,
        "method_label": METHOD_LABELS[method],
        "contamination": contamination,
        "rows": int(len(frame)),
        "columns": cols,
        "flagged_count": len(flagged),
        "flagged_pct": round(pct, 2),
        "records": records,
        "detection_ms": round(elapsed_ms, 2),
        "summary": (
            f"{METHOD_LABELS[method]} flagged {len(flagged)} of {len(frame)} records "
            f"({pct:.1f}%) as unusual."
        ),
    }


def compare_methods(
    df: pd.DataFrame, contamination: float = 0.05, columns=None
) -> dict:
    """Run both detectors and show where they agree."""
    contamination = _check(contamination)
    cols = numeric_columns(df, columns)
    results = {}
    flagged_sets = {}
    for method in METHODS:
        out = detect_anomalies(
            df, method=method, contamination=contamination, columns=cols,
            top_n=len(df) or 1,
        )
        rows = {record["row"] for record in out["records"]}
        flagged_sets[method] = rows
        results[method] = {
            "label": METHOD_LABELS[method],
            "flagged_count": out["flagged_count"],
            "flagged_pct": out["flagged_pct"],
            "detection_ms": out["detection_ms"],
            "rows": sorted(rows),
        }
    forest, lof = flagged_sets["isolation_forest"], flagged_sets["lof"]
    return {
        "rows": int(len(df)),
        "columns": cols,
        "contamination": contamination,
        "methods": results,
        "agreed_rows": sorted(forest & lof),
        "only_isolation_forest": sorted(forest - lof),
        "only_lof": sorted(lof - forest),
    }


def evaluate_with_synthetic_anomalies(
    df: pd.DataFrame,
    contamination: float = 0.05,
    columns=None,
    n_anomalies: int = None,
    seed: int = 42,
) -> dict:
    """Inject labelled outliers, then score both detectors against those labels.

    A random sample of rows gets one numeric column pushed 8-12 standard
    deviations away from its mean. Those rows are the ground truth, so
    precision, recall and F1 become measurable without a labelled dataset.
    """
    cols = numeric_columns(df, columns)
    if len(df) < 10:
        raise ValueError("Need at least 10 rows for a labelled anomaly evaluation")
    work = df.reset_index(drop=True).copy()
    rng = np.random.default_rng(seed)

    k = int(n_anomalies or max(3, round(len(work) * 0.05)))
    k = max(1, min(k, len(work) // 5))
    positions = rng.choice(len(work), size=k, replace=False)

    spreads = {col: float(work[col].astype(float).std(ddof=0) or 0.0) for col in cols}
    column = max(spreads, key=spreads.get) or cols[0]
    spread = spreads[column] or 1.0
    mean = float(work[column].astype(float).mean())
    work.loc[positions, column] = mean + rng.uniform(8, 12, size=k) * spread
    truth = set(int(p) for p in positions)

    methods = {}
    for method in METHODS:
        started = time.perf_counter()
        out = detect_anomalies(
            work, method=method, contamination=contamination, columns=cols,
            top_n=len(work),
        )
        elapsed_ms = (time.perf_counter() - started) * 1000
        predicted = {record["row"] for record in out["records"]}
        caught = predicted & truth
        precision = len(caught) / len(predicted) if predicted else 0.0
        recall = len(caught) / len(truth) if truth else 0.0
        f1 = (
            2 * precision * recall / (precision + recall)
            if precision + recall
            else 0.0
        )
        methods[method] = {
            "label": METHOD_LABELS[method],
            "flagged_count": len(predicted),
            "caught": len(caught),
            "missed": sorted(truth - predicted),
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
            "detection_ms": round(elapsed_ms, 2),
        }
    return {
        "rows": int(len(work)),
        "injected_anomalies": k,
        "injected_column": column,
        "contamination": contamination,
        "seed": seed,
        "methods": methods,
    }
