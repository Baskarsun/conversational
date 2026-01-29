# import os
# import json
# import hashlib
# from langchain_community.vectorstores import FAISS
# from langchain_huggingface import HuggingFaceEmbeddings
# from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

# # --- CONFIGURATION ---
# INPUT_DIR = "nationwide_mortgages_rag"
# INDEX_OUTPUT_DIR = "faiss_index_minilm" # New folder for MiniLM
# SUMMARY_FILE = os.path.join(INPUT_DIR, "summary.json")

# def load_and_process():
#     if not os.path.exists(SUMMARY_FILE):
#         print("❌ summary.json not found!")
#         return []

#     with open(SUMMARY_FILE, "r", encoding="utf-8") as f:
#         summary_data = json.load(f)

#     print(f"📂 Processing {len(summary_data)} documents...")
    
#     # Splitters
#     markdown_splitter = MarkdownHeaderTextSplitter(
#         headers_to_split_on=[("#", "Header 1"), ("##", "Header 2"), ("###", "Header 3")]
#     )
#     text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50) 
#     # MiniLM works better with slightly smaller chunks (500 chars)

#     final_docs = []
#     seen_hashes = set()

#     for entry in summary_data:
#         url = entry.get("url")
#         possible_files = [f for f in os.listdir(INPUT_DIR) if f.endswith(".md") and url.split("/")[-1] in f]
#         if not possible_files: continue
            
#         file_path = os.path.join(INPUT_DIR, possible_files[0])
#         with open(file_path, "r", encoding="utf-8") as f:
#             content = f.read()

#         md_docs = markdown_splitter.split_text(content)
#         chunks = text_splitter.split_documents(md_docs)
        
#         for chunk in chunks:
#             # Deduplication
#             h = hashlib.md5(chunk.page_content.encode()).hexdigest()
#             if h in seen_hashes: continue
#             seen_hashes.add(h)
            
#             chunk.metadata["source"] = url
#             chunk.metadata["title"] = entry.get("title")
#             final_docs.append(chunk)

#     print(f"🧩 Processed {len(final_docs)} unique chunks.")
#     return final_docs

# def build_index(docs):
#     print("🧠 Generating Embeddings locally (all-MiniLM-L6-v2)...")
    
#     # --- CHANGE: LOCAL EMBEDDINGS ---
#     # This runs on your machine. No API calls.
#     embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
#     db = FAISS.from_documents(docs, embeddings)
    
#     db.save_local(INDEX_OUTPUT_DIR)
#     print(f"✅ MiniLM Index saved to: {INDEX_OUTPUT_DIR}")

# if __name__ == "__main__":
#     docs = load_and_process()
#     if docs:
#         build_index(docs)
import os
import json
import hashlib
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

# --- CONFIGURATION ---
INPUT_DIR = "nationwide_mortgages_rag"
INDEX_OUTPUT_DIR = "faiss_index_bge" # New folder for BGE
SUMMARY_FILE = os.path.join(INPUT_DIR, "summary.json")

def load_and_process():
    if not os.path.exists(SUMMARY_FILE):
        print("❌ summary.json not found!")
        return []

    with open(SUMMARY_FILE, "r", encoding="utf-8") as f:
        summary_data = json.load(f)

    print(f"📂 Processing {len(summary_data)} documents...")
    
    # 1. Split by Header
    markdown_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[("#", "Header 1"), ("##", "Header 2"), ("###", "Header 3")]
    )
    # 2. Split by Character (BGE supports up to 512 tokens, so ~1000 chars is safe)
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)

    final_docs = []
    seen_hashes = set()

    for entry in summary_data:
        url = entry.get("url")
        possible_files = [f for f in os.listdir(INPUT_DIR) if f.endswith(".md") and url.split("/")[-1] in f]
        if not possible_files: continue
            
        file_path = os.path.join(INPUT_DIR, possible_files[0])
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        md_docs = markdown_splitter.split_text(content)
        chunks = text_splitter.split_documents(md_docs)
        
        for chunk in chunks:
            # Deduplication
            h = hashlib.md5(chunk.page_content.encode()).hexdigest()
            if h in seen_hashes: continue
            seen_hashes.add(h)
            
            chunk.metadata["source"] = url
            chunk.metadata["title"] = entry.get("title")
            final_docs.append(chunk)

    print(f"🧩 Processed {len(final_docs)} unique chunks.")
    return final_docs

def build_index(docs):
    print("🧠 Generating Embeddings locally (BAAI/bge-base-en-v1.5)...")
    
    # --- CRITICAL CONFIG FOR BGE MODELS ---
    model_kwargs = {'device': 'cpu'} # Use 'cuda' if you have an NVIDIA GPU
    encode_kwargs = {'normalize_embeddings': True} # MANDATORY for BGE to work with FAISS
    
    embeddings = HuggingFaceEmbeddings(
        model_name="BAAI/bge-base-en-v1.5",
        model_kwargs=model_kwargs,
        encode_kwargs=encode_kwargs
    )
    
    db = FAISS.from_documents(docs, embeddings)
    
    db.save_local(INDEX_OUTPUT_DIR)
    print(f"✅ BGE Index saved to: {INDEX_OUTPUT_DIR}")

if __name__ == "__main__":
    docs = load_and_process()
    if docs:
        build_index(docs)