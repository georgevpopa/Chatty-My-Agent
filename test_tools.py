import pytest
import tempfile
import os
from unittest.mock import patch
from pathlib import Path
from tools import read_file

def test_read_file_success():
    with tempfile.NamedTemporaryFile(mode='w', delete=False, encoding='utf-8') as f:
        f.write("test content")
        temp_path = f.name

    try:
        content = read_file(temp_path)
        assert content == "test content"
    finally:
        os.unlink(temp_path)

def test_read_file_error_not_found():
    non_existent_path = "this_file_should_not_exist_12345.txt"
    content = read_file(non_existent_path)
    assert content.startswith("Error reading file:")
    assert "No such file or directory" in content

@patch('tools.Path.read_text')
def test_read_file_error_mocked(mock_read_text):
    mock_read_text.side_effect = Exception("Simulated read error")
    content = read_file("dummy_path.txt")
    assert content == "Error reading file: Simulated read error"
