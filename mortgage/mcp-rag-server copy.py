import os
import json
from fastmcp import FastMCP
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from pydantic import BaseModel

# --- CONFIGURATION ---
INDEX_DIR = "faiss_index_bge"

# --- INPUT MODEL ---
class QueryInput(BaseModel):
    query: str
    top_k: int = 5

# --- EMBEDDINGS & FAISS LOADING ---
model_kwargs = {'device': 'cpu'}
encode_kwargs = {'normalize_embeddings': True}  # Required for BGE

embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-base-en-v1.5",
    model_kwargs=model_kwargs,
    encode_kwargs=encode_kwargs
)

print("📦 Loading FAISS index...")
try:
    db = FAISS.load_local(INDEX_DIR, embeddings, allow_dangerous_deserialization=True)
    print("✅ Vector index loaded successfully!")
except Exception as e:
    print("❌ ERROR LOADING INDEX:", e)
    db = None

# --- MCP SERVER ---
mcp = FastMCP(
    name="Nationwide Mortgage Knowledge Base",
    port=8090
)

@mcp.tool(description="Searches the RAG knowledge base for relevant mortgage guidance.")
def rag_search(data: QueryInput) -> str:
    """
    Returns a JSON string containing:
    - body: concatenated answer from retrieved chunks
    - sources: list of document URLs or titles
    - suggested_next_steps: proactive suggestions for the user
    """
    try:
        if db is None:
            return json.dumps({
                "body": "Vector index not loaded!",
                "sources": [],
                "suggested_next_steps": []
            })

        docs = db.similarity_search(data.query, k=data.top_k)
        if not docs:
            return json.dumps({
                "body": "Sorry, I couldn't find relevant information in the knowledge base.",
                "sources": [],
                "suggested_next_steps": []
            })

        # Concatenate all chunks into one answer
        body = ""
        for d in docs:
            content = d.page_content.strip()
            source = d.metadata.get("source", "")
            body += f"{content}\n(Source: {source})\n---\n"

        body = body.strip("---\n")  # Clean ending separator

        # Collect unique sources
        sources = list({d.metadata.get("source","") for d in docs})

        # Suggested next steps (customize as needed)
        suggested_next_steps = [
            "Check Affordability",
            "Calculate Deposit Needed",
            "Compare Mortgage Rates",
            "Explore First-Time Buyer Schemes"
        ]
        output_json = json.dumps({
        "body": body,
        "sources": sources,
        "suggested_next_steps": suggested_next_steps
    })

    # Print final JSON before returning
        print(output_json)
        return output_json

    except Exception as e:
        output_json = json.dumps({
        "body": f"❌ Search Error: {e}",
        "sources": [],
        "suggested_next_steps": []
        })
        print(output_json)
        return output_json
    #     # Return as JSON string
    #     return json.dumps({
    #         "body": body,
    #         "sources": sources,
    #         "suggested_next_steps": suggested_next_steps
    #     })

    # except Exception as e:
    #     return json.dumps({
    #         "body": f"❌ Search Error: {e}",
    #         "sources": [],
    #         "suggested_next_steps": []
    #     })


if __name__ == "__main__":
    print("🚀 Starting Nationwide RAG MCP server...")
    mcp.run(transport="sse")
