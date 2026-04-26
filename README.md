# Omni-Clipper

A command-line web clipper that converts web pages to Markdown and saves them to your knowledge base.

## Features

- Extract article content using readability algorithm
- Convert HTML to clean Markdown
- Download and localize images
- Support tags and categories
- Configurable knowledge base path
- Filename conflict handling
- Preview mode (dry-run)

## Installation

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install -e .
```

## Quick Start

```bash
# Initialize configuration
omni-clipper init-config

# Edit your config to set your knowledge base path
# Then clip a web page
omni-clipper https://example.com/article
```

## Usage

### Basic Usage
```bash
omni-clipper https://example.com/article
```

### With Tags and Category
```bash
omni-clipper https://example.com/article --tags "python, web" --category "Tech Articles"
```

### Target Folder
```bash
omni-clipper https://example.com/article --folder "Articles/tech"
```

### Preview Mode
```bash
omni-clipper https://example.com/article --dry-run
```

### Overwrite Existing
```bash
omni-clipper https://example.com/article --overwrite
```

## Configuration

Config file location: `~/.config/omni-clipper/config.json`

```json
{
  "knowledge_base_path": "/path/to/your/knowledge-base",
  "default_folder": "clipper",
  "assets_folder": "assets",
  "filename_conflict_strategy": "prompt"
}
```

Options:
- `knowledge_base_path`: Path to your knowledge base directory
- `default_folder`: Default subfolder for clipped articles
- `assets_folder`: Folder for downloaded images
- `filename_conflict_strategy`: `prompt`, `overwrite`, or `rename`

## Troubleshooting

### "knowledge_base_path not configured"
Run `omni-clipper init-config` and edit the config file to set your knowledge base path.

### Images not downloading
Check your internet connection or try again. Failed images will be skipped with a warning.
