import pytest
from unittest.mock import patch, MagicMock
from tools import web_search

@patch("duckduckgo_search.DDGS")
def test_web_search_success(mock_ddgs_class):
    # Setup mock
    mock_ddgs = MagicMock()
    mock_ddgs_class.return_value.__enter__.return_value = mock_ddgs
    mock_ddgs.text.return_value = [
        {"title": "Test Title 1", "href": "http://test1.com", "body": "Test body 1."},
        {"title": "Test Title 2", "href": "http://test2.com", "body": "Test body 2."}
    ]

    result = web_search("test query")

    assert "Test Title 1" in result
    assert "http://test1.com" in result
    assert "Test body 1." in result
    assert "Test Title 2" in result
    mock_ddgs.text.assert_called_once_with("test query", max_results=5)

@patch("duckduckgo_search.DDGS")
def test_web_search_no_results(mock_ddgs_class):
    mock_ddgs = MagicMock()
    mock_ddgs_class.return_value.__enter__.return_value = mock_ddgs
    mock_ddgs.text.return_value = []

    result = web_search("no results query")

    assert result == "No results found."

@patch("duckduckgo_search.DDGS")
def test_web_search_error(mock_ddgs_class):
    mock_ddgs = MagicMock()
    mock_ddgs_class.return_value.__enter__.return_value = mock_ddgs
    mock_ddgs.text.side_effect = Exception("API rate limit")

    result = web_search("error query")

    assert result == "Search error: API rate limit"
