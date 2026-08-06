import pytest
from unittest.mock import patch
from web_ui import app, messages
import web_ui

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

@pytest.fixture(autouse=True)
def clear_messages():
    # Clear the global messages list before each test
    messages.clear()
    web_ui.knowledge_mode = "general"
    yield

def test_chat_endpoint_basic(client):
    with patch("web_ui.call_model") as mock_call_model:
        mock_call_model.return_value = "Hello, world!"
        response = client.post("/chat", json={"message": "Hi"})

        assert response.status_code == 200
        assert response.json == {"response": "Hello, world!"}

        assert len(messages) == 2
        assert messages[0] == {"role": "user", "content": "Hi"}
        assert messages[1] == {"role": "assistant", "content": "Hello, world!"}
        mock_call_model.assert_called_once()

def test_chat_endpoint_clear(client):
    messages.append({"role": "user", "content": "test"})
    response = client.post("/chat", json={"message": "/clear"})

    assert response.status_code == 200
    assert response.json == {"response": "Conversation cleared."}
    assert len(messages) == 0

def test_chat_index_list(client):
    with patch("web_ui.list_indexed") as mock_list_indexed:
        mock_list_indexed.return_value = {"count": 10, "sources": ["file1.txt", "file2.txt"]}
        response = client.post("/chat", json={"message": "/index list"})

        assert response.status_code == 200
        assert response.json == {"response": "Indexed: 10 chunks from 2 files"}
        mock_list_indexed.assert_called_once()

def test_chat_index_clear(client):
    with patch("web_ui.clear_index") as mock_clear_index:
        response = client.post("/chat", json={"message": "/index clear"})

        assert response.status_code == 200
        assert response.json == {"response": "Index cleared."}
        mock_clear_index.assert_called_once()

def test_chat_index_dir(client):
    with patch("web_ui.Path.is_dir", return_value=True), \
         patch("web_ui.index_folder") as mock_index_folder:
        mock_index_folder.return_value = {"files": 5, "chunks": 25}
        response = client.post("/chat", json={"message": "/index my_folder"})

        assert response.status_code == 200
        assert response.json == {"response": "Indexed 5 files (25 chunks)"}
        mock_index_folder.assert_called_once_with("my_folder")

def test_chat_index_file(client):
    with patch("web_ui.Path.is_dir", return_value=False), \
         patch("web_ui.Path.is_file", return_value=True), \
         patch("web_ui.index_file") as mock_index_file, \
         patch("web_ui.Path.name", "my_file.txt"):
        mock_index_file.return_value = 5
        response = client.post("/chat", json={"message": "/index my_file.txt"})

        assert response.status_code == 200
        assert response.json == {"response": "Indexed my_file.txt (5 chunks)"}
        mock_index_file.assert_called_once_with("my_file.txt")

def test_chat_index_not_found(client):
    with patch("web_ui.Path.is_dir", return_value=False), \
         patch("web_ui.Path.is_file", return_value=False):
        response = client.post("/chat", json={"message": "/index unknown_path"})

        assert response.status_code == 200
        assert response.json == {"response": "Path not found: unknown_path"}

def test_chat_search_command(client):
    with patch("web_ui.web_search") as mock_web_search, \
         patch("web_ui.call_model") as mock_call_model:
        mock_web_search.return_value = "Search result details"
        mock_call_model.return_value = "Summary of results"

        response = client.post("/chat", json={"message": "/search python"})

        assert response.status_code == 200
        assert response.json == {"response": "Summary of results"}
        mock_web_search.assert_called_once_with("python")
        assert len(messages) == 2
        assert "Search results for 'python'" in messages[0]["content"]

def test_chat_read_command(client):
    with patch("web_ui.read_file") as mock_read_file, \
         patch("web_ui.call_model") as mock_call_model:
        mock_read_file.return_value = "File contents here"
        mock_call_model.return_value = "File analysis"

        response = client.post("/chat", json={"message": "/read myfile.txt"})

        assert response.status_code == 200
        assert response.json == {"response": "File analysis"}
        mock_read_file.assert_called_once_with("myfile.txt")
        assert len(messages) == 2
        assert "File `myfile.txt`:" in messages[0]["content"]

def test_chat_run_command(client):
    with patch("web_ui.run_command") as mock_run_command, \
         patch("web_ui.call_model") as mock_call_model:
        mock_run_command.return_value = "Command output"
        mock_call_model.return_value = "Command analysis"

        response = client.post("/chat", json={"message": "/run ls -la"})

        assert response.status_code == 200
        assert response.json == {"response": "Command analysis"}
        mock_run_command.assert_called_once_with("ls -la")
        assert len(messages) == 2
        assert "Command `ls -la` output:" in messages[0]["content"]

def test_chat_rag_context_local_mode(client):
    web_ui.knowledge_mode = "local"
    with patch("web_ui.get_context_for_query") as mock_get_context, \
         patch("web_ui.call_model") as mock_call_model:
        mock_get_context.return_value = "Retrieved document text"
        mock_call_model.return_value = "RAG Answer"

        response = client.post("/chat", json={"message": "What is X?"})

        assert response.status_code == 200
        mock_get_context.assert_called_once_with("What is X?")

        # Check that the call_model received the augmented context
        called_args = mock_call_model.call_args[0][1]
        assert called_args[0]["role"] == "user"
        assert "[Local Knowledge - answer ONLY from this data]:" in called_args[0]["content"]
        assert "Retrieved document text" in called_args[0]["content"]

def test_chat_rag_context_hybrid_mode(client):
    web_ui.knowledge_mode = "hybrid"
    with patch("web_ui.get_context_for_query") as mock_get_context, \
         patch("web_ui.call_model") as mock_call_model:
        mock_get_context.return_value = "Retrieved document text"
        mock_call_model.return_value = "RAG Answer"

        response = client.post("/chat", json={"message": "What is X?"})

        assert response.status_code == 200

        called_args = mock_call_model.call_args[0][1]
        assert "[Local Knowledge]:" in called_args[0]["content"]
        assert "answer ONLY from this data" not in called_args[0]["content"]

def test_chat_model_fallback(client):
    with patch("web_ui.call_model") as mock_call_model:
        # First call fails, second succeeds
        mock_call_model.side_effect = [Exception("Primary Failed"), "Fallback Answer"]

        response = client.post("/chat", json={"message": "Hello"})

        assert response.status_code == 200
        assert response.json == {"response": "Fallback Answer"}
        assert mock_call_model.call_count == 2
        # Verify fallback model was called
        assert mock_call_model.call_args_list[0][0][0] == web_ui.current_model
        assert mock_call_model.call_args_list[1][0][0] == web_ui.fallback_model

def test_chat_model_total_failure(client):
    with patch("web_ui.call_model") as mock_call_model:
        # Both calls fail
        mock_call_model.side_effect = [Exception("Primary Failed"), Exception("Fallback Failed")]

        response = client.post("/chat", json={"message": "Hello"})

        assert response.status_code == 200
        assert "Both providers failed" in response.json["response"]
        assert mock_call_model.call_count == 2
