"""Dashboard filters: describe filter controls and apply them to a DataFrame.

Two callers use this module. The Streamlit pages and the AI agent's
``available_filters`` tool describe and apply filters on the columns as they
are stored, so their behaviour stays exactly as it was. The React dashboard
passes ``detect_dates=True`` (and ``parse_dates=True`` when applying) so a date
column stored as text - every sample dataset keeps its dates as strings - gets
a real date range control instead of a 200-option dropdown.
"""
import json

import pandas as pd

MAX_SELECT_OPTIONS = 50
DATE_MATCH_RATIO = 0.95


def _date_values(s: pd.Series):
    """The column parsed as dates, or None when it does not hold dates.

    A column counts as dates when at least 95% of its non-empty values parse,
    which keeps IDs, names and free text out of the date controls.
    """
    values = s.dropna()
    if values.empty:
        return None
    try:
        parsed = pd.to_datetime(values, errors="coerce", format="mixed")
    except (TypeError, ValueError):
        return None
    if parsed.notna().mean() < DATE_MATCH_RATIO:
        return None
    return parsed


def available_filters(df: pd.DataFrame, detect_dates: bool = False) -> dict:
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
        elif detect_dates and not pd.api.types.is_numeric_dtype(s) and _date_values(s) is not None:
            dates = _date_values(s)
            out[str(c)] = {
                "type": "date_range",
                "min": dates.min().date().isoformat(),
                "max": dates.max().date().isoformat(),
            }
        elif s.nunique() <= MAX_SELECT_OPTIONS:
            out[str(c)] = {"type": "select", "options": [str(v) for v in s.dropna().unique()]}
    return out


def _bound(value):
    """A usable range bound: empty strings and None mean 'no bound'."""
    return None if value is None or value == "" else value


def _date_bound(value):
    try:
        return pd.to_datetime(value)
    except (TypeError, ValueError):
        raise ValueError(f"'{value}' is not a valid date")


def _number_bound(value):
    """A numeric bound from a query string or a JSON number."""
    try:
        return float(value)
    except (TypeError, ValueError):
        raise ValueError(f"'{value}' is not a number")


def apply_filters(df: pd.DataFrame, filters: dict, parse_dates: bool = False) -> pd.DataFrame:
    """Apply filters. Values: list -> isin, {'min','max'} -> range, scalar -> equality."""
    result = df
    for col, rule in (filters or {}).items():
        if col not in result.columns or rule in (None, [], {}):
            continue
        s = result[col]
        if isinstance(rule, dict):
            lo, hi = _bound(rule.get("min")), _bound(rule.get("max"))
            if lo is None and hi is None:
                continue
            values = s
            if pd.api.types.is_datetime64_any_dtype(s):
                lo = _date_bound(lo) if lo is not None else None
                hi = _date_bound(hi) if hi is not None else None
            elif pd.api.types.is_numeric_dtype(s):
                # The React controls send numbers, but a hand-written query can
                # carry the bound as text; compare numbers with numbers.
                lo = _number_bound(lo) if lo is not None else None
                hi = _number_bound(hi) if hi is not None else None
            elif parse_dates:
                parsed = _date_values(s)
                if parsed is not None:
                    values = parsed
                    lo = _date_bound(lo) if lo is not None else None
                    hi = _date_bound(hi) if hi is not None else None
            mask = pd.Series(True, index=result.index)
            if lo is not None:
                mask &= values >= lo
            if hi is not None:
                mask &= values <= hi
            result = result[mask]
        elif isinstance(rule, (list, tuple, set)):
            result = result[s.astype(object).isin(list(rule)) | s.astype(str).isin([str(r) for r in rule])]
        else:
            result = result[s == rule]
    return result


def _empty_rule(rule) -> bool:
    """A rule that would not narrow anything: no bounds, no options, no value."""
    if rule is None:
        return True
    if isinstance(rule, dict):
        return _bound(rule.get("min")) is None and _bound(rule.get("max")) is None
    if isinstance(rule, (list, tuple, set)):
        return len(rule) == 0
    if isinstance(rule, str):
        return rule.strip() == ""
    return False


def parse_filters(raw) -> dict:
    """Decode the dashboard's ``filters`` parameter (a JSON object) into a dict.

    Rules the page left blank (an empty dropdown, an empty min or max box) are
    dropped, so ``applied_filters`` only ever names controls that do something.
    """
    if raw is None or raw == "" or raw == {}:
        return {}
    if isinstance(raw, dict):
        parsed = raw
    else:
        try:
            parsed = json.loads(raw)
        except (TypeError, ValueError):
            raise ValueError("filters must be a JSON object of column -> rule")
        if not isinstance(parsed, dict):
            raise ValueError("filters must be a JSON object of column -> rule")
    return {
        str(key): value for key, value in parsed.items() if not _empty_rule(value)
    }
