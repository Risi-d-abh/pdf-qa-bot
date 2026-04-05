from __future__ import annotations

import fitz
from langchain_text_splitters import RecursiveCharacterTextSplitter


def extract_and_chunk_pdf(file_bytes: bytes) -> list[str]:
    if not file_bytes:
        raise ValueError("Empty PDF file.")

    try:
        document = fitz.open(stream=file_bytes, filetype="pdf")
    except Exception as exc:
        raise ValueError("Unreadable PDF file.") from exc

    try:
        page_texts: list[str] = []

        for page in document:
            text = page.get_text("text").strip()
            if text:
                page_texts.append(text)

        full_text = "\n\n".join(page_texts).strip()

        if not full_text:
            raise ValueError("No extractable text found in PDF.")

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", " ", ""],
        )

        chunks = [chunk.strip() for chunk in splitter.split_text(full_text) if chunk.strip()]

        if not chunks:
            raise ValueError("Failed to split PDF content into chunks.")

        return chunks
    finally:
        document.close()
