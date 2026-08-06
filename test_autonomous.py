import json
import pytest
from unittest.mock import patch, MagicMock

from autonomous import run_autonomous

class MockConsole:
    def __init__(self):
        self.prints = []

    def print(self, msg):
        self.prints.append(msg)

def make_get_response(responses):
    iterator = iter(responses)
    def get_response(history):
        return next(iterator)
    return get_response

def test_run_autonomous_done():
    console = MockConsole()
    get_response = make_get_response([
        json.dumps({"action": "done", "result": "Success!"})
    ])

    result = run_autonomous("Test goal", get_response, console, max_steps=5)

    assert result == "Success!"
    assert any("Done:" in msg and "Success!" in msg for msg in console.prints)

def test_run_autonomous_invalid_json():
    console = MockConsole()
    get_response = make_get_response([
        "This is not a JSON response"
    ])

    result = run_autonomous("Test goal", get_response, console, max_steps=5)

    assert result == "This is not a JSON response"
    assert any("Agent returned non-JSON, treating as done." in msg for msg in console.prints)

def test_run_autonomous_markdown_json():
    console = MockConsole()
    get_response = make_get_response([
        "```json\n" + json.dumps({"action": "done", "result": "Markdown success!"}) + "\n```"
    ])

    result = run_autonomous("Test goal", get_response, console, max_steps=5)

    assert result == "Markdown success!"

def test_run_autonomous_think():
    console = MockConsole()
    get_response = make_get_response([
        json.dumps({"action": "think", "thought": "I need to think."}),
        json.dumps({"action": "done", "result": "Done thinking."})
    ])

    result = run_autonomous("Test goal", get_response, console, max_steps=5)

    assert result == "Done thinking."
    assert any("💭 I need to think." in msg for msg in console.prints)

@patch("autonomous.read_file")
def test_run_autonomous_read(mock_read_file):
    mock_read_file.return_value = "File content here"
    console = MockConsole()

    get_response = make_get_response([
        json.dumps({"action": "read", "path": "test.txt"}),
        json.dumps({"action": "done", "result": "Read complete."})
    ])

    result = run_autonomous("Test goal", get_response, console, max_steps=5)

    assert result == "Read complete."
    mock_read_file.assert_called_once_with("test.txt")
    assert any("📖 Reading test.txt" in msg for msg in console.prints)

@patch("autonomous.run_command")
def test_run_autonomous_run(mock_run_command):
    mock_run_command.return_value = "Command output here"
    console = MockConsole()

    get_response = make_get_response([
        json.dumps({"action": "run", "cmd": "echo hello"}),
        json.dumps({"action": "done", "result": "Run complete."})
    ])

    result = run_autonomous("Test goal", get_response, console, max_steps=5)

    assert result == "Run complete."
    mock_run_command.assert_called_once_with("echo hello")
    assert any("$ echo hello" in msg for msg in console.prints)

@patch("autonomous.web_search")
def test_run_autonomous_search(mock_web_search):
    mock_web_search.return_value = "Search results here"
    console = MockConsole()

    get_response = make_get_response([
        json.dumps({"action": "search", "query": "pytest"}),
        json.dumps({"action": "done", "result": "Search complete."})
    ])

    result = run_autonomous("Test goal", get_response, console, max_steps=5)

    assert result == "Search complete."
    mock_web_search.assert_called_once_with("pytest")
    assert any("🔍 Searching: pytest" in msg for msg in console.prints)

@patch("autonomous.Path")
def test_run_autonomous_write(mock_path_class):
    mock_path_instance = MagicMock()
    mock_path_class.return_value = mock_path_instance

    console = MockConsole()

    get_response = make_get_response([
        json.dumps({"action": "write", "path": "out.txt", "content": "hello world"}),
        json.dumps({"action": "done", "result": "Write complete."})
    ])

    result = run_autonomous("Test goal", get_response, console, max_steps=5)

    assert result == "Write complete."
    mock_path_class.assert_called_with("out.txt")
    mock_path_instance.parent.mkdir.assert_called_once_with(parents=True, exist_ok=True)
    mock_path_instance.write_text.assert_called_once_with("hello world", encoding="utf-8")
    assert any("📝 Wrote out.txt" in msg for msg in console.prints)

def test_run_autonomous_unknown_action():
    console = MockConsole()
    get_response = make_get_response([
        json.dumps({"action": "dance"}),
        json.dumps({"action": "done", "result": "Unknown handled."})
    ])

    result = run_autonomous("Test goal", get_response, console, max_steps=5)

    assert result == "Unknown handled."

def test_run_autonomous_max_steps():
    console = MockConsole()
    # Provide enough responses for max_steps
    get_response = make_get_response([
        json.dumps({"action": "think", "thought": "Thinking..."}) for _ in range(3)
    ])

    result = run_autonomous("Test goal", get_response, console, max_steps=3)

    assert result == "Reached maximum steps. Here's what was accomplished so far."
