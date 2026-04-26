from omni_clipper.extractor import extract_article


def test_extract_article_basic():
    html = """
    <html>
        <head><title>Test Article</title></head>
        <body>
            <article>
                <h1>Test Article</h1>
                <p>This is the content.</p>
            </article>
        </body>
    </html>
    """
    article = extract_article(html, "https://example.com")
    assert article.title == "Test Article"
    assert "content" in article.content.lower()


def test_extract_article_default_title():
    html = "<html><body><p>Content without title</p></body></html>"
    article = extract_article(html, "https://example.com")
    assert article.title == "Untitled" or len(article.title) > 0
