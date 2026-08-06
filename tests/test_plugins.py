import pytest
from pathlib import Path
import plugins

def test_list_plugins_invalid_plugin(monkeypatch, tmp_path):
    # Mock PLUGIN_DIR to point to our temporary directory
    monkeypatch.setattr(plugins, "PLUGIN_DIR", tmp_path)

    # Create an invalid Python file in the temporary directory
    invalid_file = tmp_path / "invalid.py"
    invalid_file.write_text("this is not valid python code\n  def wrong(")

    # Run list_plugins
    result = plugins.list_plugins()

    # Assertions
    assert len(result) == 1
    assert result[0]["name"] == "invalid"
    assert result[0]["module"] is None
    assert result[0]["path"] == str(invalid_file)
    assert result[0]["description"].startswith("Error:")
