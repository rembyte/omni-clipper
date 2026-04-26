from omni_clipper.converter import html_to_markdown

def test_html_to_markdown_basic():
    html = "<h1>Hello</h1><p>World</p>"
    md = html_to_markdown(html)
    assert "# Hello" in md
    assert "World" in md

def test_html_to_markdown_links():
    html = '<a href="https://example.com">Link</a>'
    md = html_to_markdown(html)
    assert "[Link](https://example.com)" in md
