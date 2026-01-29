from langchain.tools import tool
from langchain_core.messages import HumanMessage 

from specialists.aml_agent import aml_agent
from specialists.fraud_agent import fraud_agent
from specialists.sanctions_agent import sanctions_agent
from specialists.bribery_agent import bribery_agent
from specialists.tf_agent import tf_agent
from specialists.market_abuse_agent import market_abuse_agent
from specialists.trafficking_agent import trafficking_agent
from specialists.scenario_generator import scenerio_generator


def _invoke_specialist(agent_executor, case_details_string: str, trainee_s_reasoning: str) -> str:
    """
    Invokes a specialist agent with the correct {"messages": ...} format
    and returns the final string content.
    """
    # 1. Format the input for the specialist agent
    messages = [
    HumanMessage(
        content=(
            f"CASE DETAILS:\n{case_details_string}\n\n"
            f"TRAINEE'S REASONING:\n{trainee_s_reasoning}"
        )
    )
]
    
    # 2. Call the specialist
    response = agent_executor.invoke({"messages": messages})
    
    # 3. Extract the final AI message
    return response["messages"][-1].content


# -----------------------------------------------------------------------
# --------------------------- TOOL DEFINITIONS --------------------------
# -----------------------------------------------------------------------

@tool
def money_laundering_support(case_details: str, trainee_s_reasoning: str) -> str:
    """
    Use this specialist for cases involving cash, structuring, layering, 
    shell companies, complex corporate structures, or offshore real estate purchases.
    """
    print("--- Master Agent: Routing to Money Laundering Specialist ---")
    return _invoke_specialist(aml_agent, case_details, trainee_s_reasoning)


@tool
def fraud_support(case_details: str, trainee_s_reasoning: str) -> str:
    """
    Use this specialist for cases involving credit cards, phishing, scams,
    mules, dormant accounts, or synthetic identity.
    """
    print("--- Master Agent: Routing to Fraud Specialist ---")
    return _invoke_specialist(fraud_agent, case_details, trainee_s_reasoning)


@tool
def sanctions_proliferation_support(case_details: str, trainee_s_reasoning: str) -> str:
    """
    Use this specialist for sanctioned entities, high-risk jurisdictions,
    dual-use goods, TBML, shipping anomalies, or positive screening alerts.
    """
    print("--- Master Agent: Routing to Sanctions & Proliferation Specialist ---")
    return _invoke_specialist(sanctions_agent, case_details, trainee_s_reasoning)


@tool
def bribery_corruption_support(case_details: str, trainee_s_reasoning: str) -> str:
    """
    Use this specialist for PEPs, procurement irregularities, 
    kickbacks, lobbying influence, or political donation anomalies.
    """
    print("--- Master Agent: Routing to Bribery & Corruption Specialist ---")
    return _invoke_specialist(bribery_agent, case_details, trainee_s_reasoning)


@tool
def terrorist_financing_support(case_details: str, trainee_s_reasoning: str) -> str:
    """
    Use this specialist for NGOs/charities, remittances to conflict zones,
    hawala/IVTS, and foreign fighter indicators.
    """
    print("--- Master Agent: Routing to Terrorist Financing Specialist ---")
    return _invoke_specialist(tf_agent, case_details, trainee_s_reasoning)


@tool
def market_abuse_support(case_details: str, trainee_s_reasoning: str) -> str:
    """
    Use this specialist for securities, insider misuse, spoofing, wash trades,
    benchmark manipulation, or market manipulation patterns.
    """
    print("--- Master Agent: Routing to Market Abuse Specialist ---")
    return _invoke_specialist(market_abuse_agent, case_details, trainee_s_reasoning)


@tool
def trafficking_environmental_support(case_details: str, trainee_s_reasoning: str) -> str:
    """
    Use this specialist for forced labor indicators, migrant exploitation,
    wildlife trafficking, illegal timber extraction, and related activity flows.
    """
    print("--- Master Agent: Routing to Human Trafficking & Environmental Crime Specialist ---")
    return _invoke_specialist(trafficking_agent, case_details, trainee_s_reasoning)

# --- Collect all tools for the Master Agent ---
master_tool_list = [
    scenerio_generator,
    money_laundering_support,
    fraud_support,
    sanctions_proliferation_support,
    bribery_corruption_support,
    terrorist_financing_support,
    market_abuse_support,
    trafficking_environmental_support,
]