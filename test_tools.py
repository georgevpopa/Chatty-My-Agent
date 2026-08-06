import os
from pathlib import Path
from tools import read_file

def test_read_file_success(tmp_path):
    test_file = tmp_path / "test.txt"
    test_content = "Hello, World!\nThis is a test file."
    test_file.write_text(test_content, encoding="utf-8")

    result = read_file(str(test_file))

    assert result == test_content

def test_read_file_not_found(tmp_path):
    non_existent_file = tmp_path / "does_not_exist.txt"

    result = read_file(str(non_existent_file))

    assert result.startswith("Error reading file:")
    assert "No such file or directory" in result or "does_not_exist.txt" in result

def test_read_file_permission_error(tmp_path):
    test_file = tmp_path / "unreadable.txt"
    test_file.write_text("Secret content", encoding="utf-8")

    os.chmod(test_file, 0o000)

    result = read_file(str(test_file))

    os.chmod(test_file, 0o666)

    assert result.startswith("Error reading file:")
    assert "Permission denied" in result
