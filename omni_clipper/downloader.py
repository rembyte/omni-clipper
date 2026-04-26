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
    for alt, url in matches:
        # Skip data URIs and relative URLs
        if url.startswith("data:") or not url.startswith(("http://", "https://")):
            continue

        parsed = urlparse(url)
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
