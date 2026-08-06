import unittest
from unittest.mock import patch
import voice

class TestVoice(unittest.TestCase):
    @patch('subprocess.run')
    def test_text_to_speech(self, mock_run):
        test_text = "Hello, world!"
        voice.text_to_speech(test_text)

        # Check that subprocess.run was called
        mock_run.assert_called_once()

        # Check the arguments
        args, kwargs = mock_run.call_args

        # We expect it to be a list
        self.assertIsInstance(args[0], list)

        # Verify shell=True is not in kwargs (or explicitly False, but since we removed it, it defaults to False/is absent)
        self.assertFalse(kwargs.get('shell', False))

        # Verify the list elements
        expected_cmd_list = [
            "powershell",
            "-Command",
            f"Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.Speak('Hello, world!')"
        ]
        self.assertEqual(args[0], expected_cmd_list)

    @patch('subprocess.run')
    def test_text_to_speech_escaping(self, mock_run):
        test_text = "Let's say \"hello\""
        voice.text_to_speech(test_text)

        # Check that subprocess.run was called
        mock_run.assert_called_once()

        # Check the arguments
        args, kwargs = mock_run.call_args

        # We expect it to be a list
        self.assertIsInstance(args[0], list)

        # Check escaping is applied
        expected_escaped = "Let''s say `\"hello`\""
        expected_cmd_list = [
            "powershell",
            "-Command",
            f"Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.Speak('{expected_escaped}')"
        ]
        self.assertEqual(args[0], expected_cmd_list)

if __name__ == '__main__':
    unittest.main()
