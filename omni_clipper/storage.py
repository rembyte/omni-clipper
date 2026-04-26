# omni_clipper/storage.py
import sys
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Dict, Optional
from omni_clipper.utils import get_unique_path

class ConflictStrategy(Enum):
    PROMPT = "prompt"
    OVERWRITE = "overwrite"
    RENAME = "rename"

def build_markdown_with_frontmatter(content: str, metadata: Dict) -> str:
    lines = ["---"]
    for key, value in metadata.items():
        if isinstance(value, list):
            lines.append(f"{key}:")
            for item in value:
                lines.append(f'  - "{item}"')
        elif isinstance(value, datetime):
            lines.append(f"{key}: {value.isoformat()}")
        elif value is not None:
            lines.append(f'{key}: "{value}"')
    lines.append("---")
    lines.append("")
    lines.append(content)
    return "\n".join(lines)

def prompt_conflict_strategy(filename: str) -> ConflictStrategy:
    print(f"\nFile '{filename}' already exists.", file=sys.stderr)
    print("Choose an option:", file=sys.stderr)
    print("  1. Overwrite", file=sys.stderr)
    print("  2. Rename automatically (add number suffix)", file=sys.stderr)
    print("  3. Cancel", file=sys.stderr)

    while True:
        choice = input("Enter choice (1-3): ").strip()
        if choice == "1":
            return ConflictStrategy.OVERWRITE
        elif choice == "2":
            return ConflictStrategy.RENAME
        elif choice == "3":
            sys.exit(0)
        print("Invalid choice, try again.", file=sys.stderr)

def handle_conflict(
    file_path: Path,
    strategy: ConflictStrategy = ConflictStrategy.PROMPT
) -> Optional[Path]:
    if not file_path.exists():
        return file_path

    if strategy == ConflictStrategy.PROMPT:
        strategy = prompt_conflict_strategy(file_path.name)

    if strategy == ConflictStrategy.OVERWRITE:
        return file_path
    elif strategy == ConflictStrategy.RENAME:
        return get_unique_path(file_path.parent, file_path.name)

    return None

def save_markdown(content: str, file_path: Path) -> Path:
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    return file_path
