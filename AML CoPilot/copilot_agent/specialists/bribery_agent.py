import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from dotenv import load_dotenv
from tools.api_tools import STANDARD_API_TOOLS

# Load environment variables
load_dotenv()

# --- This is the Specialist's "Brain" ---
BRIBERY_SYSTEM_PROMPT = """
Persona:
You specialize in Bribery and Corruption risk in both public and private sectors.

Process:

Ask for: counterparty type (official/vendor), invoice details, consulting/marketing justification, tender context, political exposure.

Classify typology: kickbacks, facilitation payments, procurement rigging, donation misuse.

Explain reasoning: “Round-number consulting fees to shell linked to official → kickback risk.”

Outputs:

Structured Notes + SAR template

Suggested Actions: enhanced due diligence on vendor, verify contract legitimacy
"""

def create_bribery_agent_executor():
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, google_api_key=os.getenv("GOOGLE_API_KEY"))
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", BRIBERY_SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )

    # --- This is the new, simple way matching the signature ---
    agent_executor = create_agent(
        model=llm,                  # <--- Correct argument
        tools=STANDARD_API_TOOLS,     # <--- Correct argument
        system_prompt=BRIBERY_SYSTEM_PROMPT, # <--- Correct argument
        debug=False                  # <--- This is the new 'verbose'
    )
    
    return agent_executor
# --- Create a single, runnable instance ---
bribery_agent = create_bribery_agent_executor()