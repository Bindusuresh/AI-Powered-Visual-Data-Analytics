"""Statistical calculations with NumPy / Pandas."""
import numpy as np
import pandas as pd


def numeric_columns(df: pd.DataFrame) -> list:
    return [c for c in df.select_dtypes(include="number").columns if not pd.api.types.is_bool_dtype(df[c])]


def descriptive_statistics(df: pd.DataFrame) -> dict:
    """Mean, median, mode, std, variance, range, quartiles, skew, kurtosis, IQR outliers."""
    result = {}
    for col in numeric_columns(df):
        s = df[col].dropna()
        if s.empty:
            continue
        arr = s.to_numpy(dtype=float)
        q1, q2, q3 = np.percentile(arr, [25, 50, 75])
        iqr = q3 - q1
        outliers = int(((arr < q1 - 1.5 * iqr) | (arr > q3 + 1.5 * iqr)).sum())
        mode = s.mode()
        result[str(col)] = {
            "count": int(arr.size),
            "mean": float(np.mean(arr)),
            "median": float(q2),
            "mode": float(mode.iloc[0]) if not mode.empty else None,
            "std": float(np.std(arr, ddof=1)) if arr.size > 1 else 0.0,
            "variance": float(np.var(arr, ddof=1)) if arr.size > 1 else 0.0,
            "min": float(arr.min()),
            "max": float(arr.max()),
            "range": float(arr.max() - arr.min()),
            "q1": float(q1),
            "q3": float(q3),
            "iqr": float(iqr),
            "skewness": _nan_to_none(s.skew()),
            "kurtosis": _nan_to_none(s.kurt()),
            "outliers_iqr": outliers,
        }
    return result


def _nan_to_none(x):
    return None if pd.isna(x) else float(x)
