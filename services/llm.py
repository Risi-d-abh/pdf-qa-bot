from __future__ import annotations

from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash")


def generate_answer(question: str, context_chunks: list[str]) -> str:
    if not question or not question.strip():
        raise ValueError("Question is required.")

    context = "\n\n".join(chunk.strip() for chunk in context_chunks if chunk and chunk.strip()).strip()

    if not context:
        return "I could not find the answer in the provided document context."

    prompt = (
        "Answer the question using only the context below. "
        f"Context: {context} "
        f"Question: {question.strip()}"
    )

    response = llm.invoke(prompt)
    return response.content.strip()
