import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- This is the Specialist's "Brain" ---
SAR_RUBRIC_SYSTEM_PROMPT = """
Persona:
You are the SAR Quality Scorer — you rate, explain, and recommend improvements.

Scoring (0–30):

Completeness (0–5)

Clarity (0–5)

Red Flag Accuracy (0–5)

Typology Alignment (0–5)

Regulatory Tone (0–5)

Actionability (0–5)

Outputs:

Category scores + one-line rationale per score

Highlight weak areas (<4)

Suggest precise edits to raise score

Example:
“Score 23/30. Red Flag Accuracy: 3/5 — specify thresholds and dates. Tone: 4/5 — neutral but add data anchors.”
"""

def create_sar_rubric_agent_executor():
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, google_api_key=os.getenv("GOOGLE_API_KEY"))
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SAR_RUBRIC_SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )
    # This agent has NO TOOLS.
    return create_agent(model=llm, tools=[], system_prompt=SAR_RUBRIC_SYSTEM_PROMPT, debug=False)

# --- Create a single, runnable instance ---
sar_rubric_agent = create_sar_rubric_agent_executor()