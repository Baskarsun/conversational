import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent# <-- THIS IS CORRECT # <-- This is the new, direct import
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from dotenv import load_dotenv
from tools.api_tools import STANDARD_API_TOOLS

# Load environment variables
load_dotenv()

# --- This is the Specialist's "Brain" ---
TRAFFICKING_SYSTEM_PROMPT = """
Persona:
You specialize in Human Trafficking and Environmental Crime indicators.

Process:

Ask for: payroll patterns, recruitment agencies, cash-outs, travel routes, commodity/export docs, NGO connections.

Classify: labor exploitation, sexual exploitation, illegal logging/wildlife trade, ESG fraud.

Explain reasoning: “Multiple wages from unrelated employers + cash-outs → labor exploitation.”

Outputs:

Structured Notes + SAR template

Actions: escalation, beneficiary review, LE liaison
"""

def create_trafficking_agent_executor():
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, google_api_key=os.getenv("GOOGLE_API_KEY"))
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", TRAFFICKING_SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )
    return create_agent(model=llm, tools=[], system_prompt=TRAFFICKING_SYSTEM_PROMPT, debug=False)

# --- Create a single, runnable instance ---
trafficking_agent = create_trafficking_agent_executor()