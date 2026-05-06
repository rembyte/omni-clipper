# omni_clipper/downloader.py
import re
import hashlib
import requests
from pathlib import Path
from typing import List
from urllib.parse import urlparse
from omni_clipper.models import Image

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

def extract_images(markdown: str) -> List[Image]:
    pattern = r'!\[([^\]]*)\]\(([^)]+)\)'
    matches = re.findall(pattern, markdown)

    images = []
    seen_urls = set()
    for alt, url in matches:
        # Skip data URIs and relative URLs
        if url.startswith("data:") or not url.startswith(("http://", "https://")):
            continue

        # Skip duplicate URLs
        if url in seen_urls:
            continue

        parsed = urlparse(url)
        path_lower = parsed.path.lower()
        domain = parsed.netloc.lower()

        # Skip article pages (not images)
        if 'mp.weixin.qq.com/s?' in url or '/article/' in path_lower:
            continue

        # Check if it looks like an image
        is_image = False

        # Check extension in path
        valid_image_extensions = ('.png', '.jpg', '.jpeg', '.gif', '.webp', '.bmp', '.svg')
        if any(path_lower.endswith(ext) for ext in valid_image_extensions):
            is_image = True

        # Check query params for wx_fmt (WeChat) or asf= (WeChat)
        if 'wx_fmt=' in url or 'tp=' in url or 'rf=' in url:
            is_image = True

        # Check for known image CDN domains
        image_domains = ['mmbiz.qpic.cn', 'qpic.cn', 'qlogo.cn']
        if any(img_domain in domain for img_domain in image_domains):
            is_image = True

        if not is_image:
            continue

        seen_urls.add(url)
        filename = Path(parsed.path).name or "image"
        images.append(Image(original_url=url, local_filename=filename))

    return images

def download_image(url: str, save_path: Path) -> bool:
    try:
        headers = {"User-Agent": USER_AGENT}
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()

        save_path.parent.mkdir(parents=True, exist_ok=True)
        with open(save_path, "wb") as f:
            f.write(response.content)
        return True
    except Exception:
        return False

def get_image_filename(url: str, index: int) -> str:
    parsed = urlparse(url)
    ext = Path(parsed.path).suffix or ".png"
    hash_prefix = hashlib.md5(url.encode()).hexdigest()[:8]
    return f"img-{index}-{hash_prefix}{ext}"


def replace_image_urls(markdown: str, url_replacements: dict) -> str:
    """Replace image URLs in markdown with local paths.

    url_replacements: {original_url: local_path}
    """
    for original_url, local_path in url_replacements.items():
        # Match any alt text with the exact URL
        pattern = r'!\[([^\]]*)\]\(' + re.escape(original_url) + r'\)'
        replacement = rf'![\1]({local_path})'
        markdown = re.sub(pattern, replacement, markdown)
    return markdown


def clean_invalid_image_links(markdown: str) -> str:
    """Remove image links that look like article links, not real images."""
    lines = markdown.split('\n')
    result = []
    for line in lines:
        # Check if line is an image link
        match = re.match(r'!\[([^\]]*)\]\(([^)]+)\)', line.strip())
        if match:
            url = match.group(2)
            # Remove article links masquerading as images
            if 'mp.weixin.qq.com/s?' in url or not url.startswith(('http://', 'https://', 'assets/', './')):
                continue  # Skip this invalid image line
        result.append(line)
    return '\n'.join(result)
