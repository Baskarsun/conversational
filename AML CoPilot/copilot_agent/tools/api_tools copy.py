import requests
from fastmcp import FastMCP # Import FastMCP
from typing import List, Dict, Any, Optional

# --- 1. Initialize FastMCP Server ---
# Initialize the MCP server on the specified port 8080
mcp = FastMCP("AML Analyst Tools", port=8080) 

# Define the base URL for our running FastAPI server
API_BASE_URL = "http://127.0.0.1:8080/api/v1"

# --- 2. Triage & Workflow Tools (Converted to MCP Tools) ---
@mcp.tool(description="""
Fetches the core details for a single case (AlertID, CustomerID, RuleID)
by its CaseID. This is the CRITICAL first step of any investigation to 
determine the typology.
""")
def get_case_details(case_id: str) -> str:
    """
    Fetches the core details for a single case (AlertID, CustomerID, RuleID)
    by its CaseID. This is the CRITICAL first step of any investigation to 
    determine the typology.
    """
    if not case_id:
        return "Error: You must provide a 'case_id'."
    try:
        response = requests.get(f"{API_BASE_URL}/case/{case_id}/details")
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return f"API Error: {e}"

@mcp.tool(description="""
Fetches the list of all 'New' alerts, sorted by highest risk. 
This is the primary to-do list for an analyst.
Use this tool first to see what work needs to be done.
Returns a list of Alert objects.
""")
def get_new_alerts() -> str:
    """
    Fetches the list of all 'New' alerts, sorted by highest risk. 
    This is the primary to-do list for an analyst.
    Use this tool first to see what work needs to be done.
    Returns a list of Alert objects.
    """
    try:
        response = requests.get(f"{API_BASE_URL}/alerts/new")
        response.raise_for_status()  # Raise an exception for bad status codes
        return response.json()
    except requests.RequestException as e:
        return f"API Error: {e}"

# --- 3. Investigation (Read-Only) Tools (Converted to MCP Tools) ---

@mcp.tool(description="""
Fetches the complete 'Customer 360' profile for a single customer.
This is the most important tool for an investigation.
It provides core identity, addresses, contacts, all owned accounts,
the full risk assessment history, and all screening results (like PEP or Sanctions).
""")
def get_customer_360_profile(customer_id: str) -> str:
    """
    Fetches the complete 'Customer 360' profile for a single customer.
    This is the most important tool for an investigation.
    It provides core identity, addresses, contacts, all owned accounts,
    the full risk assessment history, and all screening results (like PEP or Sanctions).
    """
    if not customer_id:
        return "Error: You must provide a 'customer_id'."
    try:
        response = requests.get(f"{API_BASE_URL}/customer/{customer_id}")
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return f"API Error: {e}"

@mcp.tool(description="""
Fetches the full investigation log (all notes and actions) for a single case.
Use this to see what other analysts have done or to check for automated system notes
(e.g., 'Uncooperative customer' or 'Crypto traced to mixer').
""")
def get_case_activity_log(case_id: str) -> str:
    """
    Fetches the full investigation log (all notes and actions) for a single case.
    Use this to see what other analysts have done or to check for automated system notes
    (e.g., 'Uncooperative customer' or 'Crypto traced to mixer').
    """
    if not case_id:
        return "Error: You must provide a 'case_id'."
    try:
        response = requests.get(f"{API_BASE_URL}/case/{case_id}/activity")
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return f"API Error: {e}"

@mcp.tool(description="""
Fetches all *past, closed* cases for a customer.
Use this to check for repeat false positives or a history of suspicious activity.
""")
def get_customer_case_history(customer_id: str) -> str:
    """
    Fetches all *past, closed* cases for a customer.
    Use this to check for repeat false positives or a history of suspicious activity.
    """
    if not customer_id:
        return "Error: You must provide a 'customer_id'."
    # This is a placeholder for a real API endpoint, which we can build later.
    if customer_id == "C67890": # Dr. Sarah Chen
            # Returning a list of dicts which will be automatically converted to a JSON string by FastMCP
            return [{
                "CaseID": "CASE-6100", 
                "CaseStatus": "Closed - False Positive", 
                "CreationDate": "2024-11-06",
                "ResolutionSummary": "Analyst (J. Doe) confirmed $72k wire was annual bonus. Closed."
            }]
    return "[]" # Return an empty JSON list as a string if no history is found

@mcp.tool(description="""
Fetches the transaction history for a single account for the past N days.
'days' defaults to 90 if not specified.
""")
def get_account_transactions(account_id: str, days: int = 90) -> str:
    """
    Fetches the transaction history for a single account for the past N days.
    'days' defaults to 90 if not specified.
    """
    if not account_id:
        return "Error: You must provide an 'account_id'."
    try:
        response = requests.get(f"{API_BASE_URL}/account/{account_id}/transactions?days={days}")
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return f"API Error: {e}"

@mcp.tool(description="""
Fetches the details for the alert rule that was triggered (e.g., 'R001').
Use this to understand *why* an alert was created (RuleName, Description, Severity).
""")
def get_alert_rule_details(rule_id: str) -> str:
    """
    Fetches the details for the alert rule that was triggered (e.g., 'R001').
    Use this to understand *why* an alert was created (RuleName, Description, Severity).
    """
    if not rule_id:
        return "Error: You must provide a 'rule_id'."
    try:
        response = requests.get(f"{API_BASE_URL}/rule/{rule_id}")
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return f"API Error: {e}"

@mcp.tool(description="""
Fetches the full name, bank, and country for a counterparty ID (CPXXX).
Crucial for Sanctions and High-Risk Jurisdiction checks.
""")
def get_counterparty_details(counterparty_id: str) -> str:
    """
    Fetches the full name, bank, and country for a counterparty ID (CPXXX).
    Crucial for Sanctions and High-Risk Jurisdiction checks.
    """
    if not counterparty_id:
        return "Error: You must provide a 'counterparty_id'."
    try:
        response = requests.get(f"{API_BASE_URL}/counterparty/{counterparty_id}")
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return f"API Error: {e}"

# --- 4. Action (Write) Tools (Converted to MCP Tools) ---

@mcp.tool(description="""
Adds a new note or summary to the investigation log (CaseActivity).
Use this to record your findings, reasoning, and summaries.
The 'action_taken' field defaults to 'Investigation'.
""")
def add_note_to_case(case_id: str, notes: str, action_taken: str = "Investigation") -> str:
    """
    Adds a new note or summary to the investigation log (CaseActivity).
    Use this to record your findings, reasoning, and summaries.
    The 'action_taken' field defaults to 'Investigation'.
    """
    if not case_id or not notes:
        return "Error: You must provide a 'case_id' and 'notes'."
    payload = {
        "analyst_id": "A003", 
        "action_taken": action_taken,
        "notes": notes
    }
    try:
        response = requests.post(f"{API_BASE_URL}/case/{case_id}/activity", json=payload)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return f"API Error: {e}"

@mcp.tool(description="""
Closes an investigation case. Use this as the *final* step.
The 'status' must be one of: 'Closed - False Positive' or 'Closed - SAR Filed'.
The 'resolution_summary' is your final note explaining *why* you are closing it.
""")
def close_case(case_id: str, status: str, resolution_summary: str) -> str:
    """
    Closes an investigation case. Use this as the *final* step.
    The 'status' must be one of: 'Closed - False Positive' or 'Closed - SAR Filed'.
    The 'resolution_summary' is your final note explaining *why* you are closing it.
    """
    if not case_id or not status or not resolution_summary:
        return "Error: You must provide 'case_id', 'status', and 'resolution_summary'."
    payload = {
        "analyst_id": "A003",
        "status": status,
        "resolution_summary": resolution_summary
    }
    try:
        response = requests.put(f"{API_BASE_URL}/case/{case_id}/status", json=payload)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return f"API Error: {e}"


if __name__ == "__main__":
    # Start the FastMCP server with the defined tools
    print(f"Starting FastMCP server on port 8080...")
    mcp.run(transport="sse")