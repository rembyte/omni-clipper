import time
import requests
from urllib.parse import urlparse
from readability import Document
from omni_clipper.models import Article

USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

def get_headers(url: str) -> dict:
    """Get headers tailored to the specific domain"""
    domain = urlparse(url).netloc

    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate",  # Let requests handle encoding
        "Cache-Control": "max-age=0",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "same-origin" if "zhihu.com" in domain else "none",
        "Sec-Fetch-User": "?1",
    }

    # Add Referer for specific sites
    if "zhihu.com" in domain:
        headers["Referer"] = "https://www.zhihu.com/"
        headers["Sec-Fetch-Site"] = "same-site"

    return headers


def fetch_url_simple(url: str, cookies: dict = None, timeout: int = 30) -> str:
    session = requests.Session()

    # First request to establish session
    if "zhihu.com" in url:
        try:
            session.get("https://www.zhihu.com/", headers=get_headers("https://www.zhihu.com/"), timeout=10)
            time.sleep(0.5)
        except Exception:
            pass

    response = session.get(
        url,
        headers=get_headers(url),
        cookies=cookies or {},
        timeout=timeout,
        allow_redirects=True
    )
    response.raise_for_status()
    return response.text


def fetch_url_with_browser(url: str, timeout: int = 30000) -> str:
    """Use Playwright to fetch the page with real browser rendering"""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                '--no-sandbox',
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--disable-web-security',
                '--disable-features=IsolateOrigins,site-per-process',
            ]
        )

        # Add stealth scripts to avoid detection
        context = browser.new_context(
            user_agent=USER_AGENT,
            viewport={"width": 1920, "height": 1080},
            locale="zh-CN",
            extra_http_headers={"Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"},
            device_scale_factor=1,
            java_script_enabled=True,
            timezone_id="Asia/Shanghai",
            geolocation={"latitude": 31.2304, "longitude": 121.4737},
            permissions=["geolocation"],
        )

        # Inject stealth script
        context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
            Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
            Object.defineProperty(navigator, 'languages', {get: () => ['zh-CN', 'zh', 'en']});
            window.chrome = {runtime: {}};
        """)

        page = context.new_page()

        # Visit multiple random pages first to build session
        if "zhihu.com" in url:
            page.goto("https://www.zhihu.com/signin", wait_until="domcontentloaded", timeout=timeout)
            page.wait_for_timeout(1500)
            page.goto("https://www.zhihu.com/explore", wait_until="domcontentloaded", timeout=timeout)
            page.wait_for_timeout(1500)

        page.goto(url, wait_until="domcontentloaded", timeout=timeout)
        # Wait for JS to render content
        page.wait_for_timeout(3000)
        # Human-like scrolling
        page.evaluate("window.scrollBy(0, 100)")
        page.wait_for_timeout(500)
        page.evaluate("window.scrollBy(0, 200)")
        page.wait_for_timeout(1000)
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(1000)

        html = page.content()
        browser.close()
        return html


def should_use_browser(url: str) -> bool:
    """Determine if headless browser should be used for the site"""
    domain = urlparse(url).netloc.lower()
    # Sites that need browser rendering due to anti-bot or dynamic content
    browser_required = [
        'zhihu.com', 'zhuanlan.zhihu.com',  # 知乎
        'mp.weixin.qq.com',                   # 微信公众号
        'weixin.qq.com',                      # 微信
        'medium.com',                         # Medium
        'twitter.com', 'x.com',              # Twitter/X
        'linkedin.com',                       # LinkedIn
    ]
    return any(site in domain for site in browser_required)


def fetch_url(url: str, cookies: dict = None, timeout: int = 30) -> str:
    # Use browser directly for sites known to need it
    if should_use_browser(url):
        return fetch_url_with_browser(url, timeout * 1000)

    try:
        return fetch_url_simple(url, cookies, timeout)
    except Exception:
        # Fallback to headless browser for other failures
        return fetch_url_with_browser(url, timeout * 1000)


def extract_title(html: str, doc: Document) -> str:
    """Extract article title with fallback for specific sites"""
    # Try readability first
    title = doc.title()
    if title and title != "[no-title]":
        return title

    # Fallback: try to extract from HTML meta tags
    import re

    # Try og:title
    match = re.search(r'<meta[^>]*property=["\']og:title["\'][^>]*content=["\']([^"\']+)["\']', html, re.IGNORECASE)
    if match:
        return match.group(1)

    # Try meta title
    match = re.search(r'<meta[^>]*name=["\']title["\'][^>]*content=["\']([^"\']+)["\']', html, re.IGNORECASE)
    if match:
        return match.group(1)

    # Try title tag
    match = re.search(r'<title[^>]*>([^<]+)</title>', html, re.IGNORECASE)
    if match:
        return match.group(1).strip()

    # Try WeChat specific title
    match = re.search(r'<h1[^>]*class=["\'][^"\']*rich_media_title[^"\']*["\'][^>]*>([^<]+)</h1>', html, re.IGNORECASE)
    if match:
        return match.group(1).strip()

    return "Untitled"


def preprocess_html(html: str) -> str:
    """Preprocess HTML to fix lazy-loaded images (WeChat, etc.)"""
    # Convert data-src to src for lazy-loaded images
    import re
    # First replace data-src in img tags
    html = re.sub(r'<img([^>]*)data-src=([\'"])([^\'"]+)\2([^>]*)>', r'<img\1src=\2\3\2\4>', html)
    # Also handle cases where data-src comes before src
    html = re.sub(r'(<img[^>]*)(data-src=[\'"])([^\'"]+)([\'"])([^>]*src=[\'"][^\'"]+[\'"])?([^>]*>)', r'\1src=\2\3\4\5\6', html)
    return html


def extract_article(html: str, url: str) -> Article:
    # Preprocess to fix lazy-loaded images
    processed_html = preprocess_html(html)
    doc = Document(processed_html)

    return Article(
        title=extract_title(html, doc),
        content=doc.summary(),  # This gives the cleaned HTML
        url=url,
        author=doc.author() if hasattr(doc, 'author') else None,
    )
