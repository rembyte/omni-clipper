# tests/test_storage.py
from omni_clipper.storage import build_markdown_with_frontmatter

def test_build_markdown_with_frontmatter():
    content = "# Hello\n\nWorld"
    metadata = {
        "title": "Test Article",
        "source_url": "https://example.com",
        "tags": ["test", "python"],
        "category": "Tech"
    }
    md = build_markdown_with_frontmatter(content, metadata)
    assert "---" in md
    assert 'title: "Test Article"' in md
    assert 'tags:' in md
    assert '  - "test"' in md
    assert "# Hello" in md
