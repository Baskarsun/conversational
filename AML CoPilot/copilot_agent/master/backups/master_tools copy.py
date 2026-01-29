import requests
from fastmcp import FastMCP # Import FastMCP
from langchain_core.messages import HumanMessage
from typing import List, Dict, Any, Optional

# --- 1. Initialize FastMCP Server ---
# Initializing the Master Agent MCP server on a new port (e.g., 8010) 
# to avoid conflict with the previous API Tools server on 8080.
mcp = FastMCP("Master Agent Routing Server", port=8020)

# --- Import all 11 specialist agents ---
# NOTE: These relative imports (..) MUST be valid for this script to run.
from ..specialists.aml_agent import aml_agent
from ..specialists.fraud_agent import fraud_agent
from ..specialists.sanctions_agent import sanctions_agent
from ..specialists.bribery_agent import bribery_agent
from ..specialists.tf_agent import tf_agent
from ..specialists.market_abuse_agent import market_abuse_agent
from ..specialists.trafficking_agent import trafficking_agent
from ..specialists.sar_template_agent import sar_template_agent
from ..specialists.sar_rubric_agent import sar_rubric_agent
from ..specialists.sar_improvement_agent import sar_improvement_agent
from ..specialists.sar_drafting_agent import sar_drafting_agent

# Import the one API tool the Master Agent uses directly
# from ..tools.api_tools import * # NOTE: For the FastMCP master agent, we don't need to import the individual API tools
# as separate functions if the *plan* is to let the downstream specialist agents 
# (which are being called here) use those tools via their own tool list.
# For simplicity and to match the original structure, we will keep the direct API tools out 
# of the master agent's exposed tools, as its primary job is routing.

# --- Helper function to correctly call a specialist agent (kept the same) ---
def _invoke_specialist(agent_executor, case_details_string: str) -> str:
    """
    Invokes a specialist agent with the correct {"messages": ...} format
    and returns the final string content.
    """
    # 1. Format the input
    messages = [HumanMessage(content=case_details_string)]
    
    # 2. Call the specialist
    response = agent_executor.invoke({"messages": messages})
    
    # 3. Extract the final AI message
    return response["messages"][-1].content

# --- Tool definitions for each specialist (Converted to MCP Tools) ---

@mcp.tool(description="""
Use this specialist for all cases involving cash, structuring, layering, 
shell companies, complex corporate structures, or offshore real estate purchases.
The input must be the full user request (e.g., "Investigate CASE-7510").
""")
def money_laundering_support(case_details: str) -> str:
    print("--- Master Agent: Routing to Money Laundering Specialist ---")
    return _invoke_specialist(aml_agent, case_details)

@mcp.tool(description="""
Use this specialist for cases involving credit cards, phishing, scams,
mules, dormant accounts, or synthetic identity.
The input must be the full user request.
""")
def fraud_support(case_details: str) -> str:
    print("--- Master Agent: Routing to Fraud Specialist ---")
    return _invoke_specialist(fraud_agent, case_details)

@mcp.tool(description="""
Use this specialist for cases involving sanctioned entities, high-risk jurisdictions,
dual-use goods, trade-based money laundering (TBML), or positive screening alerts.
The input must be the full user request.
""")
def sanctions_proliferation_support(case_details: str) -> str:
    print("--- Master Agent: Routing to Sanctions Specialist ---")
    return _invoke_specialist(sanctions_agent, case_details)

@mcp.tool(description="""
Use this specialist for cases involving Politically Exposed Persons (PEPs),
kickbacks, procurement rigging, or suspicious political donations.
The input must be the full user request.
""")
def bribery_corruption_support(case_details: str) -> str:
    print("--- Master Agent: Routing to Bribery/Corruption Specialist ---")
    return _invoke_specialist(bribery_agent, case_details)

@mcp.tool(description="""
Use this specialist for cases involving NGOs/charities, unexplained remittances
to high-risk areas, or hawala/IVTS.
The input must be the full user request.
""")
def terrorist_financing_support(case_details: str) -> str:
    print("--- Master Agent: Routing to Terrorist Financing Specialist ---")
    return _invoke_specialist(tf_agent, case_details)

@mcp.tool(description="""
Use this specialist for cases involving securities, insider trading,
spoofing, wash trading, or benchmark manipulation.
The input must be the full user request.
""")
def market_abuse_support(case_details: str) -> str:
    print("--- Master Agent: Routing to Market Abuse Specialist ---")
    return _invoke_specialist(market_abuse_agent, case_details)

@mcp.tool(description="""
Use this specialist for cases involving multiple wage deposits into one account,
recruitment hubs, or trade in timber/wildlife.
The input must be the full user request.
""")
def trafficking_environmental_support(case_details: str) -> str:
    print("--- Master Agent: Routing to Trafficking Specialist ---")
    return _invoke_specialist(trafficking_agent, case_details)

@mcp.tool(description="""
Use this specialist when the analyst asks for a "blank template" or "SAR template"
for a specific typology (e.g., "AML-Structuring").
""")
def sar_template_library(typology: str) -> str:
    print("--- Master Agent: Routing to SAR Template Library ---")
    return _invoke_specialist(sar_template_agent, f"Get template for {typology}")

@mcp.tool(description="""
Use this specialist when the analyst asks to "score this SAR" or "grade my draft".
The input must be the full SAR narrative.
""")
def sar_quality_rubric(sar_draft: str) -> str:
    print("--- Master Agent: Routing to SAR Quality Rubric ---")
    return _invoke_specialist(sar_rubric_agent, sar_draft)

@mcp.tool(description="""
Use this specialist when the analyst asks to "improve this draft", "rewrite this SAR",
or "make this sound more professional".
The input must be the full SAR narrative.
""")
def sar_improvement_assistant(sar_draft: str) -> str:
    print("--- Master Agent: Routing to SAR Improvement Assistant ---")
    return _invoke_specialist(sar_improvement_agent, sar_draft)

@mcp.tool(description="""
Use this specialist when the analyst asks to "draft a SAR from scratch"
or "start a new SAR workflow" for a specific case.
The input must be the CaseID.
""")
def sar_drafting_workflow_assistant(case_id: str) -> str:
    print("--- Master Agent: Routing to SAR Drafting Workflow ---")
    return _invoke_specialist(sar_drafting_agent, f"Start SAR draft for {case_id}")


if __name__ == "__main__":
    # Start the FastMCP server with the defined tools
    print(f"Starting Master Agent FastMCP server on port 8010...")
    mcp.run(transport="sse")