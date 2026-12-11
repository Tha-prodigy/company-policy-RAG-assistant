
def build_token_stream(pages: list[dict], tokenizer):
    all_tokens = []
    token_pages = []

    for page in pages:
        tokens = tokenizer.encode(
            page["text"] + '\n',
            add_special_tokens=False
        )

        all_tokens.extend(tokens)

        token_pages.extend(
            [page["page_number"]] * len(tokens)
        )

    return all_tokens, token_pages



def split_pages(
    pages: list[dict],
    tokenizer,
    chunk_size: int = 180,
    overlap: int = 30
) -> list[dict]:

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Overlap must be non-negative and smaller than chunk size."
        )

    all_tokens, token_pages = build_token_stream(pages, tokenizer)

    chunks = []
    start = 0

    while start < len(all_tokens):
        end = min(start + chunk_size, len(all_tokens))

        chunk_tokens = all_tokens[start:end]

        chunk_text = tokenizer.decode(
            chunk_tokens,
            clean_up_tokenization_spaces=False
        )

        while (
            len(tokenizer.encode(chunk_text, add_special_tokens=False))
            > chunk_size
        ):
            end -= 1
            chunk_tokens = all_tokens[start:end]
            chunk_text = tokenizer.decode(
                chunk_tokens,
                clean_up_tokenization_spaces=False
            )

        chunk_pages = sorted(set(token_pages[start:end]))

        chunks.append({
            "text": chunk_text,
            "pages": chunk_pages
        })

        if end >= len(all_tokens):
            break

        start = end - overlap

    return chunks
