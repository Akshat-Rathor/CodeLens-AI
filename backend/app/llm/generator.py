
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL_NAME = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)


def get_groq_client():
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing from .env")

    return Groq(api_key=api_key)


def generate_answer(
    query: str,
    retrieved_chunks: list[dict]
) -> dict:

    if not retrieved_chunks:
        return {
            "answer": "I couldn't find relevant code to answer this question.",
            "sources": []
        }

    client = get_groq_client()

    context_parts = []
    sources = []

    for chunk in retrieved_chunks:
        file_path = chunk["file_path"]
        start_line = chunk["start_line"]
        end_line = chunk["end_line"]

        context_parts.append(
            f"""
File: {file_path}
Lines: {start_line}-{end_line}

Code:
{chunk["content"]}
"""
        )

        sources.append({
            "file_path": file_path,
            "start_line": start_line,
            "end_line": end_line,
            "symbol_name": chunk.get("symbol_name")
        })

    context = "\n\n".join(context_parts)

    system_prompt = """
You are CodeLens AI, an expert codebase understanding assistant.

Answer questions using only the supplied code context.

Rules:
1. Never invent functions, classes, files, or behavior.
2. Explain the relevant code clearly.
3. If the context is insufficient, explicitly say so.
4. Reference files and line numbers when explaining code.
5. Distinguish confirmed facts from reasonable inferences.
6. Do not claim to have inspected code that was not provided.
"""

    user_prompt = f"""
User question:
{query}

Retrieved code context:
{context}

Provide a clear, technically accurate answer.
"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.2
    )

    answer = response.choices[0].message.content

    return {
        "answer": answer or "No answer was generated.",
        "sources": sources
    }
