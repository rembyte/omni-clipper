import requests
from readability import Document
from omni_clipper.models import Article

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"


def fetch_url(url: str, timeout: int = 30) -> str:
    headers = {"User-Agent": USER_AGENT}
    response = requests.get(url, headers=headers, timeout=timeout)
    response.raise_for_status()
    return response.text


def extract_article(html: str, url: str) -> Article:
    doc = Document(html)

    return Article(
        title=doc.title() or "Untitled",
        content=doc.summary(),  # This gives the cleaned HTML
        url=url,
        author=doc.author() if hasattr(doc, 'author') else None,
    )
