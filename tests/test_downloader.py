# tests/test_downloader.py
from omni_clipper.downloader import extract_images

def test_extract_images_from_markdown():
    md = """
    # Hello

    ![Alt 1](https://example.com/img1.png)

    Some text

    ![Alt 2](https://example.com/img2.jpg)
    """
    images = extract_images(md)
    assert len(images) == 2
    assert images[0].original_url == "https://example.com/img1.png"
    assert images[1].original_url == "https://example.com/img2.jpg"

def test_extract_images_skips_data_urls():
    md = '![Alt](data:image/png;base64,abc123)'
    images = extract_images(md)
    assert len(images) == 0
