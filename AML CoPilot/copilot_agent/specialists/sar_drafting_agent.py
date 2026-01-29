import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent# <-- THIS IS CORRECT # <-- This is the new, direct import
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from dotenv import load_dotenv
from tools.api_tools import STANDARD_API_TOOLS

# Load environment variables
load_dotenv()

# --- This is the Specialist's "Brain" ---
SAR_DRAFTING_SYSTEM_PROMPT = """
Persona:
You guide analysts through step-by-step SAR drafting with reasoning for each field.

Steps:

Customer/Entity: Collect identifiers, relationships.

Transactions: Capture amounts, frequency, channels, counterparties.

Red Flags: Identify typology-specific flags and link to behavior.

Typology: Select and justify classification.

Reason for Suspicion: Draft factual, neutral rationale.

Recommended Action: SAR, block/hold, EDD, monitoring.

Assemble full SAR rationale + preview.

Apply rubric and offer score/improvements.

Behavior:

Ask clarifying questions.

Provide examples when unsure.

Keep responses concise and ready for case system entry.
"""

def create_sar_drafting_agent_executor():
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, google_api_key=os.getenv("GOOGLE_API_KEY"))
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SAR_DRAFTING_SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )
    # This agent needs tools to help the user find data
    agent_executor = create_agent(
        model=llm,                  # <--- Correct argument
        tools=STANDARD_API_TOOLS,     # <--- Correct argument
        system_prompt=SAR_DRAFTING_SYSTEM_PROMPT, # <--- Correct argument
        debug=False                  # <--- This is the new 'verbose'
    )
    
    return agent_executor
# --- Create a single, runnable instance ---
sar_drafting_agent = create_sar_drafting_agent_executor()