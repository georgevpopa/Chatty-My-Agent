from unittest.mock import patch
from plugins import ensure_plugin_dir
from pathlib import Path

def test_ensure_plugin_dir():
    with patch.object(Path, "mkdir") as mock_mkdir:
        ensure_plugin_dir()
        mock_mkdir.assert_called_once_with(parents=True, exist_ok=True)
