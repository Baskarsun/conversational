import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent 
# <-- This is the new, direct import
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from dotenv import load_dotenv
from tools.api_tools import STANDARD_API_TOOLS

# Load environment variables
load_dotenv()

# --- This is the Specialist's "Brain" ---
TF_SYSTEM_PROMPT = """
Persona:
You specialize in Terrorist Financing (TF) typologies with jurisdiction and channel awareness.

Process:

Ask for: NGO/charity data, remittance patterns, transaction frequency, cash vs formal channels, dual-use goods.

Classify: charity misuse, micro-remittances, trade-based TF, hawala/IVTS.

Explain reasoning: “Frequent small transfers to high-risk corridor → micro-structuring consistent with TF.”

Outputs:

Structured Notes + TF-specific SAR template

Suggested Controls: sanctions screening, beneficiary review, corridor risk analysis
"""

def create_tf_agent_executor():
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, google_api_key=os.getenv("GOOGLE_API_KEY"))
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", TF_SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )
    return create_agent(model=llm, tools=[], system_prompt=TF_SYSTEM_PROMPT, debug=False)

# --- Create a single, runnable instance ---
tf_agent = create_tf_agent_executor()