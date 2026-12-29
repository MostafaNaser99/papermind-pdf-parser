import json
import math
import time
import boto3

from services.gemini_embedding_service import (
    generate_gemini_embedding,
    generate_gemini_embeddings
)


AWS_REGION = "eu-north-1"
S3_BUCKET = "papermind-pdf-storage-2026-bucket"

s3_client = boto3.client(
    "s3",
    region_name=AWS_REGION
)


def store_chunks(document_id, chunks):

    texts = [chunk["text"] for chunk in chunks]

    embeddings = generate_gemini_embeddings(texts)

    records = []

    for chunk, embedding in zip(chunks, embeddings):

        records.append({
            "text": chunk["text"],
            "page": chunk["page"],
            "embedding": embedding
        })

    s3_client.put_object(
        Bucket=S3_BUCKET,
        Key=f"vectors/{document_id}.json",
        Body=json.dumps(records),
        ContentType="application/json"
    )

    return len(records)


def cosine_similarity(vector_a, vector_b):

    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    magnitude_a = math.sqrt(sum(a * a for a in vector_a))
    magnitude_b = math.sqrt(sum(b * b for b in vector_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0

    return dot_product / (magnitude_a * magnitude_b)



def search_chunks(document_id, query, n_results=5):

    start_time = time.time()
    print("ASK: Starting vector search")

    response = s3_client.get_object(
        Bucket=S3_BUCKET,
        Key=f"vectors/{document_id}.json"
    )

    records = json.loads(
        response["Body"].read()
    )

    print(f"ASK: S3 download took {time.time() - start_time:.2f}s")

    embedding_start = time.time()

    query_embedding = generate_gemini_embedding(query)

    print(f"ASK: Gemini embedding took {time.time() - embedding_start:.2f}s")

    matches = []

    for record in records:

        similarity = cosine_similarity(
            query_embedding,
            record["embedding"]
        )

        matches.append({
            "text": record["text"],
            "page": record["page"],
            "similarity": similarity
        })

    matches.sort(
        key=lambda item: item["similarity"],
        reverse=True
    )

    print(f"ASK: Total vector search took {time.time() - start_time:.2f}s")

    return matches[:n_results]
