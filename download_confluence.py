import requests
import xml.etree.ElementTree as ET
import os
import re
import time
from urllib.parse import urlparse, unquote

# Configuration
SITEMAP_URL = "https://stage.efas.eu/api/fms/confluence_sitemap.xml"
OUTPUT_DIR = "downloaded_pages"
DELAY_SECONDS = 1  # Polite delay between requests to avoid overwhelming the server


def get_sitemap_urls(sitemap_url):
    """Fetches the sitemap and parses all <loc> URLs."""
    try:
        print(f"Fetching sitemap from: {sitemap_url}")
        response = requests.get(sitemap_url, timeout=10)
        response.raise_for_status()

        # Parse XML
        root = ET.fromstring(response.content)

        # Sitemaps usually have a namespace, e.g., {http://www.sitemaps.org/schemas/sitemap/0.9}
        # We will search for 'loc' tags regardless of namespace to be robust.
        urls = []
        for elem in root.iter():
            if 'loc' in elem.tag:
                if elem.text:
                    urls.append(elem.text.strip())

        print(f"Found {len(urls)} pages in sitemap.")
        return urls

    except Exception as e:
        print(f"Error fetching sitemap: {e}")
        return []


def sanitize_filename(url):
    """Creates a safe filename from the URL."""
    parsed = urlparse(url)
    # Get the path, unquote it (convert %20 to space, etc.), and take the last segment
    path = unquote(parsed.path).strip('/')

    # If the URL ends in a slash or is empty, name it 'index'
    if not path:
        filename = "index"
    else:
        # Replace slashes with underscores to keep structure flat, or take the last part
        filename = path.replace('/', '_')

    # Remove characters that are invalid in filenames
    filename = re.sub(r'[<>:"/\\|?*]', '', filename)

    # Ensure it has an extension (assuming HTML for Confluence pages)
    if not filename.endswith('.html') and not filename.endswith('.htm'):
        filename += '.html'

    return filename


def download_page(url, output_dir):
    """Downloads a single page and saves it to the output directory."""
    try:
        filename = sanitize_filename(url)
        filepath = os.path.join(output_dir, filename)

        # specific check: don't re-download if it already exists (optional)
        # if os.path.exists(filepath):
        #     print(f"Skipping (exists): {filename}")
        #     return

        print(f"Downloading: {url} -> {filename}")
        response = requests.get(url, timeout=15)
        response.raise_for_status()

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(response.text)

    except Exception as e:
        print(f"Failed to download {url}: {e}")


def main():
    # Create output directory if it doesn't exist
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    urls = get_sitemap_urls(SITEMAP_URL)

    if not urls:
        print("No URLs found. Exiting.")
        return

    print(f"Starting download of {len(urls)} pages...")

    for i, url in enumerate(urls):
        break
        download_page(url, OUTPUT_DIR)

        # Progress indicator
        if (i + 1) % 10 == 0:
            print(f"Processed {i + 1}/{len(urls)} pages.")

        time.sleep(DELAY_SECONDS)

    print("Download complete.")


if __name__ == "__main__":
    main()
