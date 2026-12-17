from pipeline import run_analysis

ticker = input("Ticker: ")
result = run_analysis(ticker)

print(result["table"].to_string(index=False))
print(result["valuation"].to_string(index=False))
print(result["risk"].to_string(index=False))
print(f"Report saved as {result['pdf_path']}")