
from pathlib import Path
from pypdf import PdfReader


def extract_document(file_path: str) -> list[dict]:
    path = Path(file_path)

    if path.suffix.lower() == ".pdf":
        reader = PdfReader(file_path)
        pages = []

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text()

            if text:
                pages.append({
                    "page_number": page_number,
                    "text": text
                })

        return pages

    elif path.suffix.lower() == ".md":
        text = path.read_text(encoding="utf-8")

        return [{
            "page_number": 1,
            "text": text
        }]

    else:
        raise ValueError(
            f"Unsupported document format: {path.suffix}"
        )
