
import pytest

from app.ingestion.text_splitter import split_text


# A simple tokenizer for testing the chunking logic.
class FakeTokenizer:

    def encode(self, text, add_special_tokens=False):
        return text.split()

    def decode(self, tokens, clean_up_tokenization_spaces=True):
        return " ".join(tokens)


@pytest.fixture
def tokenizer():
    return FakeTokenizer()


def test_split_text_creates_correct_number_of_chunks(tokenizer):
    text = " ".join(f"word{i}" for i in range(1000))

    chunks = split_text(text, tokenizer)

    assert len(chunks) == 7


def test_split_text_respects_chunk_size(tokenizer):
    text = " ".join(f"word{i}" for i in range(1000))

    chunks = split_text(text, tokenizer)

    assert all(
        len(tokenizer.encode(chunk)) <= 180
        for chunk in chunks
    )


def test_split_text_preserves_overlap(tokenizer):
    text = " ".join(f"word{i}" for i in range(1000))

    chunks = split_text(text, tokenizer)

    first_chunk_tokens = tokenizer.encode(chunks[0])
    second_chunk_tokens = tokenizer.encode(chunks[1])

    assert first_chunk_tokens[-30:] == second_chunk_tokens[:30]


def test_split_text_rejects_invalid_chunk_size(tokenizer):
    with pytest.raises(ValueError):
        split_text("Some sample text", tokenizer, chunk_size=0)


def test_split_text_rejects_invalid_overlap(tokenizer):
    with pytest.raises(ValueError):
        split_text("Some sample text", tokenizer, chunk_size=100, overlap=100)


def test_split_text_handles_empty_text(tokenizer):
    chunks = split_text("", tokenizer)

    assert chunks == []
