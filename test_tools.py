import unittest
from unittest.mock import patch, MagicMock
import io
import urllib.error

import tools


class TestFetchUrl(unittest.TestCase):
    @patch('urllib.request.urlopen')
    def test_fetch_url_success(self, mock_urlopen):
        # Create a mock response with a read method that returns bytes
        mock_response = MagicMock()
        mock_response.read.return_value = b"Hello, world!"
        # urlopen is a context manager
        mock_urlopen.return_value.__enter__.return_value = mock_response

        url = "http://example.com"
        result = tools.fetch_url(url)

        self.assertEqual(result, "Hello, world!")
        # Ensure urlopen was called
        mock_urlopen.assert_called_once()
        req = mock_urlopen.call_args[0][0]
        self.assertEqual(req.full_url, url)
        self.assertEqual(req.headers.get("User-agent"), "Chatty-Agent/1.0")

    @patch('urllib.request.urlopen')
    def test_fetch_url_truncation(self, mock_urlopen):
        long_content = b"a" * 6000
        mock_response = MagicMock()
        mock_response.read.return_value = long_content
        mock_urlopen.return_value.__enter__.return_value = mock_response

        url = "http://example.com"
        result = tools.fetch_url(url)

        self.assertEqual(len(result), 5000)
        self.assertEqual(result, "a" * 5000)

    @patch('urllib.request.urlopen')
    def test_fetch_url_error(self, mock_urlopen):
        mock_urlopen.side_effect = urllib.error.URLError("Failed to connect")

        url = "http://example.com"
        result = tools.fetch_url(url)

        self.assertTrue(result.startswith("Error fetching URL: "))
        self.assertIn("Failed to connect", result)

    @patch('urllib.request.urlopen')
    def test_fetch_url_decode_error(self, mock_urlopen):
        # Invalid utf-8 sequence
        mock_response = MagicMock()
        mock_response.read.return_value = b"\xff\xfe"
        mock_urlopen.return_value.__enter__.return_value = mock_response

        url = "http://example.com"
        result = tools.fetch_url(url)

        # Ensure we didn't crash and instead replaced the invalid characters
        self.assertEqual(result, "\ufffd\ufffd")

if __name__ == '__main__':
    unittest.main()
