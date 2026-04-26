from datetime import datetime
from pathlib import Path
from typing import List, Optional
from pydantic import BaseModel


class Metadata(BaseModel):
    tags: List[str] = []
    category: Optional[str] = None
    source_url: str
    clipped_at: datetime


class Image(BaseModel):
    original_url: str
    local_filename: str
    local_path: Optional[Path] = None


class Article(BaseModel):
    title: str
    content: str  # HTML content
    markdown: str = ""
    url: str
    author: Optional[str] = None
    date: Optional[str] = None
    images: List[Image] = []
    metadata: Optional[Metadata] = None
