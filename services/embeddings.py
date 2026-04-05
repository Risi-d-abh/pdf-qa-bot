from __future__ import annotations

from typing import Dict

import os
from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

session_vectorstores: Dict[str, FAISS] = {}

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
)


def _get_embeddings() -> GoogleGenerativeAIEmbeddings:
    return embeddings


def store_session_index(session_id: str, chunks: list[str]) -> int:
    if not session_id:
        raise ValueError("Session ID is required.")

    valid_chunks = [chunk.strip() for chunk in chunks if chunk and chunk.strip()]
    if not valid_chunks:
        raise ValueError("No valid chunks provided for indexing.")

    embeddings = _get_embeddings()
    vectorstore = FAISS.from_texts(valid_chunks, embedding=embeddings)
    session_vectorstores[session_id] = vectorstore
    return len(valid_chunks)


def search_similar_chunks(session_id: str, query: str, top_k: int = 3) -> list[str]:
    if not session_id:
        raise ValueError("Session ID is required.")

    if session_id not in session_vectorstores:
        raise ValueError("Session index not found.")

    if not query or not query.strip():
        raise ValueError("Query is required.")

    vectorstore = session_vectorstores[session_id]
    documents = vectorstore.similarity_search(query.strip(), k=top_k)
    return [document.page_content for document in documents if document.page_content]
