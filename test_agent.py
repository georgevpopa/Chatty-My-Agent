import pytest
from agent import estimate_tokens

def test_estimate_tokens():
    # Empty string
    assert estimate_tokens("") == 0

    # String length < 4
    assert estimate_tokens("a") == 0
    assert estimate_tokens("abc") == 0

    # String length exact multiple of 4
    assert estimate_tokens("abcd") == 1
    assert estimate_tokens("abcdefgh") == 2

    # String length not exact multiple of 4
    assert estimate_tokens("abcde") == 1
    assert estimate_tokens("abcdefghi") == 2

    # Very long string
    long_string = "a" * 400
    assert estimate_tokens(long_string) == 100

    # Very long string not exact multiple
    long_string_2 = "a" * 403
    assert estimate_tokens(long_string_2) == 100
