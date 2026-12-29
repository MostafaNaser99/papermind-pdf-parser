
from google import genai

from services.secrets_service import get_gemini_api_key


client = genai.Client(
    api_key=get_gemini_api_key()
)

MODEL_NAME = "gemini-embedding-001"


def generate_gemini_embedding(text):

    result = client.models.embed_content(
        model=MODEL_NAME,
        contents=text
    )

    return result.embeddings[0].values


def generate_gemini_embeddings(texts):

    embeddings = []

    for text in texts:
        embedding = generate_gemini_embedding(text)
        embeddings.append(embedding)

    return embeddings
