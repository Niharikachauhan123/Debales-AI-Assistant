import json
import os
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from app.config import SEED_URLS, SCRAPED_DATA_PATH, MAX_DISCOVERED_LINKS


HEADERS = {
    "User-Agent": "Mozilla/5.0 DebalesAIInternAssignmentBot/1.0"
}


def is_valid_debales_url(url: str) -> bool:
    parsed = urlparse(url)

    if "debales.ai" not in parsed.netloc:
        return False

    blocked_extensions = (
        ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp",
        ".pdf", ".zip", ".mp4", ".mp3", ".ico"
    )

    if parsed.path.lower().endswith(blocked_extensions):
        return False

    return True


def normalize_url(url: str) -> str:
    return url.split("#")[0].split("?")[0].rstrip("/")


def clean_text(text: str) -> str:
    return " ".join(text.split())


def fetch_html(url: str) -> str:
    response = requests.get(url, headers=HEADERS, timeout=20)
    response.raise_for_status()
    return response.text


def extract_text_from_html(html: str) -> tuple[str, str]:
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup(["script", "style", "noscript", "header", "footer", "nav"]):
        tag.decompose()

    title = soup.title.get_text(strip=True) if soup.title else "Untitled Page"

    main = soup.find("main")
    if main:
        text = main.get_text(separator=" ")
    else:
        text = soup.get_text(separator=" ")

    return title, clean_text(text)


def discover_debales_links(seed_urls: list[str]) -> list[str]:
    discovered = set(normalize_url(url) for url in seed_urls)

    priority_keywords = [
        "blog",
        "integration",
        "integrations",
        "product",
        "platform",
        "solution",
        "solutions",
        "case-study",
        "resources",
        "pricing",
        "about",
    ]

    for seed_url in seed_urls:
        try:
            html = fetch_html(seed_url)
            soup = BeautifulSoup(html, "html.parser")

            for link_tag in soup.find_all("a", href=True):
                absolute_url = normalize_url(urljoin(seed_url, link_tag["href"]))

                if not is_valid_debales_url(absolute_url):
                    continue

                lower_url = absolute_url.lower()

                if any(keyword in lower_url for keyword in priority_keywords):
                    discovered.add(absolute_url)

                if len(discovered) >= MAX_DISCOVERED_LINKS:
                    break

        except Exception as error:
            print(f"[WARN] Could not discover links from {seed_url}: {error}")

    return sorted(discovered)


def scrape_single_page(url: str) -> dict | None:
    try:
        html = fetch_html(url)
        title, content = extract_text_from_html(html)

        if len(content) < 120:
            print(f"[SKIP] Too little content: {url}")
            return None

        return {
            "url": url,
            "title": title,
            "content": content,
            "content_length": len(content),
        }

    except Exception as error:
        print(f"[WARN] Failed scraping {url}: {error}")
        return None


def scrape_debales_site() -> list[dict]:
    os.makedirs("data", exist_ok=True)

    urls = discover_debales_links(SEED_URLS)
    print(f"Discovered {len(urls)} Debales URLs.")

    scraped_pages = []

    for url in urls:
        print(f"Scraping: {url}")
        page = scrape_single_page(url)

        if page:
            scraped_pages.append(page)

    with open(SCRAPED_DATA_PATH, "w", encoding="utf-8") as file:
        json.dump(scraped_pages, file, indent=4, ensure_ascii=False)

    print(f"Saved {len(scraped_pages)} pages to {SCRAPED_DATA_PATH}")
    return scraped_pages


if __name__ == "__main__":
    scrape_debales_site()
