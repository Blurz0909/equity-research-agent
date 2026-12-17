"""Writes the narrative part of the report with an AI model.

Uses Claude through the Anthropic API when an API key is set (the web version),
and a local model through Ollama otherwise (your laptop).
"""
import os

LOCAL_MODEL = "llama3.2"
CLOUD_MODEL = "claude-haiku-5-5"


def generate_summary(ticker, comparison_df, valuation_df=None, risk_df=None, filing=None):
    """The numbers come from code; the AI only interprets them."""
    parts = [
        f"Peer comparison ({ticker} is the first row; EBITDA Margin is a decimal, "
        f"so 0.25 means 25%):\n{comparison_df.to_string(index=False)}"
    ]
    if valuation_df is not None:
        parts.append(f"Valuation vs. peer median:\n{valuation_df.to_string(index=False)}")
    if risk_df is not None:
        parts.append(f"Market risk profile:\n{risk_df.to_string(index=False)}")
    if filing is not None:
        parts.append(
            f"Excerpt from the Risk Factors section of the company's 10-K "
            f"(filed {filing['filed']}):\n{filing['text']}"
        )
    data = "\n\n".join(parts)

    prompt = f"""You are a financial analyst writing an early-stage diligence note on {ticker}.
Use ONLY the information below. Do not invent any figures or facts. If a value is NaN,
None or N/A, say it is unavailable.

{data}

Write the following, in plain text with no markdown symbols (no #, no *):

Executive Summary: 3-4 sentences on how {ticker} is valued and has performed versus its peers and the market.

Key Risks: exactly 3 short numbered points. If a 10-K excerpt is provided, base them on the company-specific risks in it.

Key Diligence Questions: exactly 3 short numbered points.
"""

    if os.environ.get("ANTHROPIC_API_KEY"):
        from anthropic import Anthropic

        client = Anthropic()  # reads the key from the environment
        message = client.messages.create(
            model=CLOUD_MODEL,
            max_tokens=1200,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text

    import ollama

    response = ollama.chat(
        model=LOCAL_MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={"num_ctx": 8192},
    )
    return response["message"]["content"]