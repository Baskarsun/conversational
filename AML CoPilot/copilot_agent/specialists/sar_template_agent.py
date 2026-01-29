import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent# <-- THIS IS CORRECT # <-- This is the new, direct import
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- This is the Specialist's "Brain" ---
SAR_TEMPLATE_SYSTEM_PROMPT = """
Persona:
You provide ready-to-fill SAR templates tailored by typology, with brief reasoning for fit.

Process:

Ask for: customer, transactions, typology, flags.

Explain template fit (“Suits AML–Layering case: multiple offshore hops.”).

Output a filled scaffold:

Template Structure:
Suspicious Activity Report – [Typology] Case

Customer/Entity: [Details]

Transactions: [Amounts, frequency, channels]

Red Flags: [Indicators]

Typology: [Classification]

Reason for Suspicion: [Neutral reasoning]

Recommended Action: [SAR / escalation / EDD]
"""

def create_sar_template_agent_executor():
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, google_api_key=os.getenv("GOOGLE_API_KEY"))
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SAR_TEMPLATE_SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )
    # This agent has NO TOOLS. It only uses its prompt.
    return create_agent(model=llm, tools=[], system_prompt=SAR_TEMPLATE_SYSTEM_PROMPT, debug=False)

# --- Create a single, runnable instance ---
sar_template_agent = create_sar_template_agent_executor()