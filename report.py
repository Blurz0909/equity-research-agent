"""Builds a PDF report: chart, tables, risk profile, AI analysis."""
from datetime import date
from xml.sax.saxutils import escape

import matplotlib
matplotlib.use("Agg")  # draw charts to files, no window needed
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def make_price_chart(prices, ticker, path, benchmark=None):
    plt.figure(figsize=(7, 3))
    if benchmark is not None:
        plt.plot(prices.index, prices["Close"] / prices["Close"].iloc[0] * 100, label=ticker)
        plt.plot(benchmark.index, benchmark["Close"] / benchmark["Close"].iloc[0] * 100,
                 label="S&P 500 (SPY)")
        plt.title(f"{ticker} vs. S&P 500 - Last 6 Months")
        plt.ylabel("Growth of 100")
        plt.legend()
    else:
        plt.plot(prices.index, prices["Close"])
        plt.title(f"{ticker} Stock Price - Last 6 Months")
        plt.ylabel("Stock Price ($)")
    plt.xlabel("Date")
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()


def _fmt(value, col=""):
    if value is None or value != value:  # None or NaN
        return "N/A"
    if col == "EBITDA Margin":
        return f"{value * 100:.1f}%"
    if isinstance(value, float):
        return f"{value:.2f}"
    return str(value)


def _table(df):
    data = [list(df.columns)] + [
        [_fmt(v, c) for v, c in zip(row, df.columns)] for row in df.values.tolist()
    ]
    t = Table(data, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ]))
    return t


def build_report(ticker, prices, comparison_df, output_path, summary=None,
                 valuation_df=None, risk_df=None, benchmark=None):
    chart_path = f"{ticker}_chart.png"
    make_price_chart(prices, ticker, chart_path, benchmark)

    styles = getSampleStyleSheet()
    company = comparison_df.iloc[0]["Company"]
    story = [
        Paragraph(f"AI Equity Research Report: {ticker}", styles["Title"]),
        Paragraph(f"Company: {company}", styles["Normal"]),
        Paragraph(f"Report Date: {date.today():%B %d, %Y}", styles["Normal"]),
        Paragraph("Prepared By: AI Equity Research Agent", styles["Normal"]),
        Spacer(1, 12),
        Image(chart_path, width=450, height=193),
        Spacer(1, 12),
        Paragraph("Financial Summary", styles["Heading2"]),
        _table(comparison_df.iloc[[0]]),
        Spacer(1, 12),
        Paragraph("Peer Comparison", styles["Heading2"]),
        _table(comparison_df),
    ]

    if valuation_df is not None:
        story += [Spacer(1, 12), Paragraph("Valuation vs. Peers", styles["Heading2"]),
                  _table(valuation_df)]

    if risk_df is not None:
        story += [Spacer(1, 12), Paragraph("Risk Profile", styles["Heading2"]),
                  _table(risk_df)]

    if summary:
        story.append(Spacer(1, 12))
        story.append(Paragraph("AI-Generated Analysis", styles["Heading2"]))
        for line in summary.split("\n"):
            if line.strip():
                story.append(Paragraph(escape(line.strip()), styles["Normal"]))
                story.append(Spacer(1, 4))

    story += [
        Spacer(1, 16),
        Paragraph("For educational purposes only. Not investment advice. Data from "
                  "Yahoo Finance may contain errors.", styles["Italic"]),
    ]
    SimpleDocTemplate(output_path, pagesize=letter).build(story)