import os
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

# --- CONFIGURATION ---
INDEX_OUTPUT_DIR = "faiss_index_bge_semantic"

def load_index():
    print("🔍 Loading FAISS semantic index...")

    model_kwargs = {"device": "cpu"}  # change to "cuda" if GPU available
    encode_kwargs = {"normalize_embeddings": True}

    # Must match same embeddings used during building index
    embeddings = HuggingFaceEmbeddings(
        model_name="BAAI/bge-base-en-v1.5",
        model_kwargs=model_kwargs,
        encode_kwargs=encode_kwargs,
    )

    db = FAISS.load_local(
        INDEX_OUTPUT_DIR,
        embeddings,
        allow_dangerous_deserialization=True
    )

    print("🔥 Semantic RAG Index Loaded Successfully!")
    return db


def start_query_session(db):
    print("\n💬 Ask questions related to Nationwide mortgages")
    print("Type 'exit' or 'quit' to stop")

    while True:
        query = input("\n👉 Your question: ").strip()

        if query.lower() in ["exit", "quit"]:
            print("👋 Exiting Query Session")
            break

        if not query:
            print("⚠️ Enter a valid question!")
            continue

        # Perform Semantic Search
        results = db.similarity_search(query, k=5)

        print("\n🧠 Top Relevant Results")
        for idx, doc in enumerate(results, start=1):
            print("\n------------------------------------------")
            print(f"Result #{idx}")
            print("Source:", doc.metadata.get("source"))
            print("Title:", doc.metadata.get("title"))
            print("\nChunk Content:\n")
            print(doc.page_content[:800])  # show first 800 characters


if __name__ == "__main__":
    db = load_index()
    start_query_session(db)
