
import re

from services.s3_vector_service import search_chunks
from services.llm_service import generate_answer


def answer_question(document_id, question):

    retrieved_chunks = search_chunks(
        document_id=document_id,
        query=question,
        n_results=5
    )

    if not retrieved_chunks:
        return {
            "document_id": document_id,
            "question": question,
            "answer": "I couldn't find relevant information in this document.",
            "sources": []
        }

    context_parts = []
    source_lookup = {}

    for index, chunk in enumerate(retrieved_chunks, start=1):
        source_id = f"S{index}"

        context_parts.append(
            f"[{source_id}] Page {chunk['page']}:\n{chunk['text']}"
        )

        source_lookup[source_id] = {
            "source_id": source_id,
            "page": chunk["page"],
            "text": chunk["text"]
        }

    context = "\n\n".join(context_parts)

    result = generate_answer(
        question=question,
        context=context
    )

    answer = result.get("answer", "")

    if not isinstance(answer, str):
        answer = ""

    # Extract citations from the answer.
    answer_citations = set(
        re.findall(r"\[(S\d+)\]", answer)
    )

    # Accept only source IDs from the retrieved document chunks.
    accepted_sources = answer_citations.intersection(
        source_lookup.keys()
    )

    # Remove invalid citation markers.
    def validate_citation(match):
        source_id = match.group(1)

        if source_id in accepted_sources:
            return match.group(0)

        return ""

    answer = re.sub(
        r"\[(S\d+)\]",
        validate_citation,
        answer
    )

    sources = [
        source_lookup[source_id]
        for source_id in sorted(
            accepted_sources,
            key=lambda source_id: int(source_id[1:])
        )
    ]

    return {
        "document_id": document_id,
        "question": question,
        "answer": answer,
        "sources": sources
    }
