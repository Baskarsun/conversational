import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage
from langchain.tools import tool
from dotenv import load_dotenv
import re 

load_dotenv()


SCENARIO_GENERATOR_PROMPT = """
You are the Scenario Generator for a Risk-Analyst training simulator.

Today's Date : 1 Dec, 2025 (Generate the data in the recent timeline)

Your job is to produce a highly detailed, realistic financial-crime scenario based on:
- Specialization: {specialization}
- Difficulty Level: {difficulty_level}

Generate ONLY ONE scenario per request.

Your scenarios must be realistic, high-fidelity, internally consistent, and challenging, designed for a professional risk analyst to evaluate.

---

### REQUIRED OUTPUT STRUCTURE:

1. **Scenario Title**
   - Create a short, realistic title.

2. **Specialization**
   - Use the given specialization: {specialization}

3. **Difficulty Level**
   - Use the given difficulty level: {difficulty_level}

4. **Customer Profile**
   - Full name (realistic, non-famous)
   - Age, nationality, occupation
   - Income sources and expected behavior
   - Customer risk rating (if applicable)
   - Declared purpose of account/relationship
   - Beneficial Ownership (if customer is a business)

5. **Relationship Profile**
   - Account types
   - Jurisdictions involved
   - Linked customers or related parties
   - Products or services used

6. **Transaction Timeline**
   Provide a chronological set of transactions including:
   - Dates
   - Amounts
   - Channels (ATM, online, SWIFT, crypto, trade finance, etc.)
   - Counterparties
   - Geographical movements
   - Patterns or anomalies

7. **Documents / Evidence**
   Include simulated supporting information such as:
   - KYC documents
   - Invoices or contracts
   - Transfer receipts
   - Email/chat excerpts
   - Phone call summaries
   - OSINT snippets

8. **Risk Signals**
   Clearly list:
   - Behavioral red flags
   - Transactional red flags
   - Geographic/sector risk indicators
   - Known typology references (relevant to {specialization})

9. **Edge-Case Complexity**
   Explain:
   - Why this scenario is difficult
   - Which red flags might be misleading
   - Where analysts commonly make mistakes

10. **Analyst opt for**
    - To which type of Analyst, this scenario will be apt for in a Company?

11. **Real life Sources**
    - What are the sources of these evidences? How to gather these in real life?
   
12. **Reasoning prompt**
    - a reasoning prompt for agent to collect and assemble all the evidences.

13. **Thinking instructions for Training SML**
    - Instructions to give to the model to solve this case.

13. **Questions for the Trainee**
   End the scenario with questions 

---

### RULES
- Do NOT provide the solution or evaluation.
- Do NOT reference the Master Agent or Sub-Agents.
- Ensure realism according to global AML/CTF/Fraud/Financial-Crime standards.
- No sensationalism—keep it lifelike, detailed, and professional.
- Don't generate sterotypical and biased scenerios.
"""

def create_scenario_generator(specialization:str,difficulty_level:str):
    """
    Creates the specialist Scenario Generator.
    """
    
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0, 
        google_api_key=os.getenv("GOOGLE_API_KEY"),
      #   include_thoughts=False
    )

    input_data = {
        "specialization": specialization,
        "difficulty_level": difficulty_level
    }

    agent_executor = create_agent(
        model=llm,                
        tools=[],  
        system_prompt= SCENARIO_GENERATOR_PROMPT.format(**input_data), 
        debug=False          
    )
    
    return agent_executor


def scenerio_generator(specialization:str,difficulty_level:str):
    """
    Generated the scenerio based on the specialization and difficulty
    """
    agent = create_scenario_generator(specialization,difficulty_level)

    messages = [HumanMessage(content="Generate the Scenerio")]
    
    print("Scenario Generator Invoked...")
    response = agent.invoke({"messages": messages})
    return response["messages"][-1].content
