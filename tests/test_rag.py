import pytest
from unittest.mock import patch, MagicMock
import rag

@patch('rag._get_collection')
@patch('rag._get_model')
def test_search_empty_collection(mock_get_model, mock_get_collection):
    mock_collection = MagicMock()
    mock_collection.count.return_value = 0
    mock_get_collection.return_value = mock_collection

    result = rag.search("test query")

    assert result == []
    mock_get_model.assert_called_once()
    mock_get_collection.assert_called_once()

@patch('rag._get_collection')
@patch('rag._get_model')
def test_search_with_results(mock_get_model, mock_get_collection):
    mock_model = MagicMock()
    mock_model.encode.return_value.tolist.return_value = [0.1, 0.2]
    mock_get_model.return_value = mock_model

    mock_collection = MagicMock()
    mock_collection.count.return_value = 1
    mock_collection.query.return_value = {
        "documents": [["doc1", "doc2"]],
        "metadatas": [[
            {"source": "/path/file1.txt", "filename": "file1.txt"},
            {"source": "/path/file2.txt", "filename": "file2.txt"}
        ]],
        "distances": [[0.5, 0.8]]
    }
    mock_get_collection.return_value = mock_collection

    result = rag.search("test query")

    assert len(result) == 2
    assert result[0] == {
        "content": "doc1",
        "source": "/path/file1.txt",
        "filename": "file1.txt",
        "distance": 0.5
    }
    assert result[1] == {
        "content": "doc2",
        "source": "/path/file2.txt",
        "filename": "file2.txt",
        "distance": 0.8
    }
    mock_collection.query.assert_called_once_with(query_embeddings=[[0.1, 0.2]], n_results=5)

@patch('rag._get_collection')
@patch('rag._get_model')
def test_search_no_distances(mock_get_model, mock_get_collection):
    mock_model = MagicMock()
    mock_model.encode.return_value.tolist.return_value = [0.1, 0.2]
    mock_get_model.return_value = mock_model

    mock_collection = MagicMock()
    mock_collection.count.return_value = 1
    mock_collection.query.return_value = {
        "documents": [["doc1"]],
        "metadatas": [[
            {"source": "/path/file1.txt", "filename": "file1.txt"}
        ]]
    }
    mock_get_collection.return_value = mock_collection

    result = rag.search("test query")

    assert len(result) == 1
    assert result[0] == {
        "content": "doc1",
        "source": "/path/file1.txt",
        "filename": "file1.txt",
        "distance": None
    }
    mock_collection.query.assert_called_once_with(query_embeddings=[[0.1, 0.2]], n_results=5)
