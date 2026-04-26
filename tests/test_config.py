from pathlib import Path
from omni_clipper.config import Config, load_config


def test_default_config():
    config = Config()
    assert config.default_folder == "clipper"
    assert config.assets_folder == "assets"
    assert config.filename_conflict_strategy == "prompt"


def test_config_from_file(tmp_path):
    config_file = tmp_path / "config.json"
    config_file.write_text('''{
        "knowledge_base_path": "/tmp/knowledge",
        "default_folder": "my-clips",
        "assets_folder": "images",
        "filename_conflict_strategy": "overwrite"
    }''')

    config = load_config(config_file)
    assert config.knowledge_base_path == Path("/tmp/knowledge")
    assert config.default_folder == "my-clips"
    assert config.assets_folder == "images"
