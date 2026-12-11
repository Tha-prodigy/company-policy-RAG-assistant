
def generate_embeddings(chunks: list[str], model) -> list:

    embeddings = model.encode(
        chunks,
        convert_to_numpy=True,
        show_progress_bar=True
    )

    return embeddings
