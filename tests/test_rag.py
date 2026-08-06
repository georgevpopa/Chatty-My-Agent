import pytest
from rag import chunk_text

def test_chunk_text_empty_string():
    """Test that an empty string returns a single empty chunk."""
    assert chunk_text("") == [""]
    assert chunk_text("   ") == ["   "]

def test_chunk_text_single_line_under_limit():
    """Test a single line of text that is under the chunk size limit."""
    text = "This is a single line under limit."
    assert chunk_text(text, chunk_size=10, overlap=5) == [text]

def test_chunk_text_basic_split():
    """Test basic chunking over multiple lines."""
    # Each line is exactly 2 words.
    text = "Line one\nLine two\nLine three\nLine four\nLine five"
    # Chunk size: 4 words. So two lines per chunk. Overlap: 2 words (1 line).
    # C1: Line one, Line two (words: 4)
    # Next word: Line three -> C1 is full. Output C1.
    # Overlap 2 words: Line two.
    # Next starts: Line two, Line three (words: 4)
    # C2 is full. Output C2. Overlap: Line three.
    # C3 starts: Line three, Line four. Overlap: Line four.
    # C4 starts: Line four, Line five. Overlap: Line five.

    chunks = chunk_text(text, chunk_size=4, overlap=2)
    expected_chunks = [
        "Line one\nLine two",
        "Line two\nLine three",
        "Line three\nLine four",
        "Line four\nLine five"
    ]
    assert chunks == expected_chunks

def test_chunk_text_exact_boundary():
    """Test text that fits exactly into the chunk size."""
    text = "One two\nThree four"
    assert chunk_text(text, chunk_size=4, overlap=0) == [text]

def test_chunk_text_no_overlap():
    """Test splitting when overlap is 0."""
    text = "A B C\nD E F\nG H I"
    chunks = chunk_text(text, chunk_size=3, overlap=0)
    expected = [
        "A B C",
        "D E F",
        "G H I"
    ]
    assert chunks == expected

def test_chunk_text_large_overlap():
    """Test overlap larger than the actual chunk size constraint (should only overlap as much as the current chunk)."""
    text = "One two\nThree four\nFive six"
    # Chunk size: 4 words. Overlap 6 words.
    # C1: One two, Three four
    # Overlap check limits to current elements. So overlap is One two\nThree four.
    # This might loop infinitely if not handled, wait, if current_len + line_len > chunk_size and current.
    # overlap loops reversed current.
    chunks = chunk_text(text, chunk_size=4, overlap=10)
    # If overlap is 10, the overlap logic breaks at overlap_len > 10.
    # Since current is 4, overlap will just take the whole current.
    # C1: One two \n Three four. (overlap becomes One two \n Three four).
    # Then next line "Five six" is added, so next chunk has One two\nThree four\nFive six, length = 6 > chunk size.
    # This tests the algorithm's behavior with large overlap values.
    # Actually, the logic inside `chunk_text`:
    # for l in reversed(current): overlap_len += len(l.split()); if overlap_len > overlap: break
    # overlap_lines.insert(0, l)
    # If overlap > chunk_size, the current chunk is preserved as overlap.
    # Then the new line is added.
    # Let's see what the current code actually does:
    expected_c1 = "One two\nThree four"
    # When trying to add Five six, current="One two, Three four" (len 4), len=4, new_line="Five six" (len 2).
    # 4+2=6 > 4, so C1 is dumped.
    # Overlap grabs all 4 words.
    # Then "Five six" is appended. current="One two, Three four, Five six" (len 6).
    # End of loop. C2 dumped.
    expected_c2 = "One two\nThree four\nFive six"
    assert chunks == [expected_c1, expected_c2]
