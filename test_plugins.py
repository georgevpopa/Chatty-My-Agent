import unittest
import tempfile
import shutil
from pathlib import Path
import plugins

class TestPlugins(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.original_plugin_dir = plugins.PLUGIN_DIR
        plugins.PLUGIN_DIR = Path(self.test_dir)

    def tearDown(self):
        plugins.PLUGIN_DIR = self.original_plugin_dir
        shutil.rmtree(self.test_dir)

    def test_list_plugins_empty(self):
        """Test listing plugins when directory is empty"""
        result = plugins.list_plugins()
        self.assertEqual(result, [])

    def test_list_plugins_with_valid_plugin(self):
        """Test listing a valid plugin"""
        plugin_file = Path(self.test_dir) / "valid_plugin.py"
        plugin_file.write_text('''
name = "test_plugin"
description = "A test plugin"
def run(args, messages, get_response):
    return "success"
''')

        result = plugins.list_plugins()
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["name"], "test_plugin")
        self.assertEqual(result[0]["description"], "A test plugin")
        self.assertEqual(result[0]["path"], str(plugin_file))
        self.assertIsNotNone(result[0]["module"])
        self.assertTrue(hasattr(result[0]["module"], "run"))

    def test_list_plugins_with_missing_attributes(self):
        """Test listing a plugin that misses name and description"""
        plugin_file = Path(self.test_dir) / "missing_attr.py"
        plugin_file.write_text('''
def run(args, messages, get_response):
    return "success"
''')

        result = plugins.list_plugins()
        self.assertEqual(len(result), 1)
        # Should fallback to stem
        self.assertEqual(result[0]["name"], "missing_attr")
        self.assertEqual(result[0]["description"], "No description")
        self.assertEqual(result[0]["path"], str(plugin_file))
        self.assertIsNotNone(result[0]["module"])

    def test_list_plugins_with_invalid_python(self):
        """Test listing a plugin with invalid python code"""
        plugin_file = Path(self.test_dir) / "invalid.py"
        plugin_file.write_text('''
this is not valid python
''')

        result = plugins.list_plugins()
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["name"], "invalid")
        self.assertIn("Error:", result[0]["description"])
        self.assertEqual(result[0]["path"], str(plugin_file))
        self.assertIsNone(result[0]["module"])

if __name__ == '__main__':
    unittest.main()
