import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

# Import the module to be tested
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import rag

def test_index_file_not_found(tmp_path):
    """Test that FileNotFoundError is raised for a non-existent file."""
    non_existent_file = tmp_path / "does_not_exist.txt"
    with pytest.raises(FileNotFoundError, match="File not found"):
        rag.index_file(str(non_existent_file))

def test_index_file_unsupported_extension(tmp_path):
    """Test that ValueError is raised for an unsupported file extension."""
    unsupported_file = tmp_path / "test.unsupported"
    unsupported_file.write_text("Some content")
    with pytest.raises(ValueError, match="Unsupported file type"):
        rag.index_file(str(unsupported_file))

def test_index_file_empty(tmp_path):
    """Test that indexing an empty file returns 0 chunks."""
    empty_file = tmp_path / "empty.txt"
    empty_file.write_text("")
    assert rag.index_file(str(empty_file)) == 0

@patch('rag._get_model')
@patch('rag._get_collection')
def test_index_file_regular_text(mock_get_collection, mock_get_model, tmp_path):
    """Test indexing a regular text file."""
    # Setup mock model
    mock_model = MagicMock()
    # Let's say chunk_text makes 1 chunk for a short text
    # model.encode(chunk).tolist() is called
    mock_model.encode.return_value = MagicMock(tolist=MagicMock(return_value=[0.1, 0.2, 0.3]))
    mock_get_model.return_value = mock_model

    # Setup mock collection
    mock_collection = MagicMock()
    mock_get_collection.return_value = mock_collection

    # Create file
    text_file = tmp_path / "test.txt"
    text_file.write_text("This is some regular text content to be indexed.", encoding="utf-8")

    # Call function
    chunks_added = rag.index_file(str(text_file))

    # Assertions
    assert chunks_added > 0
    mock_get_model.assert_called_once()
    mock_get_collection.assert_called_once()
    mock_model.encode.assert_called()
    mock_collection.upsert.assert_called_once()

    # Check upsert args
    _, kwargs = mock_collection.upsert.call_args
    assert "ids" in kwargs
    assert "documents" in kwargs
    assert "embeddings" in kwargs
    assert "metadatas" in kwargs
    assert len(kwargs["ids"]) == chunks_added
    assert len(kwargs["documents"]) == chunks_added
    assert len(kwargs["embeddings"]) == chunks_added
    assert len(kwargs["metadatas"]) == chunks_added

@patch('rag._read_pdf')
@patch('rag._get_model')
@patch('rag._get_collection')
def test_index_file_pdf(mock_get_collection, mock_get_model, mock_read_pdf, tmp_path):
    """Test indexing a PDF file."""
    # Setup mock read_pdf
    mock_read_pdf.return_value = "This is mock text extracted from a PDF."

    # Setup mock model
    mock_model = MagicMock()
    mock_model.encode.return_value = MagicMock(tolist=MagicMock(return_value=[0.4, 0.5, 0.6]))
    mock_get_model.return_value = mock_model

    # Setup mock collection
    mock_collection = MagicMock()
    mock_get_collection.return_value = mock_collection

    # Create file
    pdf_file = tmp_path / "test.pdf"
    pdf_file.write_text("fake pdf bytes")

    # Call function
    chunks_added = rag.index_file(str(pdf_file))

    # Assertions
    assert chunks_added > 0
    mock_read_pdf.assert_called_once_with(Path(pdf_file))
    mock_get_model.assert_called_once()
    mock_get_collection.assert_called_once()
    mock_model.encode.assert_called()
    mock_collection.upsert.assert_called_once()

    # Check upsert args
    _, kwargs = mock_collection.upsert.call_args
    assert "ids" in kwargs
    assert "documents" in kwargs
    assert "embeddings" in kwargs
    assert "metadatas" in kwargs
    assert len(kwargs["ids"]) == chunks_added
    assert len(kwargs["documents"]) == chunks_added
    assert len(kwargs["embeddings"]) == chunks_added
    assert len(kwargs["metadatas"]) == chunks_added
