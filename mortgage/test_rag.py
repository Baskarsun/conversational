# from langchain_community.vectorstores import FAISS
# from langchain_huggingface import HuggingFaceEmbeddings

# INDEX_DIR = "faiss_index_bge"

# # Load embeddings with same config used in indexing
# model_kwargs = {"device": "cpu"}  # Use "cuda" if GPU available
# encode_kwargs = {"normalize_embeddings": True}

# embeddings = HuggingFaceEmbeddings(
#     model_name="BAAI/bge-base-en-v1.5",
#     model_kwargs=model_kwargs,
#     encode_kwargs=encode_kwargs
# )

# # Load FAISS index
# db = FAISS.load_local(INDEX_DIR, embeddings, allow_dangerous_deserialization=True)

# print("🔥 RAG Index Loaded Successfully!")

# def ask(query):
#     results = db.similarity_search(query, k=3)

#     print(f"\n🔍 Query: {query}")
#     print("Top Results:")
#     for idx, doc in enumerate(results, start=1):
#         print("\n-----------------------------")
#         print(f"Result #{idx}")
#         print(f"Source: {doc.metadata.get('source')}")
#         print(f"Content:\n{doc.page_content[:400]}")  # print first 400 chars


# # 👉 Try some questions related to Nationwide mortgages
# ask("How much can Nationwide lend if my LTV is 95%?")
# ask("What is a Decision in Principle?")
# ask("What happens to existing customers when they move home?")

import os
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
# from langchain.schema import Document

# --- CONFIGURATION ---
INDEX_OUTPUT_DIR = "faiss_index_bge"

def load_index():
    print("🔍 Loading FAISS index...")

    model_kwargs = {'device': 'cpu'}
    encode_kwargs = {'normalize_embeddings': True}

    embeddings = HuggingFaceEmbeddings(
        model_name="BAAI/bge-base-en-v1.5",
        model_kwargs=model_kwargs,
        encode_kwargs=encode_kwargs,
    )

    db = FAISS.load_local(
        INDEX_OUTPUT_DIR,
        embeddings,
        allow_dangerous_deserialization=True  # required by LangChain
    )

    print("✅ Index loaded.")
    return db


def query_loop(db):
    print("\n💬 Ask questions (type 'exit' to stop)")
    while True:
        query = input("\nYour question: ")
        if query.lower() in ["exit", "quit"]:
            break
        
        docs = db.similarity_search(query, k=5)

        print("\n🧠 Top Results")
        for i, d in enumerate(docs):
            print("\n--- RESULT", i+1, "---")
            print(d.page_content)  # print first part
            print("Source:", d.metadata.get("source"))
            print("Title:", d.metadata.get("title"))


if __name__ == "__main__":
    db = load_index()
    query_loop(db)
