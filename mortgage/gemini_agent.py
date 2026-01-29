import os
import time

# IMPORTS
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

# --- CONFIGURATION ---
# os.environ["GOOGLE_API_KEY"] = "AIzaSyDrtRsU_0_aYvNDn3E4WT-tZZlW9EpThXQ"
INDEX_PATH = "faiss_index_minilm"

def format_docs(docs):
    return "\n\n".join(f"Content: {doc.page_content}\nSource: {doc.metadata.get('source')}" for doc in docs)

def start_agent():
    if not os.path.exists(INDEX_PATH):
        print("❌ Index not found. Run the build script first.")
        return

    print("⚡ Loading Local Brain (MiniLM)...")
    # Must use the EXACT same model name as the build script
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    vector_db = FAISS.load_local(
        INDEX_PATH, 
        embeddings, 
        allow_dangerous_deserialization=True
    )
    
    retriever = vector_db.as_retriever(search_kwargs={"k": 5})

    # Use Gemini just for the Chat part
    print("⚡ Connecting to Gemini (LLM)...")
    llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0)

    # Prompt
    template = """You are an expert Nationwide Mortgage Advisor.

    RULES:
    1. Answer using ONLY the Context below.
    2. If you don't know, say "I don't have that info."

    CONTEXT:
    {context}

    QUESTION: 
    {question}

    ANSWER:
    """
    prompt = ChatPromptTemplate.from_template(template)

    # The Chain
    rag_chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    print("\n✨ Hybrid Agent (MiniLM + Gemini) is Online!\n")
    
    while True:
        query = input("You: ")
        if query.lower() in ["exit", "quit"]:
            break
            
        try:
            result = rag_chain.invoke(query)
            print(f"\nAgent: {result}\n")
        except Exception as e:
            print(f"Error: {e}")
            
        print("-" * 50)

if __name__ == "__main__":
    start_agent()