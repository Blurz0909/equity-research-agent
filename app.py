import pandas as pd
import streamlit as st

from pipeline import run_analysis

st.set_page_config(page_title="AI Equity Research Agent", page_icon="📈")

st.title("AI Equity Research Agent")
st.write(
    "Type a tech stock ticker to get a peer comparison, valuation, risk profile, "
    "and an AI-written analysis based on the company's latest SEC 10-K."
)

ticker = st.text_input("Ticker symbol", value="NVDA").upper().strip()

if st.button("Generate report", type="primary"):
    if not ticker:
        st.warning("Please enter a ticker symbol.")
    else:
        try:
            with st.status("Working on it...", expanded=True) as progress:
                result = run_analysis(ticker, status=st.write)
                progress.update(label="Done!", state="complete")
            st.session_state["result"] = result
        except Exception as error:
            st.session_state.pop("result", None)
            st.error(f"Something went wrong: {error}")

result = st.session_state.get("result")
if result:
    st.header(f"{result['company']} ({result['ticker']})")
    st.image(result["chart_path"])

    shown = result["table"].copy()
    shown["EBITDA Margin"] = shown["EBITDA Margin"].map(
        lambda v: "N/A" if pd.isna(v) else f"{v * 100:.1f}%"
    )
    st.subheader("Peer comparison")
    st.dataframe(shown, hide_index=True)

    st.subheader("Valuation vs. peers")
    st.dataframe(result["valuation"], hide_index=True)

    st.subheader("Risk profile")
    st.dataframe(result["risk"], hide_index=True)

    st.subheader("AI-generated analysis")
    st.write(result["summary"].replace("\n", "  \n"))

    with open(result["pdf_path"], "rb") as f:
        pdf_bytes = f.read()
    st.download_button(
        "Download PDF report",
        pdf_bytes,
        file_name=result["pdf_path"],
        mime="application/pdf",
    )

st.caption(
    "For educational purposes only. Not investment advice. "
    "Data from Yahoo Finance and SEC EDGAR; analysis written by a local AI model and may contain errors."
)