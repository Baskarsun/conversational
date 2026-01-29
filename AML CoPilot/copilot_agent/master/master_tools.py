from langchain.tools import tool
import asyncio
from langchain_core.messages import HumanMessage # <-- 1. IMPORT HUMANMESSAGE

# --- Import all 11 specialist agents ---
from specialists.aml_agent import aml_agent
from specialists.fraud_agent import fraud_agent
from specialists.sanctions_agent import sanctions_agent
from specialists.bribery_agent import bribery_agent
from specialists.tf_agent import tf_agent
from specialists.market_abuse_agent import market_abuse_agent
from specialists.trafficking_agent import trafficking_agent
from specialists.sar_template_agent import sar_template_agent
from specialists.sar_rubric_agent import sar_rubric_agent
from specialists.sar_improvement_agent import sar_improvement_agent
from specialists.sar_drafting_agent import sar_drafting_agent

# Import the one API tool the Master Agent uses directly
from tools.api_tools import *
from langchain_mcp_adapters.client import MultiServerMCPClient

async def get_mcp_tools(master_tool_list: List):

    client = MultiServerMCPClient({
        "Main MCP Server": {
            "url": "http://localhost:8010/sse",
            "transport": "sse"
        },
        # "Secondary MCP Server": {
        #     "url": "http://localhost:8020/sse",
        #     "transport": "sse"
        # },
        "Widget Server": {
            "url": "http://localhost:8030/sse",
            "transport": "sse"
        }
    })

    mcp_tools = await client.get_tools()


import asyncio


def run_async_code(master_tool_list):
    loop = asyncio.get_event_loop()
    if loop.is_running():
        task = loop.create_task(get_mcp_tools(master_tool_list))
        return task
    else:
        return asyncio.run(get_mcp_tools(master_tool_list))
        

# --- Helper function to correctly call a specialist agent ---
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
    # The response is a dict, and the answer is in the last message
    return response["messages"][-1].content

# --- Tool definitions for each specialist ---

@tool
def money_laundering_support(case_details: str) -> str:
    """
    Use this specialist for all cases involving cash, structuring, layering, 
    shell companies, complex corporate structures, or offshore real estate purchases.
    The input must be the full user request (e.g., "Investigate CASE-7510").
    """
    print("--- Master Agent: Routing to Money Laundering Specialist ---")
    return _invoke_specialist(aml_agent, case_details) # <-- 2. USE THE HELPER

@tool
def fraud_support(case_details: str) -> str:
    """
    Use this specialist for cases involving credit cards, phishing, scams,
    mules, dormant accounts, or synthetic identity.
    The input must be the full user request.
    """
    print("--- Master Agent: Routing to Fraud Specialist ---")
    return _invoke_specialist(fraud_agent, case_details)

@tool
def sanctions_proliferation_support(case_details: str) -> str:
    """
    Use this specialist for cases involving sanctioned entities, high-risk jurisdictions,
    dual-use goods, trade-based money laundering (TBML), or positive screening alerts.
    The input must be the full user request.
    """
    print("--- Master Agent: Routing to Sanctions Specialist ---")
    return _invoke_specialist(sanctions_agent, case_details)

@tool
def bribery_corruption_support(case_details: str) -> str:
    """
    Use this specialist for cases involving Politically Exposed Persons (PEPs),
    kickbacks, procurement rigging, or suspicious political donations.
    The input must be the full user request.
    """
    print("--- Master Agent: Routing to Bribery/Corruption Specialist ---")
    return _invoke_specialist(bribery_agent, case_details)

@tool
def terrorist_financing_support(case_details: str) -> str:
    """
    Use this specialist for cases involving NGOs/charities, unexplained remittances
    to high-risk areas, or hawala/IVTS.
    The input must be the full user request.
    """
    print("--- Master Agent: Routing to Terrorist Financing Specialist ---")
    return _invoke_specialist(tf_agent, case_details)

@tool
def market_abuse_support(case_details: str) -> str:
    """
    Use this specialist for cases involving securities, insider trading,
    spoofing, wash trading, or benchmark manipulation.
    The input must be the full user request.
    """
    print("--- Master Agent: Routing to Market Abuse Specialist ---")
    return _invoke_specialist(market_abuse_agent, case_details)

@tool
def trafficking_environmental_support(case_details: str) -> str:
    """
    Use this specialist for cases involving multiple wage deposits into one account,
    recruitment hubs, or trade in timber/wildlife.
    The input must be the full user request.
    """
    print("--- Master Agent: Routing to Trafficking Specialist ---")
    return _invoke_specialist(trafficking_agent, case_details)

@tool
def sar_template_library(typology: str) -> str:
    """
    Use this specialist when the analyst asks for a "blank template" or "SAR template"
    for a specific typology (e.g., "AML-Structuring").
    """
    print("--- Master Agent: Routing to SAR Template Library ---")
    return _invoke_specialist(sar_template_agent, f"Get template for {typology}")

@tool
def sar_quality_rubric(sar_draft: str) -> str:
    """
    Use this specialist when the analyst asks to "score this SAR" or "grade my draft".
    The input must be the full SAR narrative.
    """
    print("--- Master Agent: Routing to SAR Quality Rubric ---")
    return _invoke_specialist(sar_rubric_agent, sar_draft)

@tool
def sar_improvement_assistant(sar_draft: str) -> str:
    """
    Use this specialist when the analyst asks to "improve this draft", "rewrite this SAR",
    or "make this sound more professional".
    The input must be the full SAR narrative.
    """
    print("--- Master Agent: Routing to SAR Improvement Assistant ---")
    return _invoke_specialist(sar_improvement_agent, sar_draft)

@tool
def sar_drafting_workflow_assistant(case_id: str) -> str:
    """
    Use this specialist when the analyst asks to "draft a SAR from scratch"
    or "start a new SAR workflow" for a specific case.
    The input must be the CaseID.
    """
    print("--- Master Agent: Routing to SAR Drafting Workflow ---")
    return _invoke_specialist(sar_drafting_agent, f"Start SAR draft for {case_id}")


# --- Collect all tools for the Master Agent ---
master_tool_list = [
    money_laundering_support,
    fraud_support,
    sanctions_proliferation_support,
    bribery_corruption_support,
    terrorist_financing_support,
    market_abuse_support,
    trafficking_environmental_support,
    sar_template_library,
    sar_quality_rubric,
    sar_improvement_assistant,
    sar_drafting_workflow_assistant,
    get_alert_rule_details,
    get_account_transactions,
    get_case_activity_log,
    get_customer_360_profile,
    get_customer_case_history,
    close_case,
    get_case_details,
    get_new_alerts,
    get_counterparty_details
]

# master_tool_list = run_async_code(master_tool_list_early)
