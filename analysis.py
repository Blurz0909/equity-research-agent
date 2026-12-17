"""Valuation vs. peers and risk metrics."""
import numpy as np
import pandas as pd

MULTIPLES = ["EV/Revenue", "EV/EBITDA", "P/E"]


def peer_valuation(comparison_df):
    """Compare the company (first row) with the median of its peers."""
    company = comparison_df.iloc[0]
    peers = comparison_df.iloc[1:]
    rows = []
    for m in MULTIPLES:
        value = company[m]
        median = peers[m].median()
        if pd.isna(value) or pd.isna(median) or median == 0:
            verdict = "N/A"
        else:
            pct = (value / median - 1) * 100
            label = "premium" if pct >= 0 else "discount"
            verdict = f"{abs(pct):.0f}% {label}"
        rows.append(
            {"Metric": m, "Company": value, "Peer Median": median, "vs. Peers": verdict}
        )
    return pd.DataFrame(rows).round(2)


def risk_metrics(prices, benchmark):
    """Return, volatility, drawdown, and beta versus a benchmark (SPY)."""
    stock = prices["Close"]
    bench = benchmark["Close"]
    stock_ret = stock.pct_change().dropna()
    bench_ret = bench.pct_change().dropna()

    joined = pd.concat([stock_ret, bench_ret], axis=1, join="inner").dropna()
    joined.columns = ["stock", "bench"]

    total = stock.iloc[-1] / stock.iloc[0] - 1
    bench_total = bench.iloc[-1] / bench.iloc[0] - 1
    volatility = stock_ret.std() * np.sqrt(252)
    drawdown = (stock / stock.cummax() - 1).min()
    beta = joined["stock"].cov(joined["bench"]) / joined["bench"].var()

    rows = [
        ("6-Month Return", f"{total * 100:.1f}%"),
        ("S&P 500 (SPY) 6-Month Return", f"{bench_total * 100:.1f}%"),
        ("Annualized Volatility", f"{volatility * 100:.1f}%"),
        ("Max Drawdown", f"{drawdown * 100:.1f}%"),
        ("Beta vs. S&P 500", f"{beta:.2f}"),
    ]
    return pd.DataFrame(rows, columns=["Metric", "Value"])