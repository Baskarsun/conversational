from fastmcp import FastMCP
from crewai_tools import ScrapeWebsiteTool,SeleniumScrapingTool

mcp = FastMCP(name="Web Search Server Tools", port=8050)

@mcp.tool(description="""
    Extracts and reads the text content of a specified website URL.
    Use this tool to read a website. Once read, you remember the content.
""")
def extract_web_content(url: str) -> str:
    try:
        print(f"\n[Tool] Scraping {url}...")
        web_search = ScrapeWebsiteTool(website_url=url)
        a=web_search.run()
        print(a)
        return a
    except Exception as e:
        return f"Error extracting content: {e}"
    

@mcp.tool(description="Calculates estimated monthly mortgage payments.")
def calculate_mortgage_payment(principal: float, annual_interest_rate: float, years: int) -> str:
    """
    principal: The total loan amount (Property Price - Deposit).
    annual_interest_rate: The interest rate in percentage (e.g., 4.5).
    years: The term of the mortgage in years.
    """
    try:
        monthly_rate = (annual_interest_rate / 100) / 12
        num_payments = years * 12
        
        if monthly_rate == 0:
            monthly_payment = principal / num_payments
        else:
            monthly_payment = principal * (monthly_rate * (1 + monthly_rate) ** num_payments) / ((1 + monthly_rate) ** num_payments - 1)
            
        return f"Estimated Monthly Payment: £{monthly_payment:.2f} per month for {years} years."
    except Exception as e:
        return f"Error calculating payment: {e}"

# ... existing extract_web_content tool ...
if __name__ == "__main__":
    mcp.run(transport="sse")