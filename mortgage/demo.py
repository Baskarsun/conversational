import os
import re
import json
import time
from urllib.parse import urlparse, urldefrag
from collections import deque
from playwright.sync_api import sync_playwright

START_URL = "https://www.nationwide.co.uk/mortgages" # Removed trailing slash for consistency
BASE_DOMAIN = "www.nationwide.co.uk"
TARGET_PATH = "/mortgages/"

OUTPUT_DIR = "nationwide_mortgages"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def normalize_url(url):
    """
    Remove fragments (#), remove query strings, AND remove trailing slashes
    to ensure unique counting.
    """
    url = urldefrag(url).url  # remove #anchor
    parsed = urlparse(url)
    cleaned = parsed._replace(query="").geturl()  # remove ?query
    
    # THE FIX: Strip trailing slash so 'page/' and 'page' are identical
    if cleaned.endswith('/'):
        cleaned = cleaned[:-1]
        
    return cleaned


def is_mortgage_page(url):
    """Check if URL is an internal page under /mortgages/."""
    parsed = urlparse(url)
    # We add a slash back to TARGET_PATH check to ensure we don't match partial words
    # But since we stripped slashes in normalize, we check if path STARTS with it
    # or is exactly the target path (minus slash)
    return parsed.netloc == BASE_DOMAIN and "/mortgages" in parsed.path


def safe_filename(url):
    """Convert URL into a Windows-safe filename."""
    name = url.replace("https://", "").replace("http://", "")
    name = re.sub(r'[<>:"/\\|?*]', "_", name)
    # Strip trailing underscores resulting from slash replacement
    name = name.strip("_")
    return name[:150]


def save_file(path, content, mode="w"):
    with open(path, mode, encoding="utf-8") as f:
        f.write(content)


visited = set()
queue = deque([normalize_url(START_URL)]) # Normalize start URL immediately


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    all_pages = []

    while queue:
        url = queue.popleft()
        
        # Double check visited here in case duplicates were added to queue before processing
        if url in visited:
            continue

        print(f"\n📄 Scraping: {url}")
        visited.add(url)

        try:
            page.goto(url, timeout=90000)
            # networkidle is risky on modern SPAs, sometimes domcontentloaded is safer, 
            # but we will keep networkidle if it was working for you.
            page.wait_for_load_state("domcontentloaded") 
            time.sleep(1) # Polite 1s wait to ensure dynamic content settles
        except Exception as e:
            print(f"❌ Error loading {url}: {e}")
            continue

        # Extract data
        try:
            title = page.title() or ""
            # JavaScript evaluation to get text often cleans it better than inner_text
            text = page.evaluate("document.body.innerText") or ""
            html = page.content()
        except Exception as e:
            print(f"⚠️ Error extracting content from {url}: {e}")
            continue

        filebase = safe_filename(url)

        # Save HTML
        save_file(os.path.join(OUTPUT_DIR, filebase + ".html"), html)

        # Save text
        save_file(os.path.join(OUTPUT_DIR, filebase + ".txt"), text)

        # Save metadata
        metadata = {
            "url": url,
            "title": title,
            "text_length": len(text),
        }
        save_file(os.path.join(OUTPUT_DIR, filebase + ".json"),
                  json.dumps(metadata, indent=2))

        # Save screenshot
        try:
            page.screenshot(path=os.path.join(OUTPUT_DIR, filebase + ".png"),
                            full_page=True)
        except:
            pass

        all_pages.append(metadata)

        # Extract internal mortgage links
        try:
            # Get all hrefs
            links = page.eval_on_selector_all("a", "els => els.map(el => el.href)")
        except:
            links = []

        for link in links:
            # 1. Normalize the link (strips slash)
            normalized_link = normalize_url(link)

            # 2. Check if it fits criteria and hasn't been visited
            if (is_mortgage_page(normalized_link) 
                and normalized_link not in visited 
                and normalized_link not in queue): # Prevent adding to queue if already there
                
                queue.append(normalized_link)

    # Save index summary
    save_file(
        os.path.join(OUTPUT_DIR, "summary.json"),
        json.dumps(all_pages, indent=2)
    )

    browser.close()

print("\n✅ Mortgage section crawl completed!")
print(f"📁 Data saved in: {OUTPUT_DIR}")
print(f"📊 Total unique pages scraped: {len(all_pages)}")