# AI Equity Research Agent
<a href="Demonstration%20Video.mp4" target="_blank">Watch Demonstration</a>

A Python tool that generates an early-stage equity research report for a tech stock. Type a ticker and get a peer comparison, valuation, risk profile, and an AI-written analysis grounded in the company's latest SEC 10-K filing.

<a href="sample_report_NVDA.pdf.pdf" target="_blank">Sample Report</a>

## What it does
- Pulls financials and prices from Yahoo Finance
- Benchmarks the company against tech peers (EV/Revenue, EV/EBITDA, P/E) and shows premium or discount to the peer median
- Calculates risk metrics: return vs. S&P 500, volatility, max drawdown, beta
- Downloads the latest 10-K from SEC EDGAR and extracts the Risk Factors section
- Uses a local LLM (Llama 3.2 via Ollama) to write an executive summary, key risks, and diligence questions
- Produces a downloadable PDF report and a simple Streamlit web app

## How it works
All numbers are calculated in Python code. The AI only interprets them and the 10-K excerpt, so it is not asked to produce figures itself.

Ticker -> Yahoo Finance data -> metrics and peer comparison -> risk analysis -> SEC 10-K risk factors -> local LLM analysis -> PDF report

## Run it yourself
1. Install Python 3.13 or newer
2. Install dependencies: `python -m pip install -r requirements.txt`
3. Set your name and email as the `SEC_USER_AGENT` environment variable (the SEC requires it)
4. Choose an AI model:
   - **Local and free:** install [Ollama](https://ollama.com) and run `ollama pull llama3.2`
   - **Cloud:** set an `ANTHROPIC_API_KEY` environment variable and the app uses Claude instead
5. Start the app: `python -m streamlit run app.py`

## Limitations
- Data comes from Yahoo Finance, which can be incomplete or wrong. Some metrics may show N/A.
- Beta and volatility use only six months of prices, so they are rough estimates.
- Peer groups are hand-picked, and the median is based on a few companies.
- The local model reads only the first part of the 10-K risk section and can make mistakes. Always verify the output.
- Currently covers a limited set of tech peer groups.

## Disclaimer
For educational purposes only. Not investment advice.

## Built with
Python, pandas, matplotlib, ReportLab, yfinance, SEC EDGAR, Ollama, Streamlit
