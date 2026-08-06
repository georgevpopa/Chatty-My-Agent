import pytest
from llm import get_system_prompt
from storage import PERSONAS

def test_get_system_prompt_default():
    expected = PERSONAS["default"]
    assert get_system_prompt() == expected

def test_get_system_prompt_valid_persona():
    expected = PERSONAS["senior_dev"]
    assert get_system_prompt(persona="senior_dev") == expected

def test_get_system_prompt_invalid_persona():
    expected = PERSONAS["default"]
    assert get_system_prompt(persona="unknown_persona") == expected

def test_get_system_prompt_with_memory():
    memory = ["User likes Python", "User prefers dark mode"]
    expected_base = PERSONAS["default"]
    expected_memory_part = "\n\nThings you remember about the user:\n- User likes Python\n- User prefers dark mode"

    result = get_system_prompt(memory=memory)
    assert result == expected_base + expected_memory_part

def test_get_system_prompt_with_persona_and_memory():
    memory = ["User is building a web app"]
    expected_base = PERSONAS["eli5"]
    expected_memory_part = "\n\nThings you remember about the user:\n- User is building a web app"

    result = get_system_prompt(persona="eli5", memory=memory)
    assert result == expected_base + expected_memory_part
