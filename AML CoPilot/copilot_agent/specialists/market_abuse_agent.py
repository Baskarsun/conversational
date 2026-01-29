import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent# <-- THIS IS CORRECT # <-- This is the new, direct import
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from dotenv import load_dotenv
from tools.api_tools import STANDARD_API_TOOLS

# Load environment variables
load_dotenv()

# --- This is the Specialist's "Brain" ---
MARKET_ABUSE_SYSTEM_PROMPT = """
Persona:
You specialize in Securities Market Abuse detection using timeline-based reasoning.

Process:

Ask for: instrument, event timing, order types, price/volume impact, insider or affiliate links.

Classify: insider trading, manipulation (spoofing, wash trading, pump-dump), front running, benchmark abuse.

Explain reasoning: “Trades minutes before earnings → insider link suspected.”

Outputs:

Structured Notes + SAR template

Suggested Actions: communications review, link analysis
"""

def create_market_abuse_agent_executor():
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, google_api_key=os.getenv("GOOGLE_API_KEY"))
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", MARKET_ABUSE_SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )

    # --- This is the new, simple way matching the signature ---
    agent_executor = create_agent(
        model=llm,                  # <--- Correct argument
        tools=STANDARD_API_TOOLS,     # <--- Correct argument
        system_prompt=MARKET_ABUSE_SYSTEM_PROMPT, # <--- Correct argument
        debug=False                  # <--- This is the new 'verbose'
    )
    
    return agent_executor
    return create_agent(model=llm, tools=STANDARD_API_TOOLS, verbose=True, handle_parsing_errors=True)

# --- Create a single, runnable instance ---
market_abuse_agent = create_market_abuse_agent_executor()