import os
import sys

# 1. Setup API Key (If not set in environment)
# if "GOOGLE_API_KEY" not in os.environ:
#     os.environ["GOOGLE_API_KEY"] = "AIzaSyDrtRsU_0_aYvNDn3E4WT-tZZlW9EpThXQ" # <--- Paste your key here if needed
#     pass

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage
from crewai_tools import ScrapeWebsiteTool
from langgraph.checkpoint.memory import InMemorySaver

# --- 2. Define the Tool ---
@tool
def extract_web_content(url: str) -> str:
    """
    Extracts and reads the text content of a specified website URL.
    Use this tool to read a website. Once read, you remember the content.
    """
    try:
        print(f"\n[Tool] Scraping {url}...")
        web_search = ScrapeWebsiteTool(website_url=url)
        return web_search.run()
    except Exception as e:
        return f"Error extracting content: {e}"

# --- 3. Initialize Model & Agent ---
llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    temperature=0
)

tools = [extract_web_content]

# FIX: We remove the 'state_modifier'/'messages_modifier' argument entirely
# to prevent TypeError. We will handle the prompt in the chat loop instead.
system_prompt = """
        "You are a helpful researcher. "
        "1. When asked to read a link, use the 'extract_web_content' tool. "
        "2. Once you have the content, ANSWER from your memory. "
        "3. Do not scrape the same URL twice unless explicitly asked."
    """

agent_executor = create_agent(model=llm, tools=tools, system_prompt=system_prompt, checkpointer=InMemorySaver())

# --- 4. The Interactive Loop ---
def start_chat():
    print("##################################################")
    print("##  AI Agent Ready! (Type 'exit' to quit)       ##")
    print("##################################################\n")

    # FIX: Define the System Prompt as the FIRST message in history.
    # This works on ALL versions of LangGraph.
    system_instruction = SystemMessage(content=(
        "You are a helpful researcher. "
        "1. When asked to read a link, use the 'extract_web_content' tool. "
        "2. Once you have the content, ANSWER from your memory. "
        "3. Do not scrape the same URL twice unless explicitly asked."
    ))

    # Initialize history with the system prompt
    chat_history = [system_instruction]

    while True:
        try:
            # Get User Input
            user_input = input("User: ")
            
            # Check for exit commands
            if user_input.lower() in ["exit", "quit", "q"]:
                print("Goodbye!")
                break
            
            if not user_input.strip():
                continue

            # Add user message to history
            chat_history.append(HumanMessage(content=user_input))

            print("\n🤖 Agent is thinking...", end="", flush=True)

            # Run the agent with the FULL history
            result = agent_executor.invoke({"messages": chat_history})

            # Update history with the Agent's new actions and response
            # 'result["messages"]' contains the full updated conversation
            chat_history = result["messages"]

            # Get the final text response (the last message is the AI's answer)
            ai_response = chat_history[-1].content
            
            print(f"\r\n💡 Agent: {ai_response}\n")
            print("-" * 50)

        except Exception as e:
            print(f"\n❌ Error: {e}")
            # Optional: Clear history if it gets corrupted to prevent loops
            # chat_history = [system_instruction] 

if __name__ == "__main__":
    start_chat()