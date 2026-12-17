"""Pulls market data and fundamentals from Yahoo Finance via yfinance."""
import yfinance as yf


def get_price_history(ticker, period="6mo"):
    """Daily price history as a DataFrame (Close column is what we chart)."""
    return yf.Ticker(ticker).history(period=period)


def get_fundamentals(ticker):
    """Key fundamentals as a plain dict. Missing fields come back as None."""
    info = yf.Ticker(ticker).info
    return {
        "ticker": ticker.upper(),
        "name": info.get("longName"),
        "revenue": info.get("totalRevenue"),
        "ebitda": info.get("ebitda"),
        "enterprise_value": info.get("enterpriseValue"),
        "market_cap": info.get("marketCap"),
        "pe": info.get("trailingPE"),
    }