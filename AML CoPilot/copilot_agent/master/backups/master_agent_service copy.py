import os
from langchain_google_genai import ChatGoogleGenerativeAI
# --- This is the ONLY import you need from langchain.agents ---
from langchain.agents import create_agent
# -----------------------------------------------------------
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from dotenv import load_dotenv

# Import the Master Agent's prompt and tools
from .master_prompt import MASTER_SYSTEM_PROMPT
from .master_tools import master_tool_list

from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.checkpoint.memory import InMemorySaver




# Load environment variables
load_dotenv()

async def create_master_agent():
    """
    Creates and returns the main Master Reasoning Agent
    using the new, high-level create_agent constructor.
    """

    
#     client = MultiServerMCPClient({
#     "Main MCP Server": {
#         "url": "http://localhost:8010/sse",
#         "transport": "sse"
#     },
#     # "Secondary MCP Server": {
#     #     "url": "http://localhost:8020/sse",
#     #     "transport": "sse"
#     # },
#     "Widget Server": {
#         "url": "http://localhost:8030/sse",
#         "transport": "sse"
#     }
# })


    # mcp_tools = await client.get_tools()
    
    # 1. Initialize the LLM
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0, 
        google_api_key=os.getenv("GOOGLE_API_KEY")
    )
    
    # client = MultiServerMCPClient({
    #     "Main MCP Server": {
    #         "url": "http://localhost:8010/sse",
    #         "transport": "sse"
    #     },
    #     "Widget Server": {
    #         "url": "http://localhost:8030/sse",
    #         "transport": "sse"
    #     }
    # })

    # mcp_tools = await client.get_tools()

    # for i in mcp_tools:
    #     master_tool_list.append(i)

    # 2. Create the Agent (which is also the Executor)
    # This now matches the function signature you provided.
    agent_executor = create_agent(
        model=llm,                  # <-- Correct argument: 'model'
        tools=master_tool_list,     # <-- Correct argument
        system_prompt=MASTER_SYSTEM_PROMPT, # <-- Correct argument: 'system_prompt'
        debug=False,                # <-- This is the new 'verbose'
        checkpointer=InMemorySaver()
    )
    
    print("Master Reasoning Agent (using create_agent) created successfully.")
    
    # We retur
    # n the agent_executor directly
    return agent_executor