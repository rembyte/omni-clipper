# omni_clipper/utils.py
import re
from pathlib import Path

def sanitize_filename(title: str, max_length: int = 200) -> str:
    # Replace invalid characters
    filename = re.sub(r'[\/:*?"<>|]', '_', title)
    # Replace spaces with hyphens
    filename = re.sub(r'\s+', '-', filename)
    # Trim to max length
    if len(filename) > max_length:
        filename = filename[:max_length]
    return filename.strip('-_')

def get_unique_path(base_path: Path, filename: str) -> Path:
    stem = Path(filename).stem
    suffix = Path(filename).suffix
    counter = 1
    candidate = base_path / filename

    while candidate.exists():
        candidate = base_path / f"{stem}-{counter}{suffix}"
        counter += 1

    return candidate
