"""Data profiling: summarise a DataFrame with Pandas."""
import pandas as pd


def profile_dataframe(df: pd.DataFrame) -> dict:
    """Return shape, memory, duplicates, and a per-column profile."""
    columns = []
    for col in df.columns:
        s = df[col]
        info = {
            "name": str(col),
            "dtype": str(s.dtype),
            "missing": int(s.isna().sum()),
            "missing_pct": round(float(s.isna().mean() * 100), 2) if len(s) else 0.0,
            "unique": int(s.nunique(dropna=True)),
            "kind": column_kind(s),
        }
        if pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s):
            info.update(
                min=_f(s.min()), max=_f(s.max()), mean=_f(s.mean()), median=_f(s.median())
            )
        else:
            top = s.value_counts(dropna=True).head(5)
            info["top_values"] = {str(k): int(v) for k, v in top.items()}
        columns.append(info)

    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "memory_kb": round(float(df.memory_usage(deep=True).sum() / 1024), 2),
        "duplicate_rows": int(df.duplicated().sum()),
        "total_missing": int(df.isna().sum().sum()),
        "column_profiles": columns,
    }


def column_kind(s: pd.Series) -> str:
    """Classify a column as numeric, datetime, boolean, categorical or text."""
    if pd.api.types.is_bool_dtype(s):
        return "boolean"
    if pd.api.types.is_numeric_dtype(s):
        return "numeric"
    if pd.api.types.is_datetime64_any_dtype(s):
        return "datetime"
    n = max(len(s), 1)
    if s.nunique(dropna=True) / n <= 0.5 or s.nunique(dropna=True) <= 20:
        return "categorical"
    return "text"


def _f(x):
    return None if pd.isna(x) else round(float(x), 4)
