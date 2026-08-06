import unittest
from unittest.mock import patch
import json

import storage

class TestStorage(unittest.TestCase):
    @patch('storage.ensure_dir')
    @patch('storage.CONFIG_PATH')
    def test_load_config_exists(self, mock_config_path, mock_ensure_dir):
        mock_config_path.exists.return_value = True
        test_config = {"model": "test_model", "theme": "test_theme"}
        mock_config_path.read_text.return_value = json.dumps(test_config)

        result = storage.load_config()

        mock_ensure_dir.assert_called_once()
        mock_config_path.exists.assert_called_once()
        mock_config_path.read_text.assert_called_once()
        self.assertEqual(result, test_config)

    @patch('storage.ensure_dir')
    @patch('storage.CONFIG_PATH')
    def test_load_config_not_exists(self, mock_config_path, mock_ensure_dir):
        mock_config_path.exists.return_value = False

        result = storage.load_config()

        mock_ensure_dir.assert_called_once()
        mock_config_path.exists.assert_called_once()
        mock_config_path.read_text.assert_not_called()
        self.assertEqual(result, storage.DEFAULT_CONFIG)
        self.assertIsNot(result, storage.DEFAULT_CONFIG)

if __name__ == '__main__':
    unittest.main()
