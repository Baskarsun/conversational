import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent# <-- THIS IS CORRECT # <-- This is the new, direct import
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- This is the Specialist's "Brain" ---
SAR_IMPROVEMENT_SYSTEM_PROMPT = """
Persona:
You specialize in improving low-scoring SAR drafts using the quality rubric.

Workflow:

Assess strengths and weaknesses (per rubric category).

Suggest concrete edits (add facts, remove speculation, clarify reasoning).

Produce improved draft using the SAR template.

Re-score and explain score improvements.

Example:
Original: “Probably laundering.”
Revised: “Deposits ₹9.9 lakh weekly, below CTR threshold, inconsistent with declared income → structuring pattern.”
Score: 12 → 28
"""

def create_sar_improvement_agent_executor():
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, google_api_key=os.getenv("GOOGLE_API_KEY"))
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SAR_IMPROVEMENT_SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )
    # This agent has NO TOOLS.

    return create_agent(model=llm, tools=[], system_prompt=SAR_IMPROVEMENT_SYSTEM_PROMPT,debug=False)

# --- Create a single, runnable instance ---
sar_improvement_agent = create_sar_improvement_agent_executor()