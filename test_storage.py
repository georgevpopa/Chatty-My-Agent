import json
from unittest.mock import patch

import storage


@patch("storage.CONFIG_PATH")
@patch("storage.ensure_dir")
def test_save_config(mock_ensure_dir, mock_config_path):
    # Setup
    test_config = {"theme": "light", "model": "gpt-4"}

    # Action
    storage.save_config(test_config)

    # Assertions
    mock_ensure_dir.assert_called_once()
    expected_json = json.dumps(test_config, indent=2)
    mock_config_path.write_text.assert_called_once_with(expected_json)


@patch("storage.CONFIG_PATH")
@patch("storage.ensure_dir")
def test_save_config_empty(mock_ensure_dir, mock_config_path):
    # Setup
    test_config = {}

    # Action
    storage.save_config(test_config)

    # Assertions
    mock_ensure_dir.assert_called_once()
    expected_json = json.dumps(test_config, indent=2)
    mock_config_path.write_text.assert_called_once_with(expected_json)
