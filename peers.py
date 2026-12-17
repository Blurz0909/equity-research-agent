"""Peer groups for tech companies. Edit freely."""

PEER_GROUPS = {
    "mega_cap": ["AAPL", "MSFT", "GOOGL", "META", "AMZN"],
    "software": ["MSFT", "CRM", "ADBE", "NOW", "ORCL"],
    "semiconductors": ["NVDA", "AMD", "INTC", "AVGO", "QCOM"],
}


def get_peers(ticker, group=None, n=3):
    """Return up to n peers for a ticker from a chosen group
    (or from whichever group contains the ticker)."""
    ticker = ticker.upper()
    if group is None:
        group = next(
            (g for g, members in PEER_GROUPS.items() if ticker in members), None
        )
    if group is None:
        return []
    return [t for t in PEER_GROUPS[group] if t != ticker][:n]