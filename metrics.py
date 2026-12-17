"""Turns raw fundamentals into the ratios used in the report."""
import pandas as pd
from data import get_fundamentals


def _safe_div(a, b):
    if a is None or b in (None, 0):
        return None
    return a / b


def compute_metrics(f):
    """f is the dict returned by get_fundamentals()."""
    return {
        "Company": f["name"] or f["ticker"],
        "Revenue ($B)": None if f["revenue"] is None else round(f["revenue"] / 1e9, 1),
        "EBITDA Margin": _safe_div(f["ebitda"], f["revenue"]),
        "EV/Revenue": _safe_div(f["enterprise_value"], f["revenue"]),
        "EV/EBITDA": _safe_div(f["enterprise_value"], f["ebitda"]),
        "P/E": f["pe"],
    }


def build_comparison_table(tickers):
    """One row per ticker, same metrics side by side."""
    rows = [compute_metrics(get_fundamentals(t)) for t in tickers]
    df = pd.DataFrame(rows)
    return df.round(2)