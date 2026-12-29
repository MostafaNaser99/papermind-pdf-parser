
import json
import time
from google import genai
from google.genai import types

from services.secrets_service import get_gemini_api_key


client = genai.Client(
    api_key=get_gemini_api_key()
)

MODEL_NAME = "gemini-3.5-flash-lite"


def build_prompt(question, context):

    system_prompt = """
    You are a helpful PDF document assistant.

    Answer questions using ONLY the supplied document context.

    Rules:
    1. Never use outside knowledge.
    2. If the context does not contain the answer, say so.
    3. Never invent facts, page numbers, or source references.
    4. Cite supporting sources using their exact IDs, such as [S1].
    5. Only cite source IDs provided in the context.
    6. Keep answers clear and concise.
    """

    user_prompt = f"""
    DOCUMENT CONTEXT:

    {context}

    USER QUESTION:

    {question}
    """

    return {
        "system": system_prompt,
        "user": user_prompt
    }



def generate_answer(question, context):

    prompt = build_prompt(question, context)

    start_time = time.time()
    print("ASK: Starting Gemini answer generation")

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt["user"],
        config=types.GenerateContentConfig(
            system_instruction=prompt["system"],
            temperature=0.2,
            thinking_config=types.ThinkingConfig(
                thinking_level=types.ThinkingLevel.LOW
            ),
            response_mime_type="application/json"
        )
    )

    print(
        f"ASK: Gemini answer generation took "
        f"{time.time() - start_time:.2f}s"
    )

    

    return json.loads(response.text)
