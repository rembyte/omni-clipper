import html2text

def html_to_markdown(html: str, base_url: str = "") -> str:
    h = html2text.HTML2Text()
    h.ignore_links = False
    h.ignore_images = False
    h.body_width = 0  # Don't wrap lines
    h.baseurl = base_url
    return h.handle(html).strip()
