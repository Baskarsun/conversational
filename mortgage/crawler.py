import os
import json
import re
from urllib.parse import urlparse
from collections import deque
from playwright.sync_api import sync_playwright

BASE_URL = "https://www.nationwide.co.uk/"
DOMAIN = "nationwide.co.uk"

OUTPUT_DIR = "nationwide_crawl"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Tracks ALL URLs we have ever encountered (queued or visited) to prevent duplicates
seen_urls = set()
queue = deque()

def is_internal(url):
    """Check if URL belongs to the same site."""
    try:
        parsed = urlparse(url)
        return DOMAIN in parsed.netloc
    except:
        return False

def normalize_url(url):
    """
    Standardizes the URL to prevent duplicate processing of the same page.
    1. Removes fragments (e.g. #section-1)
    2. Removes trailing slashes
    """
    # Remove fragment
    url = url.split('#')[0]
    
    # Remove trailing slash (unless it's just the root 'https://site.com/')
    if len(url) > 1:
        url = url.rstrip('/')
        
    return url

def safe_filename(url):
    name = url.replace("https://", "").replace("http://", "")
    # Replace any illegal characters
    name = re.sub(r'[<>:"/\\|?*]', '_', name)
    return name[:150]

# --- Initialize Queue ---
start_url = normalize_url(BASE_URL)
queue.append(start_url)
seen_urls.add(start_url)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    summary = []

    while queue:
        url = queue.popleft()
        
        print(f"\n Scraping: {url}")

        try:
            # Added wait_until='domcontentloaded' to speed it up slightly if networkidle is too slow
            page.goto(url, timeout=90000, wait_until="domcontentloaded")
            
            # You can keep 'networkidle' if you need strict full loading, 
            # but sometimes it hangs on tracking scripts.
            # page.wait_for_load_state("networkidle") 
        except Exception as e:
            print(f"❌ Failed to load {url}: {e}")
            continue

        # ---------------------------------------------------------------------
        # Extract info
        # ---------------------------------------------------------------------
        title = page.title()

        try:
            text = page.inner_text("body")
        except:
            text = ""

        html = page.content()

        metadata = {
            "url": url,
            "title": title,
            "text_length": len(text),
        }

        # Save HTML
        html_file = os.path.join(OUTPUT_DIR, safe_filename(url) + ".html")
        with open(html_file, "w", encoding="utf-8") as f:
            f.write(html)

        # Save Text
        text_file = os.path.join(OUTPUT_DIR, safe_filename(url) + ".txt")
        with open(text_file, "w", encoding="utf-8") as f:
            f.write(text)

        # Save Screenshot
        screenshot_file = os.path.join(OUTPUT_DIR, safe_filename(url) + ".png")
        try:
            page.screenshot(path=screenshot_file, full_page=True)
        except:
            pass

        # Save metadata JSON
        metadata_file = os.path.join(OUTPUT_DIR, safe_filename(url) + ".json")
        with open(metadata_file, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)

        summary.append(metadata)

        # ---------------------------------------------------------------------
        # Extract & enqueue internal links
        # ---------------------------------------------------------------------
        try:
            # Get all absolute links
            links = page.eval_on_selector_all(
                "a",
                "els => els.map(el => el.href)"
            )
        except:
            links = []

        for link in links:
            if not link: 
                continue

            # 1. Normalize the found link
            normalized_link = normalize_url(link)

            # 2. Check strict conditions
            if (is_internal(normalized_link) 
                and normalized_link not in seen_urls):
                
                # 3. Add to seen IMMEDIATELY to prevent other pages adding it again
                seen_urls.add(normalized_link)
                queue.append(normalized_link)

    # Save summary
    with open(os.path.join(OUTPUT_DIR, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)

    browser.close()

print("\n✅ Crawl completed!")
print(f"📁 Results saved in: {OUTPUT_DIR}")