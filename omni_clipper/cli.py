# omni_clipper/cli.py
from datetime import datetime
from pathlib import Path
from typing import Optional
import typer
from omni_clipper.config import load_config, save_default_config, DEFAULT_CONFIG_PATH
from omni_clipper.converter import html_to_markdown
from omni_clipper.downloader import (
    download_image,
    extract_images,
    get_image_filename,
    replace_image_urls,
    clean_invalid_image_links,
)
from omni_clipper.extractor import extract_article, fetch_url
from omni_clipper.storage import (
    ConflictStrategy,
    build_markdown_with_frontmatter,
    handle_conflict,
    save_markdown,
)
from omni_clipper.utils import sanitize_filename

app = typer.Typer(help="Web clipper to Markdown converter")

@app.command()
def clip(
    url: str = typer.Argument(..., help="URL of the web page to clip"),
    folder: Optional[str] = typer.Option(None, "--folder", "-f", help="Target subfolder in knowledge base"),
    tags: Optional[str] = typer.Option(None, "--tags", "-t", help="Comma-separated tags"),
    category: Optional[str] = typer.Option(None, "--category", "-c", help="Article category"),
    overwrite: bool = typer.Option(False, "--overwrite", "-o", help="Overwrite existing file without prompting"),
    dry_run: bool = typer.Option(False, "--dry-run", "-n", help="Preview mode, don't save files"),
):
    """Clip a web page and save as Markdown."""
    config = load_config()

    if not config.knowledge_base_path:
        typer.echo("Error: knowledge_base_path not configured.", err=True)
        typer.echo(f"Please set it in {DEFAULT_CONFIG_PATH}", err=True)
        raise typer.Exit(1)

    kb_path = Path(config.knowledge_base_path).expanduser()
    target_folder = folder or config.default_folder

    typer.echo(f"📥 Fetching: {url}")
    try:
        html = fetch_url(url, cookies=config.cookies)
    except Exception as e:
        typer.echo(f"❌ Failed to fetch URL: {e}", err=True)
        raise typer.Exit(1)

    typer.echo("🔍 Extracting article...")
    article = extract_article(html, url)

    typer.echo("🔄 Converting to Markdown...")
    article.markdown = html_to_markdown(article.content, url)

    # Extract and download images
    typer.echo("🖼️  Processing images...")
    images = extract_images(article.markdown)
    if images:
        safe_title = sanitize_filename(article.title)
        assets_dir = kb_path / config.assets_folder / safe_title

        url_replacements = {}
        for idx, img in enumerate(images, 1):
            img_filename = get_image_filename(img.original_url, idx)
            img_path = assets_dir / img_filename

            if not dry_run:
                if download_image(img.original_url, img_path):
                    # Replace URL in markdown with relative path
                    relative_path = Path(config.assets_folder) / safe_title / img_filename
                    url_replacements[img.original_url] = relative_path.as_posix()
                    typer.echo(f"   ✓ Downloaded: {img_filename}")
                else:
                    typer.echo(f"   ⚠️  Failed: {img.original_url[:80]}...")

        # Batch replace all URLs after downloading
        if url_replacements:
            article.markdown = replace_image_urls(article.markdown, url_replacements)

        # Clean up invalid image links (article links masquerading as images)
        article.markdown = clean_invalid_image_links(article.markdown)
    else:
        typer.echo("   No images found")

    # Build metadata
    tag_list = [t.strip() for t in (tags or "").split(",") if t.strip()]

    metadata = {
        "title": article.title,
        "source_url": url,
        "clipped_at": datetime.now(),
        "category": category,
        "tags": tag_list,
    }

    full_markdown = build_markdown_with_frontmatter(article.markdown, metadata)

    # Determine output path
    filename = sanitize_filename(article.title) + ".md"
    output_dir = kb_path / target_folder
    output_path = output_dir / filename

    # Handle conflict
    strategy = ConflictStrategy.OVERWRITE if overwrite else ConflictStrategy.PROMPT
    final_path = handle_conflict(output_path, strategy)

    if final_path is None:
        typer.echo("❌ Operation cancelled.")
        raise typer.Exit(1)

    if dry_run:
        typer.echo("\n📄 Preview (would save to):")
        typer.echo(f"   {final_path}")
        typer.echo("\n" + full_markdown[:500] + ("..." if len(full_markdown) > 500 else ""))
    else:
        save_markdown(full_markdown, final_path)
        typer.echo(f"✅ Saved to: {final_path}")

@app.command()
def init_config():
    """Initialize default configuration file."""
    if DEFAULT_CONFIG_PATH.exists():
        if not typer.confirm(f"Config already exists at {DEFAULT_CONFIG_PATH}. Overwrite?"):
            raise typer.Exit(0)

    save_default_config()
    typer.echo(f"✅ Config created: {DEFAULT_CONFIG_PATH}")
    typer.echo("Please edit it to set your knowledge_base_path.")

if __name__ == "__main__":
    app()
