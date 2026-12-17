"""Pulls the Risk Factors section from a company's latest 10-K on SEC EDGAR."""
import re

import requests
from bs4 import BeautifulSoup

# The SEC requires every user to identify themselves.
# Replace this with your own name and email.
HEADERS = {"User-Agent": "Emma Griffin. emmagriffin12407@outlook.com"}

START = re.compile(r"item\s*1a\.?\s*[-:\u2013\u2014]?\s*risk\s*factors", re.IGNORECASE)
END = re.compile(r"item\s*1b\.?\s*[-:\u2013\u2014]?\s*unresolved", re.IGNORECASE)
CROSS_REF = re.compile(r"(see|in|under|and|to|of|with)\s*[\"'\u201c]?\s*$", re.IGNORECASE)


def _get(url):
    response = requests.get(url, headers=HEADERS, timeout=30)
    response.raise_for_status()
    return response


def get_cik(ticker):
    """Look up the SEC's company ID (CIK) for a ticker."""
    data = _get("https://www.sec.gov/files/company_tickers.json").json()
    for entry in data.values():
        if entry["ticker"].upper() == ticker.upper():
            return str(entry["cik_str"]).zfill(10)
    return None


def get_latest_10k_url(cik):
    """Find the web address of the most recent 10-K filing."""
    data = _get(f"https://data.sec.gov/submissions/CIK{cik}.json").json()
    recent = data["filings"]["recent"]
    for form, accession, doc, filed in zip(
        recent["form"], recent["accessionNumber"],
        recent["primaryDocument"], recent["filingDate"],
    ):
        if form == "10-K":
            folder = accession.replace("-", "")
            return f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{folder}/{doc}", filed
    return None, None


def extract_risk_section(text):
    """Find the real Risk Factors section (not the table of contents)."""
    best = ""
    for match in START.finditer(text):
        start = match.start()
        if CROSS_REF.search(text[max(0, start - 15):start]):
            continue  # a mention like "see Item 1A. Risk Factors"
        end_match = END.search(text, match.end())
        end = end_match.start() if end_match else start + 30000
        chunk = text[start:end]
        if len(chunk) > len(best):
            best = chunk
    return best.strip()


def get_risk_factors(ticker, max_chars=6000):
    """Return {'text', 'url', 'filed'} for the latest 10-K, or None if unavailable."""
    cik = get_cik(ticker)
    if cik is None:
        return None
    url, filed = get_latest_10k_url(cik)
    if url is None:
        return None
    html = _get(url).text
    text = BeautifulSoup(html, "html.parser").get_text(" ")
    text = re.sub(r"\s+", " ", text)
    section = extract_risk_section(text)
    if len(section) < 500:
        return None
    return {"text": section[:max_chars], "url": url, "filed": filed}