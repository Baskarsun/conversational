import asyncio
import json
import requests
import uuid
from datasets import Dataset
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy, context_precision, context_recall
from langchain_mcp_adapters.client import MultiServerMCPClient
import os
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from ragas.llms import LangchainLLM
from ragas.embeddings import LangchainEmbeddings

# --- CONFIGURATION ---
APP_URL = "http://localhost:8000"
MCP_URL = "http://localhost:8090/sse"  # Address of your RAG MCP Server
TEST_DATA_FILE = "test_dataset.json"
# if "GOOGLE_API_KEY" not in os.environ:
#     os.environ["GOOGLE_API_KEY"] = "AIzaSyDrtRsU_0_aYvNDn3E4WT-tZZlW9EpThXQ" # <--- Paste your key here if needed
#     pass
# --- 1. HELPER: AUTHENTICATION FLOW ---
def get_authenticated_chat_session():
    """
    Registers a random test user, logs in, and creates a chat.
    Returns: (user_id, session_token, chat_id)
    """
    print("🔑 Authenticating Test User...")
    username = f"test_user_{uuid.uuid4().hex[:6]}"
    password = "password123"
    
    # 1. Register
    requests.post(f"{APP_URL}/register", json={
        "username": username, "password": password, "fullname": "Test Bot", "email": "test@test.com"
    })

    # 2. Login
    login_res = requests.post(f"{APP_URL}/login", json={"username": username, "password": password})
    if login_res.status_code != 200:
        raise Exception(f"Login Failed: {login_res.text}")
    
    data = login_res.json()
    user_id = data['user_id']
    session_token = data['session_token']

    # 3. Create Chat
    chat_res = requests.post(f"{APP_URL}/chats", json={
        "session_id": session_token,
        "user_id": user_id,
        "chat_name": "RAG Testing"
    })
    chat_id = chat_res.json()['chat_id']
    
    return user_id, session_token, chat_id

# --- 2. MAIN EVALUATION LOOP ---
async def run_evaluation():
    # Load Data
    with open(TEST_DATA_FILE, "r") as f:
        test_data = json.load(f)

    # Connect to MCP Client (To fetch contexts directly)
    print("🔌 Connecting to MCP Server for context retrieval...")
    mcp_client = MultiServerMCPClient({
        "RAG server": {"url": MCP_URL, "transport": "sse"}
    })
    await mcp_client.connect()

    # Get Auth Credentials
    user_id, session_token, chat_id = get_authenticated_chat_session()

    results_data = {
        "question": [],
        "answer": [],
        "contexts": [],
        "ground_truth": []
    }

    print(f"🚀 Starting Evaluation on {len(test_data)} questions...")

    for item in test_data:
        q = item["question"]
        gt = item["ground_truth"]
        
        print(f"\nProcessing: '{q}'")

        # --- A. GET RETRIEVED CONTEXTS (From MCP) ---
        # We call the tool directly to see what the agent SEES
        try:
            tool_res = await mcp_client.call_tool(
                "Nationwide Mortgage Knowledge Base", # Server Name
                "rag_search",                         # Tool Name
                {"query": q, "top_k": 3}
            )
            # Parse the JSON string returned by your MCP server
            # NOTE: This requires the 'contexts' field we added to your mcp-rag-server.py
            content_dict = json.loads(tool_res.content[0].text) 
            retrieved_contexts = content_dict.get("contexts", [])
            
            # Fallback if 'contexts' isn't in your MCP response yet
            if not retrieved_contexts:
                print("⚠️ Warning: No 'contexts' list found in MCP response. Using raw body.")
                retrieved_contexts = [content_dict.get("body", "")]

        except Exception as e:
            print(f"❌ MCP Error: {e}")
            retrieved_contexts = ["Error retrieving context"]

        # --- B. GET GENERATED ANSWER (From FastAPI App) ---
        try:
            chat_res = requests.post(f"{APP_URL}/chat", json={
                "session_token": session_token,
                "user_id": user_id,
                "chat_id": chat_id,
                "user_message": q
            })
            answer = chat_res.json()['response']
        except Exception as e:
            print(f"❌ App Error: {e}")
            answer = "Error generating response"

        # --- C. STORE DATA ---
        results_data["question"].append(q)
        results_data["ground_truth"].append(gt)
        results_data["contexts"].append(retrieved_contexts)
        results_data["answer"].append(answer)

# --- 3. RUN RAGAS WITH GEMINI ---
    print("\n⚖️  Running Ragas Evaluation (Judge: Gemini-1.5-Flash)...")
    
    # A. Configure the Judge LLM (Gemini)
    # We use Flash because it is fast and cheap for evaluation tasks
    gemini_judge = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        temperature=0 # Temperature 0 is crucial for consistent grading
    )

    # B. Configure the Embeddings (Gemini)
    # Ragas needs embeddings to calculate semantic similarity
    gemini_embeddings = GoogleGenerativeAIEmbeddings(
        model="models/embedding-001"
    )

    # C. Wrap them for Ragas
    # Ragas wrappers allow it to use LangChain models internally
    ragas_llm = LangchainLLM(llm=gemini_judge)
    ragas_emb = LangchainEmbeddings(embeddings=gemini_embeddings)

    # D. Run Evaluation
    # We pass the custom llm/embeddings to the evaluate function
    dataset = Dataset.from_dict(results_data)

    scores = evaluate(
        dataset=dataset,
        metrics=[
            faithfulness,
            answer_relevancy,
            context_precision,
            context_recall
        ],
        llm=ragas_llm,       # <--- USE GEMINI HERE
        embeddings=ragas_emb # <--- USE GEMINI HERE
    )

    print("\n📊 --- FINAL SCORES ---")
    print(scores)
    
    # Save to CSV
    df = scores.to_pandas()
    df.to_csv("rag_test_results_gemini.csv", index=False)
    print("✅ Results saved to rag_test_results_gemini.csv")

    await mcp_client.close()

if __name__ == "__main__":
    asyncio.run(run_evaluation())