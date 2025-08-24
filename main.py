from typing import Any
import bs4
import httpx
import os
import json
from tqdm import tqdm
from pathlib import Path
import logging
import datetime

# Set up logging
CURRENT_DATE = datetime.datetime.now().strftime("%Y-%m-%d")
LOG_FILE = f"{CURRENT_DATE}.log"
logging.basicConfig(filename=LOG_FILE, level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
logger = logging.getLogger()


# Fetch basic page 
NODE_BOUNDS: list[int] = [6, 300] # Page nodes, 6 to 85 inclusive
BASE_URL = "https://orangebook.arcelormittal.com/node/{}"
LINKS_FILE = "LINKS.txt"
PROGRESS_FILE = "PROGRESS.json"

def load_progress() -> Any | dict[str, Any]:
    """Load scraping progress from file."""
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, mode='r') as f:
            return json.load(f)
    return {"last_node": NODE_BOUNDS[0] - 1, "found_links": []}

def save_progress(last_node, found_links) -> None:
    """Save scraping progress to file."""
    progress: dict[str, Any] = {"last_node": last_node, "found_links": found_links}
    with open(PROGRESS_FILE, mode='w') as f:
        json.dump(progress, fp=f, indent=2)

def save_link_to_file(link) -> None:
    """Save a single link to the links file."""
    with open(LINKS_FILE, mode='a') as f:
        f.write(f"{link}\n")

def load_existing_links() -> set[str] | set:
    """Load existing links from file to avoid duplicates."""
    if os.path.exists(LINKS_FILE):
        with open(LINKS_FILE, mode='r') as f:
            return set(line.strip() for line in f)
    return set()

def fetch_page(node_id) -> str:
    url: str = BASE_URL.format(node_id)
    response: httpx.Response = httpx.get(url)
    response.raise_for_status()
    return response.text

def parse_page(html):
    soup = bs4.BeautifulSoup(html, "html.parser")
    # Find a with class "action-btn-item"
    action_btn_item = soup.find("a", class_="action-btn-item")
    if action_btn_item:
        href = action_btn_item.get("href")
        if href and href.endswith(".xlsx"):
            return href
    return None

def fetch_all_excel_links() -> list[str]:
    """Fetch Excel links with progress bar and persistence."""
    # Load previous progress
    progress = load_progress()
    existing_links = load_existing_links()
    start_node = progress["last_node"] + 1
    
    logger.info(f"Resuming from node {start_node}")
    
    # Create progress bar
    total_nodes = NODE_BOUNDS[1] - start_node + 1
    with tqdm(total=total_nodes, desc="Scraping nodes", unit="node") as pbar:
        for node_id in range(start_node, NODE_BOUNDS[1] + 1):
            try:
                pbar.set_description(f"Fetching node {node_id}")
                html: str = fetch_page(node_id)
                link = parse_page(html)
                
                if link and link not in existing_links:
                    tqdm.write(f"Found new Excel link: {link}")
                    save_link_to_file(link)
                    existing_links.add(link)
                
                # Save progress every 10 nodes
                if node_id % 10 == 0:
                    save_progress(node_id, list(existing_links))
                
            except Exception as e:
                tqdm.write(f"Error processing node {node_id}: {e}")
            
            pbar.update(1)
    
    # Save final progress
    save_progress(NODE_BOUNDS[1], list(existing_links))
    return list(existing_links)

def download_excel_file(url, dest_folder="downloads") -> str:
    import os
    os.makedirs(dest_folder, exist_ok=True)
    local_filename = os.path.join(dest_folder, url.split("/")[-1])
    full_url = f"https://orangebook.arcelormittal.com{url}" if url.startswith("/") else url
    with httpx.stream("GET", url=full_url) as r:
        r.raise_for_status()
        with open(local_filename, mode="wb") as f:
            for chunk in r.iter_bytes():
                f.write(chunk)
    logger.info(f"Downloaded {local_filename}")
    return local_filename


def main() -> None:
    try:
        logger.info("Starting Excel link scraping...")
        excel_links: list[str] = fetch_all_excel_links()
        logger.info(f"\nScraping complete! Total Excel links found: {len(excel_links)}")
        
        if excel_links:
            logger.info(f"Links saved to: {LINKS_FILE}")
            
            # Ask if user wants to download files
            download: str = input("\nDownload all Excel files? (y/N): ").lower().strip()
            if download in ['y', 'yes']:
                logger.info("Downloading Excel files...")
                with tqdm(excel_links, desc="Downloading", unit="file") as pbar:
                    for link in pbar:
                        try:
                            pbar.set_description(f"Downloading {os.path.basename(link)}")
                            download_excel_file(link)
                        except Exception as e:
                            tqdm.write(f"Error downloading {link}: {e}")
                        pbar.update(1)
        else:
            logger.info("No Excel links found.")
            
    except KeyboardInterrupt:
        logger.info("\nScraping interrupted. Progress has been saved.")
    except Exception as e:
        logger.info(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
