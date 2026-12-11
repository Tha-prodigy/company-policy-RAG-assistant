
from pathlib import Path
from sentence_transformers import SentenceTransformer

from app.ingestion.document_loader import extract_document
from app.ingestion.text_splitter import split_pages

model = SentenceTransformer("all-MiniLM-L6-v2")


def ingest_documents(directory_path: str) -> list[dict]:
    directory = Path(directory_path)

    # check if path exists
    if not directory.is_dir():
        raise ValueError(f"Directory does not exist: {directory_path}")

    # collect list of markdown file paths
    document_paths = sorted(directory.glob("*.md"))

    if not document_paths:
        raise ValueError("No Markdown documents found.")

    all_chunks = []

    for document_path in document_paths:
        pages = extract_document(str(document_path))

        chunks = split_pages(
            pages,
            model.tokenizer,
            chunk_size=180,
            overlap=30
        )

        for chunk in chunks:
            chunk["source"] = document_path.name

        all_chunks.extend(chunks)

    return all_chunks
