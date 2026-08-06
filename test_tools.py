import unittest
from unittest.mock import patch
import subprocess
from tools import run_command

class TestRunCommand(unittest.TestCase):

    @patch('tools.subprocess.run')
    def test_run_command_success_with_output(self, mock_run):
        # Setup mock to return standard output and standard error
        mock_run.return_value.stdout = "hello\n"
        mock_run.return_value.stderr = "world"

        result = run_command("echo hello")

        # Verify the command is called with the expected arguments
        mock_run.assert_called_once_with("echo hello", shell=True, capture_output=True, text=True, timeout=30)

        # Verify the output is combined and stripped
        self.assertEqual(result, "hello\nworld")

    @patch('tools.subprocess.run')
    def test_run_command_empty_output(self, mock_run):
        # Setup mock to return empty output
        mock_run.return_value.stdout = "   "
        mock_run.return_value.stderr = "\n"

        result = run_command("empty_command")

        # Verify the default fallback message is returned when output is effectively empty
        self.assertEqual(result, "(no output)")

    @patch('tools.subprocess.run')
    def test_run_command_timeout(self, mock_run):
        # Setup mock to raise TimeoutExpired
        mock_run.side_effect = subprocess.TimeoutExpired(cmd="sleep 100", timeout=30)

        result = run_command("sleep 100")

        # Verify timeout error message
        self.assertEqual(result, "Command timed out (30s limit)")

if __name__ == '__main__':
    unittest.main()
