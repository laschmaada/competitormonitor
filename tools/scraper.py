import requests
import os
from bs4 import BeautifulSoup
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

SERPAPI_KEY = os.getenv("SERPAPI_KEY")
SCRAPE_TIMEOUT = 15

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36"
}


def search_competitor_ads(competitor_name: str, serpapi_key: str = None) -> list:
    key = serpapi_key or SERPAPI_KEY
    if not key:
        print("[Scraper] No SERPAPI_KEY — skipping ad search")
        return []
    try:
        params = {
            "engine": "google",
            "q": f"{competitor_name} insurance south africa",
            "api_key": key,
            "num": 5,
        }
        response = requests.get(
            "https://serpapi.com/search",
            params=params,
            timeout=SCRAPE_TIMEOUT
        )
        data = response.json()
        results = []
        for r in data.get("organic_results", []):
            results.append({
                "title":   r.get("title", ""),
                "snippet": r.get("snippet", ""),
                "url":     r.get("link", ""),
            })
        return results
    except Exception as e:
        print(f"[Scraper] Ad search failed: {e}")
        return []


def scrape_page(url: str, timeout: int = SCRAPE_TIMEOUT) -> dict:
    try:
        response = requests.get(url, headers=HEADERS, timeout=timeout)
        soup = BeautifulSoup(response.text, "html.parser")

        # Remove scripts and styles
        for tag in soup(["script", "style"]):
            tag.decompose()

        all_text = soup.get_text(separator=" ", strip=True)

        meta_tag = soup.find("meta", attrs={"name": "description"})
        meta_desc = meta_tag["content"] if meta_tag else ""

        return {
            "url":              url,
            "scraped_at":       datetime.utcnow().isoformat(),
            "page_title":       soup.title.string if soup.title else "",
            "h1":               soup.find("h1").get_text(strip=True) if soup.find("h1") else "",
            "h2s":              [h.get_text(strip=True) for h in soup.find_all("h2")],
            "meta_description": meta_desc,
            "word_count":       len(all_text.split()),
            "all_text":         all_text[:5000],
            "links":            [a["href"] for a in soup.find_all("a", href=True)][:20],
        }
    except Exception as e:
        print(f"[Scraper] Failed to scrape {url}: {e}")
        return None


def get_blog_posts(blog_url: str, num_posts: int = 5) -> list:
    try:
        page = scrape_page(blog_url)
        if not page:
            return []

        response = requests.get(blog_url, headers=HEADERS, timeout=SCRAPE_TIMEOUT)
        soup = BeautifulSoup(response.text, "html.parser")

        links = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if any(x in href for x in ["/blog", "/article", "/news", "/post"]):
                if href.startswith("http"):
                    links.append(href)
                elif href.startswith("/"):
                    base = "/".join(blog_url.split("/")[:3])
                    links.append(base + href)

        links = list(dict.fromkeys(links))[:num_posts]

        posts = []
        for link in links:
            post = scrape_page(link)
            if post:
                posts.append({
                    "title":      post.get("page_title", ""),
                    "url":        link,
                    "word_count": post.get("word_count", 0),
                    "h2s":        post.get("h2s", []),
                    "snippet":    post.get("all_text", "")[:300],
                })
        return posts
    except Exception as e:
        print(f"[Scraper] Blog scrape failed: {e}")
        return []


if __name__ == "__main__":
    print("Testing scraper...")
    result = scrape_page("https://www.example.com")
    if result:
        print(f"Title: {result['page_title']}")
        print(f"Word count: {result['word_count']}")
        print("Scraper working correctly")
