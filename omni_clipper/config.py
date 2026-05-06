import json
from pathlib import Path
from typing import Dict, Optional
from pydantic import BaseModel, Field

DEFAULT_CONFIG_PATH = Path.home() / ".config" / "omni-clipper" / "config.json"


class Config(BaseModel):
    knowledge_base_path: Optional[Path] = None
    default_folder: str = "clipper"
    assets_folder: str = "assets"
    filename_conflict_strategy: str = Field(default="prompt", pattern="^(prompt|overwrite|rename)$")
    cookies: Dict[str, str] = {}


def load_config(config_path: Optional[Path] = None) -> Config:
    path = config_path or DEFAULT_CONFIG_PATH

    if path.exists():
        with open(path, "r") as f:
            data = json.load(f)
        return Config(**data)

    return Config()


def save_default_config(config_path: Optional[Path] = None):
    path = config_path or DEFAULT_CONFIG_PATH
    path.parent.mkdir(parents=True, exist_ok=True)

    config = Config()
    with open(path, "w") as f:
        json.dump(config.model_dump(mode="json"), f, indent=2, default=str)
