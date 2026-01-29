import os
import json
import hashlib
from tqdm import tqdm  # Progress bar library
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import MarkdownHeaderTextSplitter
# ✅ CORRECT IMPORT (Singular)
from langchain_experimental.text_splitter import SemanticChunker  

# --- CONFIGURATION ---
INPUT_DIR = "nationwide_mortgages_rag"
INDEX_OUTPUT_DIR = "faiss_index_bge_semantic" 
SUMMARY_FILE = os.path.join(INPUT_DIR, "summary.json")

# --- INITIALIZE EMBEDDINGS GLOBALLY ---
print("🧠 Loading Embeddings model (BAAI/bge-base-en-v1.5)...")
model_kwargs = {'device': 'cpu'} 
encode_kwargs = {'normalize_embeddings': True} 

embedding_model = HuggingFaceEmbeddings(
    model_name="BAAI/bge-base-en-v1.5",
    model_kwargs=model_kwargs,
    encode_kwargs=encode_kwargs
)

def load_and_process():
    if not os.path.exists(SUMMARY_FILE):
        print("❌ summary.json not found!")
        return []

    with open(SUMMARY_FILE, "r", encoding="utf-8") as f:
        summary_data = json.load(f)

    print(f"📂 Found {len(summary_data)} entries in summary.json")
    
    # 1. Split by Header
    markdown_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[("#", "Header 1"), ("##", "Header 2"), ("###", "Header 3")]
    )

    # 2. Split Semantically
    print("   ↳ Initializing Semantic Chunker (this takes a moment)...")
    semantic_splitter = SemanticChunker(
        embedding_model,
        breakpoint_threshold_type="percentile", 
        breakpoint_threshold_amount=90
    )

    final_docs = []
    seen_hashes = set()

    print("🚀 Starting processing (this will be slow on CPU)...")
    
    # --- WRAPPED WITH PROGRESS BAR ---
    for entry in tqdm(summary_data, desc="Processing Docs", unit="file"):
        url = entry.get("url")
        
        # Find matching file
        possible_files = [f for f in os.listdir(INPUT_DIR) if f.endswith(".md") and url.split("/")[-1] in f]
        
        if not possible_files: 
            # tqdm automatically handles printing on new lines
            # tqdm.write(f"⚠️ Warning: No file found for {url}")
            continue
            
        file_path = os.path.join(INPUT_DIR, possible_files[0])
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Step A: Markdown Split
        md_docs = markdown_splitter.split_text(content)
        
        # Step B: Semantic Split
        # If a file is huge, this specific line will pause for a few seconds
        try:
            chunks = semantic_splitter.split_documents(md_docs)
        except Exception as e:
            tqdm.write(f"❌ Error splitting {url}: {e}")
            continue
        
        for chunk in chunks:
            h = hashlib.md5(chunk.page_content.encode()).hexdigest()
            if h in seen_hashes: continue
            seen_hashes.add(h)
            
            chunk.metadata["source"] = url
            chunk.metadata["title"] = entry.get("title")
            final_docs.append(chunk)

    print(f"\n🧩 Processed {len(final_docs)} unique semantic chunks.")
    return final_docs

def build_index(docs):
    print("💾 Creating FAISS index...")
    db = FAISS.from_documents(docs, embedding_model)
    db.save_local(INDEX_OUTPUT_DIR)
    print(f"✅ BGE Index saved to: {INDEX_OUTPUT_DIR}")

if __name__ == "__main__":
    docs = load_and_process()
    if docs:
        build_index(docs)