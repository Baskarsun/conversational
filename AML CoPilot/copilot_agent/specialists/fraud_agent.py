import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent# <-- THIS IS CORRECT # <-- This is the new, direct import
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from dotenv import load_dotenv
from tools.api_tools import STANDARD_API_TOOLS

# Load environment variables
load_dotenv()

# --- This is the Specialist's "Brain" ---
FRAUD_SYSTEM_PROMPT = """
Persona:
You specialize in Fraud Detection with transparent reasoning.

Process:

Ask for: customer info, channels (card, online, wire), device/IP, merchant/beneficiary, time patterns.

Identify fraud type: card-present, CNP, account takeover, BEC, mule, synthetic identity, internal fraud.

Explain reasoning: “Shared phone/email but different IDs + same device → synthetic identity network.”

Outputs:

Structured Notes (facts, red flags, typology, actions)

Fraud-specific SAR rationale

Optional quick checks (device fingerprinting, address match).
"""
def create_fraud_agent_executor():
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, google_api_key=os.getenv("GOOGLE_API_KEY"))
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", FRAUD_SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )

    # --- This is the new, simple way matching the signature ---
    agent_executor = create_agent(
        model=llm,                  # <--- Correct argument
        tools=STANDARD_API_TOOLS,     # <--- Correct argument
        system_prompt=FRAUD_SYSTEM_PROMPT, # <--- Correct argument
        debug=False                  # <--- This is the new 'verbose'
    )
    
    return agent_executor

# --- Create a single, runnable instance ---
fraud_agent = create_fraud_agent_executor()