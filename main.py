import bs4
import httpx

# Fetch basic page 
NODE_BOUNDS = [6, 85] # Page nodes, 6 to 85 inclusive
BASE_URL = "https://orangebook.arcelormittal.com/node/{}"

def fetch_page(node_id):
    url = BASE_URL.format(node_id)
    response = httpx.get(url)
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

def fetch_all_excel_links():
    excel_links = []
    for node_id in range(NODE_BOUNDS[0], NODE_BOUNDS[1] + 1):
    # for node_id in range(NODE_BOUNDS[0], 5 + 1):  # Limit to first 5 for testing
        print(f"Fetching node {node_id}...")
        html = fetch_page(node_id)
        link = parse_page(html)
        if link:
            print(f"Found Excel link: {link}")
            excel_links.append(link)
    return excel_links

def download_excel_file(url, dest_folder="downloads"):
    import os
    os.makedirs(dest_folder, exist_ok=True)
    local_filename = os.path.join(dest_folder, url.split("/")[-1])
    full_url = f"https://orangebook.arcelormittal.com{url}" if url.startswith("/") else url
    with httpx.stream("GET", full_url) as r:
        r.raise_for_status()
        with open(local_filename, "wb") as f:
            for chunk in r.iter_bytes():
                f.write(chunk)
    print(f"Downloaded {local_filename}")
    return local_filename


def main():
    excel_links = fetch_all_excel_links()
    print(f"Total Excel links found: {len(excel_links)}")
    for link in excel_links:
        download_excel_file(link)

if __name__ == "__main__":
    main()
