"""Dashboard filters: apply user-selected filters to a DataFrame."""
import pandas as pd


def available_filters(df: pd.DataFrame) -> dict:
    """Describe a suitable filter control for each column."""
    out = {}
    for c in df.columns:
        s = df[c]
        if pd.api.types.is_bool_dtype(s):
            out[str(c)] = {"type": "select", "options": [True, False]}
        elif pd.api.types.is_numeric_dtype(s):
            if s.notna().any():
                out[str(c)] = {"type": "range", "min": float(s.min()), "max": float(s.max())}
        elif pd.api.types.is_datetime64_any_dtype(s):
            if s.notna().any():
                out[str(c)] = {"type": "date_range", "min": str(s.min()), "max": str(s.max())}
        elif s.nunique() <= 50:
            out[str(c)] = {"type": "select", "options": [str(v) for v in s.dropna().unique()]}
    return out


def apply_filters(df: pd.DataFrame, filters: dict) -> pd.DataFrame:
    """Apply filters. Values: list -> isin, {'min','max'} -> range, scalar -> equality."""
    result = df
    for col, rule in (filters or {}).items():
        if col not in result.columns or rule in (None, [], {}):
            continue
        s = result[col]
        if isinstance(rule, dict):
            if pd.api.types.is_datetime64_any_dtype(s):
                lo, hi = pd.to_datetime(rule.get("min")), pd.to_datetime(rule.get("max"))
            else:
                lo, hi = rule.get("min"), rule.get("max")
            if lo is not None and not pd.isna(lo):
                result = result[result[col] >= lo]
            if hi is not None and not pd.isna(hi):
                result = result[result[col] <= hi]
        elif isinstance(rule, (list, tuple, set)):
            result = result[s.astype(object).isin(list(rule)) | s.astype(str).isin([str(r) for r in rule])]
        else:
            result = result[s == rule]
    return result
