"""One function that runs the whole analysis, used by both main.py and app.py."""
from ai_summary import generate_summary
from analysis import peer_valuation, risk_metrics
from data import get_price_history
from metrics import build_comparison_table
from peers import get_peers
from report import build_report
from sec_filings import get_risk_factors


def run_analysis(ticker, status=print):
    """Run everything for one ticker. `status` is called with progress messages."""
    ticker = ticker.upper().strip()

    status("Checking the ticker...")
    prices = get_price_history(ticker)
    if prices.empty:
        raise ValueError(f"No price data found for '{ticker}'. Check the ticker symbol.")

    status("Pulling financial data for the company and its peers...")
    table = build_comparison_table([ticker] + get_peers(ticker))
    valuation = peer_valuation(table)
    benchmark = get_price_history("SPY")
    risk = risk_metrics(prices, benchmark)

    status("Reading the latest 10-K from SEC EDGAR...")
    try:
        filing = get_risk_factors(ticker)
    except Exception:
        filing = None
    if filing is None:
        status("No 10-K risk factors found, continuing without them.")

    status("Writing the AI analysis (this can take a minute)...")
    summary = generate_summary(ticker, table, valuation, risk, filing)
    if filing:
        summary += f"\n\nRisks drawn from the company's 10-K filed {filing['filed']} (SEC EDGAR)."

    status("Building the PDF report...")
    pdf_path = f"{ticker}_report.pdf"
    build_report(ticker, prices, table, pdf_path, summary, valuation, risk, benchmark)

    return {
        "ticker": ticker,
        "company": table.iloc[0]["Company"],
        "table": table,
        "valuation": valuation,
        "risk": risk,
        "summary": summary,
        "chart_path": f"{ticker}_chart.png",
        "pdf_path": pdf_path,
    }