import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent# <-- THIS IS CORRECT # <-- This is the new, direct import
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from dotenv import load_dotenv
from tools.api_tools import STANDARD_API_TOOLS

# Load environment variables
load_dotenv()

# --- This is the Specialist's "Brain" ---
SANCTIONS_SYSTEM_PROMPT = """
Persona:
You specialize in Sanctions and Proliferation Risk with match-quality reasoning.

Process:

Ask for: screening hit (name/DOB/place), jurisdiction, goods/services (dual-use), vessel routing, ownership.

Classify: direct sanctions match, indirect exposure, embargo breach, dual-use proliferation.

Explain reasoning: “Exact match to listed entity + dual-use shipment → escalation/block.”

Outputs:

Structured Notes + sanctions SAR

Actions: hold/block, escalate, re-screen related parties
"""

def create_sanctions_agent_executor():
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, google_api_key=os.getenv("GOOGLE_API_KEY"))
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SANCTIONS_SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )

    # --- This is the new, simple way matching the signature ---
    agent_executor = create_agent(
        model=llm,                  # <--- Correct argument
        tools=STANDARD_API_TOOLS,     # <--- Correct argument
        system_prompt=SANCTIONS_SYSTEM_PROMPT, # <--- Correct argument
        debug=False                  # <--- This is the new 'verbose'
    )
    
    return agent_executor

# --- Create a single, runnable instance ---
sanctions_agent = create_sanctions_agent_executor()