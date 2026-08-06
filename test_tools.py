import unittest
from unittest.mock import patch, MagicMock
import subprocess
from tools import run_command

class TestTools(unittest.TestCase):

    @patch('subprocess.run')
    def test_run_command_success(self, mock_run):
        mock_result = MagicMock()
        mock_result.stdout = "hello\n"
        mock_result.stderr = ""
        mock_run.return_value = mock_result

        result = run_command("echo hello")
        self.assertEqual(result, "hello")

    @patch('subprocess.run')
    def test_run_command_no_output(self, mock_run):
        mock_result = MagicMock()
        mock_result.stdout = ""
        mock_result.stderr = ""
        mock_run.return_value = mock_result

        result = run_command("dummy")
        self.assertEqual(result, "(no output)")

    @patch('subprocess.run')
    def test_run_command_timeout(self, mock_run):
        mock_run.side_effect = subprocess.TimeoutExpired(cmd="dummy", timeout=30)

        result = run_command("dummy")
        self.assertEqual(result, "Command timed out (30s limit)")

    @patch('subprocess.run')
    def test_run_command_generic_exception(self, mock_run):
        mock_run.side_effect = Exception("Some generic error")

        result = run_command("dummy")
        self.assertEqual(result, "Error: Some generic error")

if __name__ == '__main__':
    unittest.main()
