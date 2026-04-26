# tests/test_utils.py
from omni_clipper.utils import sanitize_filename

def test_sanitize_filename_removes_invalid_chars():
    assert sanitize_filename('Hello/World:How*Are?You') == 'Hello_World_How_Are_You'

def test_sanitize_filename_trims_long_names():
    long_name = "a" * 300
    result = sanitize_filename(long_name)
    assert len(result) <= 200

def test_sanitize_filename_handles_spaces():
    assert sanitize_filename("Hello World Test") == "Hello-World-Test"
