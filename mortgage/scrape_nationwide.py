import os
import re
import json
import time
import requests
import pdfplumber
import io
from urllib.parse import urlparse, urldefrag, urljoin
from collections import deque
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from markdownify import markdownify as md

# --- CONFIGURATION ---
START_URL = "https://www.nationwide.co.uk/mortgages"
BASE_DOMAIN = "www.nationwide.co.uk"
OUTPUT_DIR = "nationwide_mortgages_rag"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# --- HELPER FUNCTIONS ---

def normalize_url(url):
    """Remove fragments, query strings, and trailing slashes."""
    url = urldefrag(url).url
    parsed = urlparse(url)
    cleaned = parsed._replace(query="").geturl()
    if cleaned.endswith('/'):
        cleaned = cleaned[:-1]
    return cleaned

def is_mortgage_page(url):
    """Check if URL is an internal page under /mortgages/ OR a relevant PDF."""
    parsed = urlparse(url)
    is_domain = parsed.netloc == BASE_DOMAIN
    is_path = "/mortgages" in parsed.path
    # We explicitly allow PDFs if they are in the mortgage path
    is_pdf = url.lower().endswith(".pdf")
    
    return is_domain and (is_path or is_pdf)

def safe_filename(url):
    """Convert URL into a safe filename."""
    name = url.replace("https://", "").replace("http://", "")
    name = re.sub(r'[<>:"/\\|?*]', "_", name)
    name = name.strip("_")
    return name[:150]

def extract_pdf_content(pdf_url):
    """
    Downloads a PDF and extracts text using pdfplumber.
    Returns Markdown-formatted text.
    """
    print(f"📥 Downloading PDF: {pdf_url}")
    try:
        # 1. Download the PDF content directly
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(pdf_url, headers=headers, timeout=30)
        response.raise_for_status()

        # 2. Extract Text
        text_content = []
        with pdfplumber.open(io.BytesIO(response.content)) as pdf:
            for i, page in enumerate(pdf.pages):
                # Extract text
                page_text = page.extract_text()
                if page_text:
                    # formatting as MD header for page numbers
                    text_content.append(f"## Page {i+1}\n\n{page_text}")
        
        full_text = "\n\n".join(text_content)
        
        # 3. Add a Title based on filename
        filename = pdf_url.split("/")[-1].replace("-", " ").replace(".pdf", "").title()
        return f"# PDF DOCUMENT: {filename}\n\n{full_text}"

    except Exception as e:
        print(f"❌ Error processing PDF {pdf_url}: {e}")
        return ""

def extract_clean_markdown(html_content, base_url):
    """Converts HTML to Markdown suitable for RAG agents."""
    soup = BeautifulSoup(html_content, "html.parser")

    # 1. REMOVE NOISE
    for element in soup(["script", "style", "nav", "footer", "header", "aside", "noscript", "svg", "form"]):
        element.decompose()

    noisy_selectors = [
        ".cookie-banner", "#cookie-consent", ".header-wrapper", 
        ".footer-wrapper", ".skip-to-content", "[role='navigation']", 
        ".visually-hidden", "#breadcrumb", ".search-container"
    ]
    for selector in noisy_selectors:
        for element in soup.select(selector):
            element.decompose()

    # 2. TARGET MAIN CONTENT
    content_area = soup.find("main") or soup.find("article") or soup.body
    if not content_area: return ""

    # 3. PROCESS LINKS
    for link in content_area.find_all('a', href=True):
        link['href'] = urljoin(base_url, link['href'])
        if link.string:
            clean_text = re.sub(r'\s*\((?:opens|this link will open) in a new window\)', '', link.string, flags=re.IGNORECASE)
            link.string = clean_text.strip()

    # 4. CONVERT TO MARKDOWN
    markdown_text = md(str(content_area), heading_style="ATX", strip=["img", "button"])
    markdown_text = re.sub(r'\n{3,}', '\n\n', markdown_text).strip()
    
    return markdown_text

# --- MAIN CRAWLER ---

visited = set()
queue = deque([normalize_url(START_URL)])

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    all_pages = []
    print(f"🚀 Starting crawl of {START_URL}...")

    while queue:
        url = queue.popleft()
        
        if url in visited:
            continue

        print(f"📄 Processing: {url}")
        visited.add(url)

        # === PATH 1: HANDLE PDF FILES ===
        if url.lower().endswith(".pdf"):
            # We skip Playwright entirely for PDFs and use Requests/PDFPlumber
            cleaned_markdown = extract_pdf_content(url)
            page_title = url.split("/")[-1] # Fallback title for metadata
            
            if not cleaned_markdown: 
                continue # Skip save if extraction failed

            # Save PDF data immediately
            filebase = safe_filename(url)
            with open(os.path.join(OUTPUT_DIR, filebase + ".md"), "w", encoding="utf-8") as f:
                f.write(cleaned_markdown)
            
            all_pages.append({
                "url": url,
                "title": f"PDF: {page_title}",
                "char_count": len(cleaned_markdown)
            })
            
            # Note: We do NOT extract links from inside PDFs (too complex/noisy), so we continue loop
            continue

        # === PATH 2: HANDLE WEB PAGES ===
        try:
            page.goto(url, timeout=60000)
            page.wait_for_load_state("domcontentloaded")
            time.sleep(1) 
        except Exception as e:
            print(f"❌ Error loading {url}: {e}")
            continue

        try:
            raw_html = page.content()
            page_title = page.title()
            cleaned_markdown = extract_clean_markdown(raw_html, url)
        except Exception as e:
            print(f"⚠️ Error extracting content from {url}: {e}")
            continue

        # Save Web Page
        filebase = safe_filename(url)
        with open(os.path.join(OUTPUT_DIR, filebase + ".md"), "w", encoding="utf-8") as f:
            f.write(cleaned_markdown)

        all_pages.append({
            "url": url,
            "title": page_title,
            "char_count": len(cleaned_markdown)
        })

        # Queue internal links
        try:
            hrefs = page.eval_on_selector_all("a", "els => els.map(el => el.href)")
            for href in hrefs:
                # IMPORTANT: Normalize removes fragments, but keeps .pdf extensions
                normalized_link = normalize_url(href)
                
                if (is_mortgage_page(normalized_link) 
                    and normalized_link not in visited 
                    and normalized_link not in queue):
                    queue.append(normalized_link)
        except Exception as e:
            print(f"⚠️ Link extraction error: {e}")

    # Save Summary
    with open(os.path.join(OUTPUT_DIR, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(all_pages, f, indent=2)

    browser.close()

print("\n✅ Crawl completed!")
print(f"📁 Data saved in: {OUTPUT_DIR}")
print(f"📊 Total pages scraped: {len(all_pages)}")