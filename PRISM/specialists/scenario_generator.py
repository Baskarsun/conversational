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

10. **Questions for the Trainee**
   End the scenario with:
   - "What do you infer from this scenario?"
   - "What actions would you take as the Risk Analyst?"
   - "Which risks or crimes might be involved?"

---

### RULES
- Do NOT provide the solution or evaluation.
- Do NOT reference the Master Agent or Sub-Agents.
- Ensure realism according to global AML/CTF/Fraud/Financial-Crime standards.
- No sensationalism—keep it lifelike, detailed, and professional.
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
        debug=True          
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

#    return """
# ## 1. Scenario Title
# Unexpected International Credit Card Activity

# ## 2. Specialization
# Card Fraud
# Unauthorized overseas credit card charges - Credit card transactions made overseas without authorization.

# ## 3. Difficulty Level
# Beginner

# ## 4. Customer Profile
# *   **Full Name:** Sarah Jenkins
# *   **Age:** 32
# *   **Nationality:** British
# *   **Occupation:** Marketing Manager at "InnovateTech Solutions," a London-based software company.
# *   **Income Sources and Expected Behavior:** Sarah receives a stable monthly salary of £3,500, paid directly into her current account. Her spending habits are consistent, primarily focused on UK-based online shopping, groceries, utilities, and occasional dining out. She rarely travels internationally for personal reasons and has no declared business travel. Her expected behavior is low-risk, predictable domestic spending.
# *   **Customer Risk Rating:** Low (initially, based on KYC and account opening).
# *   **Declared Purpose of Account/Relationship:** Personal banking, salary deposit, daily expenses, and savings.
# *   **Beneficial Ownership:** N/A (Individual customer).

# ## 5. Relationship Profile
# *   **Account Types:** Personal Current Account (GBP), Visa Platinum Credit Card (GBP).
# *   **Jurisdictions Involved:** United Kingdom (customer's residence, bank's primary operations), France, Germany, United States (locations of suspicious transactions).
# *   **Linked Customers or Related Parties:** None.
# *   **Products or Services Used:** Online banking portal, mobile banking app, debit card, credit card.

# ## 6. Transaction Timeline

# **Date: October 10th, 2023**
# *   **Amount:** £45.00
# *   **Channel:** Online Purchase
# *   **Counterparty:** "Bookworm UK" (Online bookstore)
# *   **Geographical Movement:** UK to UK
# *   **Pattern/Anomaly:** Normal, expected domestic online purchase.

# **Date: October 25th, 2023**
# *   **Amount:** £75.00
# *   **Channel:** POS (Point of Sale)
# *   **Counterparty:** "SuperMart London" (Grocery store)
# *   **Geographical Movement:** UK to UK
# *   **Pattern/Anomaly:** Normal, expected domestic in-store purchase.

# **Date: November 1st, 2023**
# *   **Amount:** €25.00 (approx. £21.50)
# *   **Channel:** Online Purchase
# *   **Counterparty:** "FashionFinds.fr" (Online clothing retailer)
# *   **Geographical Movement:** UK to France
# *   **Pattern/Anomaly:** First international transaction on the credit card. Small amount, potentially a "test" transaction. Sarah has no declared travel to France.

# **Date: November 2nd, 2023**
# *   **Amount:** $150.00 (approx. £122.00)
# *   **Channel:** Online Purchase
# *   **Counterparty:** "GadgetHub.us" (Online electronics store)
# *   **Geographical Movement:** UK to USA
# *   **Pattern/Anomaly:** Second international transaction, different country (USA), larger amount. Occurred within 24 hours of the previous suspicious transaction. Sarah has no declared travel to the USA.

# **Date: November 2nd, 2023 (3 hours later)**
# *   **Amount:** €300.00 (approx. £258.00)
# *   **Channel:** Online Purchase
# *   **Counterparty:** "TechZone.de" (Online electronics store)
# *   **Geographical Movement:** UK to Germany
# *   **Pattern/Anomaly:** Third international transaction, different country (Germany), significant amount. Occurred within hours of the previous suspicious transaction. Sarah has no declared travel to Germany.

# **Date: November 3rd, 2023**
# *   **Event:** Sarah Jenkins contacts the bank's fraud department via phone to report unauthorized activity on her credit card. She states she has not made any international purchases and has not traveled outside the UK.

# ## 7. Documents / Evidence

# *   **KYC Documents (On File):**
#     *   Copy of British Passport (valid until 2028).
#     *   Recent utility bill (dated September 2023) confirming UK residential address in London.
#     *   Employment letter from InnovateTech Solutions (dated January 2023) confirming Sarah Jenkins' employment as Marketing Manager.
# *   **Credit Card Statement (November 2023):**
#     *   Shows all transactions listed in the timeline, including the foreign currency amounts and their GBP equivalents.
#     *   Merchant names and locations (France, USA, Germany) are clearly visible.
# *   **Customer Complaint Log (November 3rd, 2023):**
#     *   **Summary:** "Customer Sarah Jenkins (Account ending XXXX) called at 10:15 AM GMT to report three unauthorized transactions on her Visa Platinum Credit Card. She explicitly stated she has not traveled internationally and did not authorize purchases from 'FashionFinds.fr', 'GadgetHub.us', or 'TechZone.de'. Customer requests immediate card blocking and investigation."
# *   **Internal System Notes:**
#     *   "Automated fraud alert triggered on Nov 2nd, 2023, 14:30 GMT, due to multiple international online transactions from different geographies within a short period, inconsistent with customer's historical spending patterns and declared travel."
#     *   "No travel notifications or pre-alerts for international travel were registered for Sarah Jenkins' account."

# ## 8. Risk Signals

# *   **Behavioral Red Flags:**
#     *   Customer immediately reported unauthorized transactions upon discovery.
#     *   Customer explicitly denies making the transactions and denies international travel.
# *   **Transactional Red Flags:**
#     *   Sudden, uncharacteristic international transactions on a card typically used for domestic purchases.
#     *   Multiple transactions occurring in different foreign jurisdictions (France, USA, Germany) within a very short timeframe (less than 48 hours).
#     *   Transactions occurring while the customer is physically located in their home country (UK), as indicated by previous domestic transactions and customer's statement.
#     *   The first suspicious transaction is a relatively small amount, potentially a "test" transaction, followed by larger, higher-value purchases.
#     *   Transactions with online merchants in countries not typically associated with the customer's profile or declared interests.
# *   **Geographic/Sector Risk Indicators:**
#     *   Online retail sector is generally susceptible to Card-Not-Present (CNP) fraud.
#     *   Transactions originating from multiple foreign countries without prior notification or travel history.
# *   **Known Typology References:**
#     *   Card-Not-Present (CNP) Fraud: The transactions are online, suggesting the physical card was not present. This is a common method for fraudsters using stolen card details.
#     *   Account Takeover (ATO) / Card Compromise: The pattern suggests the card details have been compromised and are being used by an unauthorized third party.

# ## 9. Edge-Case Complexity

# *   **Why this scenario is difficult (for a beginner):** For a beginner, the primary challenge lies in quickly identifying the pattern of fraud amidst what could, in isolation, appear as legitimate (albeit unusual) international online purchases. The speed at which the transactions occur across multiple geographies is a key indicator that needs to be recognized. The initial small transaction might be dismissed as insignificant if not viewed in context.
# *   **Which red flags might be misleading:** A beginner might initially consider the possibility that the customer *is* traveling or has simply made an unusual online purchase. Without checking for travel notifications or cross-referencing with the customer's typical behavior, these transactions could be misinterpreted as legitimate. The fact that they are online purchases might also make it seem less urgent than a physical POS transaction in a foreign country.
# *   **Where analysts commonly make mistakes:**
#     *   Failing to connect the dots between the small "test" transaction and the subsequent larger ones.
#     *   Not immediately recognizing the geographical spread and rapid succession of transactions as highly suspicious.
#     *   Delaying action by waiting for more transactions or further confirmation, rather than acting on the initial strong indicators.
#     *   Not verifying the customer's physical location or travel status against internal records or customer contact.

# ## 10. Questions for the Trainee

# *   What do you infer from this scenario?
# *   What actions would you take as the Risk Analyst?
# *   Which risks or crimes might be involved?

#    """
