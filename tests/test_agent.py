import pytest
from unittest.mock import MagicMock
import agent

@pytest.fixture(autouse=True)
def reset_globals():
    """Reset global variables in agent module before each test."""
    original_pinned = agent.pinned_context.copy() if hasattr(agent, 'pinned_context') else []
    original_mode = getattr(agent, 'knowledge_mode', "general")
    original_streaming = getattr(agent, 'streaming', False)
    original_token_estimate = getattr(agent, 'token_estimate', 0)

    agent.pinned_context = []
    agent.knowledge_mode = "general"
    agent.streaming = False
    agent.token_estimate = 0

    yield

    agent.pinned_context = original_pinned
    agent.knowledge_mode = original_mode
    agent.streaming = original_streaming
    agent.token_estimate = original_token_estimate


def test_ask_ai_base_case(mocker):
    """Test ask_ai without pinned context, RAG, or streaming."""
    mock_get_response = mocker.patch("agent.get_response", return_value="Mocked response")
    mock_console = mocker.patch("agent.console")
    mock_markdown = mocker.patch("agent.Markdown")

    messages = [{"role": "user", "content": "Hello"}]

    response = agent.ask_ai(messages)

    assert response == "Mocked response"
    mock_get_response.assert_called_once_with(messages)
    assert agent.token_estimate > 0  # Tokens should be estimated


def test_ask_ai_with_pinned_context(mocker):
    """Test ask_ai with pinned context files."""
    agent.pinned_context = ["file1.txt", "file2.txt"]

    def mock_read_file(path):
        return f"Content of {path}"

    mocker.patch("agent.read_file", side_effect=mock_read_file)
    mock_get_response = mocker.patch("agent.get_response", return_value="Response")
    mocker.patch("agent.console")
    mocker.patch("agent.Markdown")

    messages = [{"role": "user", "content": "Question"}]
    agent.ask_ai(messages)

    # Check that augmented messages are passed
    called_messages = mock_get_response.call_args[0][0]
    assert len(called_messages) == 2
    assert "Context files:\n" in called_messages[0]["content"]
    assert "Content of file1.txt" in called_messages[0]["content"]
    assert "Content of file2.txt" in called_messages[0]["content"]
    assert called_messages[1] == messages[0]


def test_ask_ai_with_rag_local(mocker):
    """Test ask_ai with local RAG knowledge mode."""
    agent.knowledge_mode = "local"

    mocker.patch("agent.get_context_for_query", return_value="RAG context data")
    mock_get_response = mocker.patch("agent.get_response", return_value="Response")
    mocker.patch("agent.console")
    mocker.patch("agent.Markdown")

    messages = [{"role": "user", "content": "RAG Query"}]
    agent.ask_ai(messages)

    called_messages = mock_get_response.call_args[0][0]
    assert len(called_messages) == 2
    assert "Local Knowledge - answer based on this data" in called_messages[0]["content"]
    assert "do NOT use general knowledge" in called_messages[0]["content"]
    assert "RAG context data" in called_messages[0]["content"]
    assert called_messages[1] == messages[0]


def test_ask_ai_with_rag_hybrid(mocker):
    """Test ask_ai with hybrid RAG knowledge mode."""
    agent.knowledge_mode = "hybrid"

    mocker.patch("agent.get_context_for_query", return_value="RAG context data")
    mock_get_response = mocker.patch("agent.get_response", return_value="Response")
    mocker.patch("agent.console")
    mocker.patch("agent.Markdown")

    messages = [{"role": "user", "content": "RAG Query"}]
    agent.ask_ai(messages)

    called_messages = mock_get_response.call_args[0][0]
    assert len(called_messages) == 2
    assert "Local Knowledge - answer based on this data" in called_messages[0]["content"]
    assert "do NOT use general knowledge" not in called_messages[0]["content"]
    assert "RAG context data" in called_messages[0]["content"]
    assert called_messages[1] == messages[0]


def test_ask_ai_rag_empty_or_non_user_message(mocker):
    """Test ask_ai with RAG when the last message is not from 'user' or messages is empty."""
    agent.knowledge_mode = "local"
    mock_get_context = mocker.patch("agent.get_context_for_query")
    mock_get_response = mocker.patch("agent.get_response", return_value="Response")
    mocker.patch("agent.console")
    mocker.patch("agent.Markdown")

    # Non-user last message
    messages = [{"role": "assistant", "content": "I am an AI."}]
    agent.ask_ai(messages)

    # get_context_for_query should not be called
    mock_get_context.assert_not_called()
    called_messages = mock_get_response.call_args[0][0]
    assert len(called_messages) == 1
    assert called_messages == messages


def test_ask_ai_rag_no_context_found(mocker):
    """Test ask_ai when RAG finds no context."""
    agent.knowledge_mode = "local"
    mocker.patch("agent.get_context_for_query", return_value="")
    mock_get_response = mocker.patch("agent.get_response", return_value="Response")
    mocker.patch("agent.console")
    mocker.patch("agent.Markdown")

    messages = [{"role": "user", "content": "Hello"}]
    agent.ask_ai(messages)

    called_messages = mock_get_response.call_args[0][0]
    assert len(called_messages) == 1
    assert called_messages == messages


def test_ask_ai_pinned_and_rag(mocker):
    """Test ask_ai with both pinned context and RAG enabled."""
    agent.pinned_context = ["file.txt"]
    agent.knowledge_mode = "hybrid"

    mocker.patch("agent.read_file", return_value="Pinned File Content")
    mocker.patch("agent.get_context_for_query", return_value="RAG Content")
    mock_get_response = mocker.patch("agent.get_response", return_value="Response")
    mocker.patch("agent.console")
    mocker.patch("agent.Markdown")

    messages = [{"role": "user", "content": "Query"}]
    agent.ask_ai(messages)

    called_messages = mock_get_response.call_args[0][0]
    assert len(called_messages) == 3
    # First should be RAG context, because it prepends to augmented list
    assert "Local Knowledge" in called_messages[0]["content"]
    # Second should be Pinned context
    assert "Context files" in called_messages[1]["content"]
    # Third is original message
    assert called_messages[2]["content"] == "Query"


def test_ask_ai_streaming(mocker):
    """Test ask_ai with streaming enabled."""
    agent.streaming = True

    mock_get_response_stream = mocker.patch("agent.get_response_stream", return_value="Streamed response")
    mock_console = mocker.patch("agent.console")

    messages = [{"role": "user", "content": "Hello stream"}]
    response = agent.ask_ai(messages)

    assert response == "Streamed response"
    mock_get_response_stream.assert_called_once_with(messages)
    assert mock_console.print.called
